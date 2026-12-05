import { FormEvent, ReactNode, useCallback, useEffect, useRef, useState } from "react";
import { api, newTicketId, processTicketViaWs, type PipelineWsEvent, type TicketResponse } from "../api";
import { formatPorcentaje, guardarTextoTicket, mensajeDeError } from "../lib/operador";

/**
 * Demo tipo «WhatsApp Web» del canal de entrada (ruta pública /whatsapp, fuera del
 * panel). El usuario final describe su problema por chat y el asistente ejecuta el
 * pipeline real (C1 Anonimización → C3 Clasificación → C4 Priorización → C5 RAG) por
 * WebSocket; la respuesta y la calificación de la solución (HU11) vuelven al chat.
 * No hay datos simulados: si la API falla, el chat muestra el error y permite reintentar.
 */

type Author = "bot" | "user";

type Message = {
  id: number;
  author: Author;
  text: string;
  time: string;
  read?: boolean;
};

type Chip = { label: string; value: string };

type Stage = "saludo" | "esperando_problema" | "procesando" | "calificando" | "cerrado";

type StepState = "pendiente" | "activo" | "listo";

const BOT_NAME = "Mesa de Ayuda OITSI-MTC";

const PIPELINE_STEPS = [
  { agente: "Orquestador", codigo: "C1", nombre: "Anonimización", detalle: "Quita datos personales del mensaje" },
  { agente: "Clasificador", codigo: "C3", nombre: "Clasificación", detalle: "Asigna la categoría del incidente" },
  { agente: "Priorizador", codigo: "C4", nombre: "Priorización", detalle: "Calcula la prioridad y sus factores" },
  { agente: "RAG", codigo: "C5", nombre: "Recuperación RAG", detalle: "Busca soluciones en la KEDB y tickets" },
] as const;

const EJEMPLOS: Chip[] = [
  { label: "🖨️ La impresora no imprime", value: "La impresora Kyocera 7003 del piso 3 no imprime, necesito que la configuren de nuevo." },
  { label: "🔐 No puedo entrar a la VPN", value: "No puedo conectarme a la VPN desde casa, me sale error de autenticación." },
  { label: "📧 Olvidé mi contraseña", value: "Olvidé mi contraseña del correo institucional y no puedo ingresar." },
];

const CHIPS_SI_NO: Chip[] = [
  { label: "✅ Sí, se resolvió", value: "si" },
  { label: "❌ No me sirvió", value: "no" },
];

/** Cada cuánto el asistente avisa que sigue trabajando mientras corre el pipeline. */
const AVISO_PROGRESO_MS = 7500;

const AVISOS_PROGRESO = [
  "🔒 Estoy anonimizando tu mensaje para proteger tus datos personales…",
  "🗂️ Estoy clasificando el incidente según su categoría…",
  "⚖️ Estoy calculando la prioridad de tu caso…",
  "🔎 Estoy buscando soluciones en la base de conocimiento…",
];

const AVISO_ESPERA = "⏳ Sigo trabajando en tu caso, gracias por la paciencia…";

const REINTENTAR = "__reintentar__";

const CHIP_OTRO: Chip[] = [{ label: "➕ Reportar otro problema", value: "otro" }];

const CHIP_REINTENTAR: Chip[] = [{ label: "🔄 Reintentar", value: REINTENTAR }];

const DECOY_CHATS = [
  { name: "Soporte Redes", last: "Listo, ya quedó la VLAN 👍", time: "ayer", color: "#53bdeb" },
  { name: "Coordinación OITSI", last: "Reunión de seguimiento a las 4 pm", time: "ayer", color: "#ffbc38" },
  { name: "Equipo KEDB", last: "Se validaron 3 artículos nuevos", time: "lunes", color: "#a5b337" },
  { name: "Proveedor Kyocera", last: "Enviamos el técnico el jueves", time: "12/11", color: "#ff7f6e" },
];

const sleep = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms));

function horaActual() {
  return new Date().toLocaleTimeString("es-PE", { hour: "2-digit", minute: "2-digit", hour12: false });
}

function recortar(texto: string, max = 550) {
  const limpio = texto.trim();
  return limpio.length > max ? `${limpio.slice(0, max).trimEnd()}…` : limpio;
}

/** Negrita estilo WhatsApp: *texto* → <strong>. */
function formatear(texto: string): ReactNode[] {
  return texto.split(/(\*[^*\n]+\*)/g).map((parte, i) =>
    parte.startsWith("*") && parte.endsWith("*") && parte.length > 2 ? (
      <strong key={i}>{parte.slice(1, -1)}</strong>
    ) : (
      <span key={i}>{parte}</span>
    )
  );
}

function resumenTicket(r: TicketResponse) {
  const lineas = [
    `📋 *Ticket ${r.ticket_id}*`,
    `• Categoría: *${r.categoria}* (confianza ${formatPorcentaje(r.confianza)})`,
    `• Prioridad: *${r.prioridad}*`,
  ];
  if (r.confianza_baja) lineas.push("• Un operador revisará la categoría porque la confianza es baja.");
  return lineas.join("\n");
}

function mensajeSolucion(r: TicketResponse, indice: number) {
  const s = r.soluciones[indice];
  const encabezado =
    indice === 0
      ? "💡 Encontré una solución en nuestra base de conocimiento:"
      : "🔁 Probemos con otra solución:";
  const titulo = s.titulo ? `*${s.titulo}*` : `*${s.articulo_o_ticket_id}*`;
  const cuerpo = s.solucion ? `\n\n${recortar(s.solucion)}` : "";
  const fuente = `\n\nRef. ${s.articulo_o_ticket_id} · similitud ${formatPorcentaje(s.score)}`;
  return `${encabezado}\n\n${titulo}${cuerpo}${fuente}`;
}

/* ───────────── Íconos (SVG inline, sin dependencias) ───────────── */

const Icon = {
  search: (
    <svg viewBox="0 0 24 24" width="18" height="18" fill="currentColor"><path d="M15.5 14h-.79l-.28-.27A6.47 6.47 0 0 0 16 9.5 6.5 6.5 0 1 0 9.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49 19l-4.99-5Zm-6 0C7.01 14 5 11.99 5 9.5S7.01 5 9.5 5 14 7.01 14 9.5 11.99 14 9.5 14Z" /></svg>
  ),
  menu: (
    <svg viewBox="0 0 24 24" width="22" height="22" fill="currentColor"><path d="M12 7a2 2 0 1 0-.001-4.001A2 2 0 0 0 12 7Zm0 2a2 2 0 1 0-.001 3.999A2 2 0 0 0 12 9Zm0 6a2 2 0 1 0-.001 3.999A2 2 0 0 0 12 15Z" /></svg>
  ),
  chat: (
    <svg viewBox="0 0 24 24" width="22" height="22" fill="currentColor"><path d="M19.005 3.175H4.674C3.642 3.175 3 3.789 3 4.821V21.02l3.544-3.514h12.461c1.033 0 2.064-1.06 2.064-2.093V4.821c-.001-1.032-1.032-1.646-2.064-1.646Zm-4.989 9.869H7.041V11.1h6.975v1.944Zm3-4H7.041V7.1h9.975v1.944Z" /></svg>
  ),
  send: (
    <svg viewBox="0 0 24 24" width="24" height="24" fill="currentColor"><path d="M1.101 21.757 23.8 12.028 1.101 2.3l.011 7.912 13.623 1.816-13.623 1.817-.011 7.912Z" /></svg>
  ),
  emoji: (
    <svg viewBox="0 0 24 24" width="24" height="24" fill="currentColor"><path d="M9.153 11.603c.795 0 1.439-.879 1.439-1.962s-.644-1.962-1.439-1.962-1.439.879-1.439 1.962.644 1.962 1.439 1.962Zm5.694 0c.795 0 1.439-.879 1.439-1.962s-.644-1.962-1.439-1.962-1.439.879-1.439 1.962.644 1.962 1.439 1.962ZM12 17.5c2.33 0 4.32-1.45 5.12-3.5H6.88c.8 2.05 2.79 3.5 5.12 3.5ZM12 2C6.477 2 2 6.477 2 12s4.477 10 10 10 10-4.477 10-10S17.523 2 12 2Zm0 18c-4.411 0-8-3.589-8-8s3.589-8 8-8 8 3.589 8 8-3.589 8-8 8Z" /></svg>
  ),
  plus: (
    <svg viewBox="0 0 24 24" width="24" height="24" fill="currentColor"><path d="M19 13h-6v6h-2v-6H5v-2h6V5h2v6h6v2Z" /></svg>
  ),
  mic: (
    <svg viewBox="0 0 24 24" width="24" height="24" fill="currentColor"><path d="M11.999 14.942c2.001 0 3.531-1.53 3.531-3.531V4.35c0-2.001-1.53-3.531-3.531-3.531S8.469 2.35 8.469 4.35v7.061c0 2.001 1.53 3.531 3.53 3.531Zm6.238-3.53c0 3.531-2.942 6.002-6.237 6.002s-6.237-2.471-6.237-6.002H3.761c0 4.001 3.178 7.297 7.061 7.885v3.884h2.354v-3.884c3.884-.588 7.061-3.884 7.061-7.885h-2Z" /></svg>
  ),
  panel: (
    <svg viewBox="0 0 24 24" width="22" height="22" fill="currentColor"><path d="M4 4h16a1 1 0 0 1 1 1v14a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1Zm10 2v12h5V6h-5ZM5 6v12h7V6H5Z" /></svg>
  ),
  close: (
    <svg viewBox="0 0 24 24" width="22" height="22" fill="currentColor"><path d="m19.1 17.2-5.3-5.3 5.3-5.3-1.8-1.8-5.3 5.4-5.3-5.3-1.8 1.7 5.3 5.3-5.3 5.3L6.7 19l5.3-5.3 5.3 5.3 1.8-1.8Z" /></svg>
  ),
  verified: (
    <svg viewBox="0 0 18 18" width="16" height="16" aria-label="Cuenta verificada"><path fill="#00a884" d="m9 0 2.2 1.6 2.7-.1.8 2.6 2.2 1.6-.9 2.6.9 2.5-2.2 1.6-.8 2.6-2.7-.1L9 18l-2.2-1.6-2.7.1-.8-2.6L1.1 12.3 2 9.7 1.1 7.2l2.2-1.6.8-2.6 2.7.1Z" /><path fill="#fff" d="m7.7 12.3-3-3 1.1-1.1 1.9 1.9 4.6-4.6 1.1 1.1Z" /></svg>
  ),
  lock: (
    <svg viewBox="0 0 10 12" width="10" height="12" fill="currentColor"><path d="M5.008 1.6c1.375 0 2.501 1.074 2.586 2.427l.005.164v1.271h.158c.585 0 1.059.48 1.059 1.07v3.351c0 .59-.474 1.069-1.059 1.069H2.243c-.585 0-1.059-.479-1.059-1.069V6.531c0-.59.474-1.07 1.059-1.07h.158V4.191c0-1.431 1.163-2.591 2.607-2.591Zm0 1.159c-.785 0-1.429.618-1.445 1.39v1.304h2.894V4.191c0-.792-.649-1.432-1.449-1.432Z" /></svg>
  ),
};

function Ticks({ read }: { read?: boolean }) {
  return (
    <svg viewBox="0 0 16 11" width="16" height="11" className={read ? "text-[#53bdeb]" : "text-[#8696a0]"} fill="currentColor" aria-label={read ? "Leído" : "Entregado"}>
      <path d="M11.071.653a.457.457 0 0 0-.304-.102.493.493 0 0 0-.381.178l-6.19 7.636-2.405-2.272a.463.463 0 0 0-.336-.146.47.47 0 0 0-.343.146l-.311.31a.445.445 0 0 0-.14.337c0 .136.047.25.14.343l2.996 2.996a.724.724 0 0 0 .501.203.697.697 0 0 0 .546-.266l6.646-8.417a.497.497 0 0 0 .108-.299.441.441 0 0 0-.19-.374l-.337-.273Zm-2.26 7.783-.787-.787-.47.58.987.987a.724.724 0 0 0 .501.203.697.697 0 0 0 .546-.266l6.646-8.417a.497.497 0 0 0 .108-.299.441.441 0 0 0-.19-.374l-.337-.273a.457.457 0 0 0-.304-.102.493.493 0 0 0-.381.178l-6.319 8.57Z" />
    </svg>
  );
}

function Avatar({ letter, color, size = 40 }: { letter: string; color: string; size?: number }) {
  return (
    <div
      className="flex shrink-0 items-center justify-center rounded-full font-semibold text-white"
      style={{ width: size, height: size, background: color, fontSize: size * 0.42 }}
    >
      {letter}
    </div>
  );
}

/* ───────────── Página ───────────── */

export default function WhatsAppPage() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [chips, setChips] = useState<Chip[]>([]);
  const [draft, setDraft] = useState("");
  const [typing, setTyping] = useState(false);
  const [stage, setStage] = useState<Stage>("saludo");
  const [menuOpen, setMenuOpen] = useState(false);
  const [panelOpen, setPanelOpen] = useState(() => window.innerWidth >= 1200);

  const [ticket, setTicket] = useState<TicketResponse | null>(null);
  const [ticketId, setTicketId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  // El backend registra el ticket (pendiente) al recibir el primer evento del pipeline.
  const [ticketEnBackend, setTicketEnBackend] = useState(false);
  const ultimoTexto = useRef("");
  const pasoActivoRef = useRef(0);
  const [steps, setSteps] = useState<StepState[]>(PIPELINE_STEPS.map(() => "pendiente"));
  const [eventos, setEventos] = useState<{ time: string; agente: string; tipo: string }[]>([]);
  const [solucionIdx, setSolucionIdx] = useState(0);

  const scrollRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);
  const aliveRef = useRef(true);
  const abortRef = useRef<AbortController | null>(null);
  const nextId = useRef(1);
  // «Reiniciar demo» invalida los flujos async en curso (botSay, pipeline) sin esperar a que terminen.
  const sesionRef = useRef(0);
  const vigente = (sesion: number) => aliveRef.current && sesionRef.current === sesion;

  // Título propio de la pestaña: la demo se abre aparte del panel.
  useEffect(() => {
    const previo = document.title;
    document.title = "WhatsApp · Demo Mesa de Ayuda OITSI";
    return () => {
      document.title = previo;
    };
  }, []);

  useEffect(() => {
    aliveRef.current = true;
    return () => {
      aliveRef.current = false;
      abortRef.current?.abort();
    };
  }, []);

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [messages, typing, chips]);

  const push = useCallback((author: Author, text: string) => {
    setMessages((current) => [
      ...current,
      { id: nextId.current++, author, text, time: horaActual(), read: false },
    ]);
  }, []);

  const markUserRead = () =>
    setMessages((current) => current.map((m) => (m.author === "user" ? { ...m, read: true } : m)));

  /** El asistente «escribe» y envía cada texto con una pausa natural. */
  const botSay = useCallback(
    async (texts: string[], nextChips: Chip[] = []) => {
      const sesion = sesionRef.current;
      setChips([]);
      for (const text of texts) {
        if (!vigente(sesion)) return;
        setTyping(true);
        await sleep(Math.min(600 + text.length * 8, 1600));
        if (!vigente(sesion)) return;
        setTyping(false);
        markUserRead();
        push("bot", text);
        await sleep(250);
      }
      if (vigente(sesion)) setChips(nextChips);
    },
    [push]
  );

  const saludar = useCallback(async () => {
    const sesion = sesionRef.current;
    setStage("saludo");
    await botSay(
      [
        `¡Hola! 👋 Soy el asistente virtual de *${BOT_NAME}*.`,
        "Cuéntame en un mensaje qué problema tienes y lo registraré como ticket. Puedes escribirlo o elegir un ejemplo 👇",
      ],
      EJEMPLOS
    );
    if (vigente(sesion)) setStage("esperando_problema");
  }, [botSay]);

  useEffect(() => {
    const t = setTimeout(() => void saludar(), 500);
    return () => clearTimeout(t);
  }, [saludar]);

  const resetPipeline = () => {
    setTicket(null);
    setTicketId(null);
    setError(null);
    setTicketEnBackend(false);
    pasoActivoRef.current = 0;
    setSteps(PIPELINE_STEPS.map(() => "pendiente"));
    setEventos([]);
    setSolucionIdx(0);
  };

  const onPipelineEvent = (evento: PipelineWsEvent) => {
    if (!evento.agente || !evento.tipo) return;
    setTicketEnBackend(true);
    setEventos((current) => [...current, { time: horaActual(), agente: evento.agente!, tipo: evento.tipo! }].slice(-12));
    const idx = PIPELINE_STEPS.findIndex((s) => s.agente === evento.agente);
    if (idx < 0) return;
    pasoActivoRef.current = evento.tipo === "fin" ? Math.min(idx + 1, PIPELINE_STEPS.length - 1) : idx;
    setSteps((current) =>
      current.map((estado, i) => {
        if (i < idx) return "listo";
        if (i === idx) return evento.tipo === "fin" ? "listo" : "activo";
        return estado;
      })
    );
  };

  const ofrecerSolucion = async (r: TicketResponse, indice: number) => {
    if (indice < r.soluciones.length) {
      setSolucionIdx(indice);
      setStage("calificando");
      await botSay([mensajeSolucion(r, indice), "¿Esta solución resolvió tu problema?"], CHIPS_SI_NO);
      return;
    }
    setStage("cerrado");
    await botSay(
      [
        indice === 0
          ? `No encontré una solución conocida para este caso. 🧑‍🔧 Derivé el ticket *${r.ticket_id}* a un técnico de mesa de ayuda con prioridad *${r.prioridad}*.`
          : `Entendido. 🧑‍🔧 Derivé el ticket *${r.ticket_id}* a un técnico con prioridad *${r.prioridad}*; te contactará por este medio.`,
        "¿Puedo ayudarte con algo más?",
      ],
      CHIP_OTRO
    );
  };

  const procesarProblema = async (texto: string) => {
    const sesion = sesionRef.current;
    ultimoTexto.current = texto;
    resetPipeline();
    const id = newTicketId();
    // El panel (/tickets/:id) muestra el texto original aunque se abra en otra pestaña.
    guardarTextoTicket(id, texto);
    setTicketId(id);
    setStage("procesando");
    setSteps(PIPELINE_STEPS.map((_, i) => (i === 0 ? "activo" : "pendiente")));
    await botSay([`Gracias. Registré tu caso con el número *${id}* 🎫\nLo estoy analizando, dame unos segundos…`]);
    if (!vigente(sesion)) return;

    setTyping(true);
    const ac = new AbortController();
    abortRef.current = ac;
    let resultado: TicketResponse;
    // Si el WebSocket falla o agota el tiempo, se cierra y se ignoran sus eventos tardíos.
    let wsVigente = true;
    // Feedback periódico para que la espera no parezca un error: un aviso por etapa,
    // y uno genérico si la misma etapa tarda más de un intervalo.
    let ultimoAviso = -1;
    const avisos = setInterval(() => {
      if (!vigente(sesion)) return;
      const paso = pasoActivoRef.current;
      push("bot", paso === ultimoAviso ? AVISO_ESPERA : AVISOS_PROGRESO[paso]);
      ultimoAviso = paso;
    }, AVISO_PROGRESO_MS);
    try {
      resultado = await processTicketViaWs(texto, {
        ticketId: id,
        signal: ac.signal,
        onEvent: (evento) => {
          if (wsVigente) onPipelineEvent(evento);
        },
      });
    } catch (e) {
      wsVigente = false;
      if (!vigente(sesion) || (e instanceof DOMException && e.name === "AbortError")) {
        clearInterval(avisos);
        return;
      }
      ac.abort();
      try {
        // Mismo respaldo que la pantalla Operador: REST si el WebSocket falla.
        resultado = await api.submitTicket(texto);
      } catch (err) {
        clearInterval(avisos);
        if (!vigente(sesion)) return;
        const detalle = mensajeDeError(err);
        setTyping(false);
        setError(detalle);
        setSteps(PIPELINE_STEPS.map(() => "pendiente"));
        setStage("esperando_problema");
        await botSay(
          [`❌ No pude procesar tu caso: ${detalle}`, "Puedes reintentar o describir el problema de nuevo."],
          CHIP_REINTENTAR
        );
        return;
      }
    }
    clearInterval(avisos);
    if (!vigente(sesion)) return;
    setTyping(false);
    setSteps(PIPELINE_STEPS.map(() => "listo"));
    setTicket(resultado);
    setTicketId(resultado.ticket_id);
    guardarTextoTicket(resultado.ticket_id, texto);

    await botSay([resumenTicket(resultado)]);
    await ofrecerSolucion(resultado, 0);
  };

  const calificar = async (util: boolean) => {
    if (!ticket) return;
    const solucion = ticket.soluciones[solucionIdx];
    if (solucion) {
      // HU11: la calificación del usuario alimenta la utilidad de la solución.
      try {
        await api.feedback(ticket.ticket_id, { articulo_id: solucion.articulo_o_ticket_id, util });
      } catch (err) {
        if (!aliveRef.current) return;
        await botSay([`❌ No pude registrar tu calificación: ${mensajeDeError(err)}`, "¿La solución resolvió tu problema?"], CHIPS_SI_NO);
        return;
      }
    }
    if (util) {
      setStage("cerrado");
      await botSay(
        [
          `¡Excelente! 🎉 Marqué el ticket *${ticket.ticket_id}* como resuelto con esa solución. Gracias por tu calificación, nos ayuda a mejorar la base de conocimiento.`,
          "¿Puedo ayudarte con algo más?",
        ],
        CHIP_OTRO
      );
      return;
    }
    await ofrecerSolucion(ticket, solucionIdx + 1);
  };

  const handleUserInput = async (text: string, chipValue?: string) => {
    const value = chipValue ?? text;
    if (stage === "procesando" || stage === "saludo") return;

    if (stage === "calificando") {
      const respuesta = value.trim().toLowerCase();
      const esSi = ["si", "sí", "1", "ok", "listo", "gracias"].some((p) => respuesta.startsWith(p));
      const esNo = ["no", "2"].some((p) => respuesta.startsWith(p));
      push("user", text);
      setChips([]);
      if (esSi || esNo) await calificar(esSi);
      else await botSay(["Por favor respóndeme *Sí* o *No* para saber si la solución funcionó 🙏"], CHIPS_SI_NO);
      return;
    }

    if (stage === "cerrado") {
      push("user", text);
      setChips([]);
      if (value === "otro" || /otro|nuevo|problema/i.test(value)) {
        resetPipeline();
        setStage("esperando_problema");
        await botSay(["Claro 👍 Cuéntame cuál es el nuevo problema."], EJEMPLOS);
      } else {
        await botSay(["¡Gracias por escribirnos! Que tengas un buen día 😊 Si necesitas algo más, escríbeme aquí."], CHIP_OTRO);
      }
      return;
    }

    // esperando_problema
    if (value === REINTENTAR && ultimoTexto.current) {
      setChips([]);
      await procesarProblema(ultimoTexto.current);
      return;
    }
    if (value.trim().length < 5) {
      push("user", text);
      await botSay(["¿Podrías contarme un poco más? Describe el problema con al menos 5 caracteres."], EJEMPLOS);
      return;
    }
    push("user", text);
    setChips([]);
    await procesarProblema(value);
  };

  const onSubmit = (event: FormEvent) => {
    event.preventDefault();
    const text = draft.trim();
    if (!text) return;
    setDraft("");
    void handleUserInput(text);
    inputRef.current?.focus();
  };

  const onChip = (chip: Chip) => {
    // Los ejemplos se envían con su texto completo, como si el usuario lo hubiera escrito.
    const esEjemplo = EJEMPLOS.includes(chip);
    void handleUserInput(esEjemplo ? chip.value : chip.label, chip.value);
  };

  const reiniciar = () => {
    sesionRef.current++;
    abortRef.current?.abort();
    setMessages([]);
    setChips([]);
    setTyping(false);
    resetPipeline();
    void saludar();
  };

  const bloqueado = stage === "procesando" || stage === "saludo";
  const ultimo = messages[messages.length - 1];

  return (
    <div className="relative h-screen w-full overflow-hidden bg-[#d1d7db] text-[#111b21]" style={{ fontFamily: '"Segoe UI", Helvetica, Arial, sans-serif' }}>
      <div className="absolute inset-x-0 top-0 hidden h-[127px] bg-[#00a884] xl:block" />

      <div className="relative mx-auto flex h-full max-w-[1600px] overflow-hidden bg-white shadow-[0_6px_18px_rgba(11,20,26,.05)] xl:top-[19px] xl:h-[calc(100%-38px)] xl:w-[calc(100%-38px)]">
        {/* ── Lista de chats ── */}
        <aside className="hidden w-[30%] min-w-[300px] max-w-[420px] flex-col border-r border-[#e9edef] md:flex">
          <header className="flex h-[59px] items-center gap-3 bg-[#f0f2f5] px-4">
            <Avatar letter="U" color="#6a7175" />
            <div className="ml-auto flex items-center gap-5 text-[#54656f]">
              <span title="Nuevo chat">{Icon.chat}</span>
              <div className="relative">
                <button
                  type="button"
                  title="Menú"
                  aria-haspopup="menu"
                  aria-expanded={menuOpen}
                  onClick={() => setMenuOpen((o) => !o)}
                  className={`rounded-full p-1 hover:bg-black/5 ${menuOpen ? "bg-black/10" : ""}`}
                >
                  {Icon.menu}
                </button>
                {menuOpen && (
                  <>
                    <div className="fixed inset-0 z-20" onClick={() => setMenuOpen(false)} />
                    <div role="menu" className="absolute right-0 top-9 z-30 w-52 rounded-md bg-white py-2 text-[14.5px] text-[#3b4a54] shadow-lg">
                      <button
                        type="button"
                        role="menuitem"
                        className="block w-full px-5 py-2 text-left hover:bg-[#f5f6f6]"
                        onClick={() => {
                          setMenuOpen(false);
                          reiniciar();
                        }}
                      >
                        Reiniciar demo
                      </button>
                    </div>
                  </>
                )}
              </div>
            </div>
          </header>
          <div className="border-b border-[#e9edef] px-3 py-[7px]">
            <div className="flex items-center gap-4 rounded-lg bg-[#f0f2f5] px-3 py-[7px] text-[#54656f]">
              {Icon.search}
              <span className="text-sm text-[#667781]">Buscar un chat o iniciar uno nuevo</span>
            </div>
          </div>
          <div className="flex-1 overflow-y-auto">
            <ChatRow
              active
              avatar={<Avatar letter="M" color="#00a884" size={49} />}
              name={BOT_NAME}
              verified
              time={ultimo?.time ?? ""}
              last={typing ? "escribiendo…" : ultimo ? ultimo.text.replace(/\*/g, "").split("\n")[0] : "Chat de soporte"}
              lastTyping={typing}
            />
            {DECOY_CHATS.map((c) => (
              <ChatRow key={c.name} avatar={<Avatar letter={c.name[0]} color={c.color} size={49} />} name={c.name} time={c.time} last={c.last} />
            ))}
          </div>
          <p className="flex items-center justify-center gap-1 border-t border-[#e9edef] py-3 text-xs text-[#8696a0]">
            {Icon.lock} Demo de simulación · OITSI RAG + KEDB
          </p>
        </aside>

        {/* ── Conversación ── */}
        <section className="flex min-w-0 flex-1 flex-col">
          <header className="flex h-[59px] items-center gap-3 border-l border-[#d1d7db] bg-[#f0f2f5] px-4">
            <Avatar letter="M" color="#00a884" />
            <div className="min-w-0">
              <p className="flex items-center gap-1 truncate text-[16px]">
                {BOT_NAME} {Icon.verified}
              </p>
              <p className={`truncate text-[13px] ${typing ? "text-[#00a884]" : "text-[#667781]"}`}>
                {typing ? "escribiendo…" : "en línea"}
              </p>
            </div>
            <div className="ml-auto flex items-center gap-2 text-[#54656f]">
              <button type="button" onClick={reiniciar} className="rounded-full px-3 py-1 text-xs font-medium hover:bg-black/5" title="Reiniciar la conversación de demo">
                Reiniciar demo
              </button>
              <button
                type="button"
                onClick={() => setPanelOpen((o) => !o)}
                className={`rounded-full p-2 hover:bg-black/5 ${panelOpen ? "bg-black/10" : ""}`}
                title="Ver flujo del pipeline"
                aria-pressed={panelOpen}
              >
                {Icon.panel}
              </button>
            </div>
          </header>

          <div
            ref={scrollRef}
            className="flex-1 overflow-y-auto bg-[#efeae2] px-[5%] py-4 lg:px-[9%]"
            style={{
              backgroundImage:
                "radial-gradient(rgba(0,0,0,.045) 1.2px, transparent 1.2px), radial-gradient(rgba(0,0,0,.03) 1px, transparent 1px)",
              backgroundSize: "22px 22px, 13px 13px",
              backgroundPosition: "0 0, 7px 9px",
            }}
          >
            <div className="mx-auto mb-3 w-fit rounded-lg bg-white px-3 py-1 text-xs uppercase text-[#54656f] shadow-sm">Hoy</div>
            <div className="mx-auto mb-4 flex max-w-md items-start gap-1 rounded-lg bg-[#ffeecd] px-3 py-1.5 text-center text-[12.5px] text-[#54656f] shadow-sm">
              <span className="mt-0.5">{Icon.lock}</span>
              <span>Conversación de demostración: los mensajes se procesan con el pipeline de Mesa de Ayuda (anonimización, clasificación, priorización y RAG).</span>
            </div>

            {messages.map((m, i) => {
              const prev = messages[i - 1];
              const first = !prev || prev.author !== m.author;
              return <Bubble key={m.id} message={m} first={first} />;
            })}

            {typing && (
              <div className="mt-2 flex justify-start">
                <div className="flex items-center gap-1 rounded-lg rounded-tl-none bg-white px-4 py-3 shadow-sm">
                  {[0, 1, 2].map((d) => (
                    <span key={d} className="h-2 w-2 animate-bounce rounded-full bg-[#8696a0]" style={{ animationDelay: `${d * 0.15}s` }} />
                  ))}
                </div>
              </div>
            )}

            {chips.length > 0 && !typing && (
              <div className="mt-3 flex flex-wrap justify-end gap-2">
                {chips.map((chip) => (
                  <button
                    key={chip.label}
                    type="button"
                    onClick={() => onChip(chip)}
                    className="rounded-full border border-[#00a884]/40 bg-white px-3 py-1.5 text-sm text-[#008069] shadow-sm transition hover:bg-[#e7fce3]"
                  >
                    {chip.label}
                  </button>
                ))}
              </div>
            )}
          </div>

          <form onSubmit={onSubmit} className="flex items-center gap-2 bg-[#f0f2f5] px-4 py-[10px] text-[#54656f]">
            <span className="hidden p-1 sm:block">{Icon.emoji}</span>
            <span className="hidden p-1 sm:block">{Icon.plus}</span>
            <input
              ref={inputRef}
              className="min-w-0 flex-1 rounded-lg bg-white px-3 py-[9px] text-[15px] text-[#111b21] outline-none placeholder:text-[#667781] disabled:opacity-60"
              value={draft}
              onChange={(e) => setDraft(e.target.value)}
              placeholder={bloqueado ? "El asistente está respondiendo…" : "Escribe un mensaje"}
              aria-label="Escribe un mensaje"
              disabled={bloqueado}
              autoFocus
            />
            <button type="submit" className="rounded-full p-2 hover:bg-black/5 disabled:opacity-50" disabled={bloqueado} aria-label={draft.trim() ? "Enviar" : "Mensaje de voz (no disponible)"}>
              {draft.trim() ? Icon.send : Icon.mic}
            </button>
          </form>
        </section>

        {/* ── Panel lateral: flujo de la aplicación ── */}
        {panelOpen && (
          <aside className="absolute inset-y-0 right-0 z-10 flex w-[340px] max-w-full shrink-0 flex-col border-l border-[#d1d7db] bg-[#f0f2f5] shadow-xl xl:static xl:shadow-none">
            <header className="flex h-[59px] items-center gap-4 bg-[#f0f2f5] px-4">
              <button type="button" onClick={() => setPanelOpen(false)} className="text-[#54656f]" aria-label="Cerrar panel">
                {Icon.close}
              </button>
              <p className="text-[16px]">Flujo de la aplicación</p>
            </header>
            <div className="flex-1 space-y-3 overflow-y-auto p-3">
              <div className="rounded-lg bg-white p-4 shadow-sm">
                <p className="text-xs uppercase tracking-wide text-[#008069]">Ticket</p>
                <p className="mt-1 font-mono text-lg">{ticketId ?? "—"}</p>
                <p className="mt-1 text-xs text-[#667781]">
                  {stage === "procesando"
                    ? "Pipeline en ejecución…"
                    : ticket
                      ? "Procesado por el pipeline"
                      : error
                        ? "El ticket no se pudo procesar"
                        : "Esperando el mensaje del usuario"}
                </p>
                {ticketId && (ticket || ticketEnBackend) ? (
                  <a
                    href={`/tickets/${ticket?.ticket_id ?? ticketId}`}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="mt-3 flex w-full items-center justify-center gap-1 rounded-full bg-[#00a884] px-4 py-2 text-sm font-medium text-white transition hover:bg-[#008069]"
                  >
                    Ver en el dashboard ↗
                  </a>
                ) : (
                  <button
                    type="button"
                    disabled
                    title="Disponible cuando se procese un ticket"
                    className="mt-3 flex w-full cursor-not-allowed items-center justify-center gap-1 rounded-full bg-[#e9edef] px-4 py-2 text-sm font-medium text-[#8696a0]"
                  >
                    Ver en el dashboard ↗
                  </button>
                )}
              </div>

              {error && (
                <div role="alert" className="rounded-lg bg-[#fdecea] p-4 text-sm text-[#b3261e] shadow-sm">
                  <p className="mb-1 text-xs font-semibold uppercase tracking-wide">Error</p>
                  <p className="break-words">{error}</p>
                </div>
              )}

              <div className="rounded-lg bg-white p-4 shadow-sm">
                <p className="mb-3 text-xs uppercase tracking-wide text-[#008069]">Pipeline</p>
                <ol className="space-y-3">
                  {PIPELINE_STEPS.map((s, i) => (
                    <li key={s.codigo} className="flex gap-3">
                      <span
                        className={`mt-0.5 flex h-6 w-6 shrink-0 items-center justify-center rounded-full text-[11px] font-semibold ${
                          steps[i] === "listo"
                            ? "bg-[#00a884] text-white"
                            : steps[i] === "activo"
                              ? "animate-pulse bg-[#d9fdd3] text-[#008069] ring-2 ring-[#00a884]"
                              : "bg-[#e9edef] text-[#8696a0]"
                        }`}
                      >
                        {steps[i] === "listo" ? "✓" : s.codigo}
                      </span>
                      <div>
                        <p className={`text-sm ${steps[i] === "pendiente" ? "text-[#8696a0]" : ""}`}>{s.nombre}</p>
                        <p className="text-xs text-[#667781]">{s.detalle}</p>
                      </div>
                    </li>
                  ))}
                </ol>
              </div>

              {ticket && (
                <div className="rounded-lg bg-white p-4 text-sm shadow-sm">
                  <p className="mb-2 text-xs uppercase tracking-wide text-[#008069]">Resultado</p>
                  <dl className="grid grid-cols-[auto_1fr] gap-x-3 gap-y-1">
                    <dt className="text-[#667781]">Categoría</dt>
                    <dd>{ticket.categoria}</dd>
                    <dt className="text-[#667781]">Confianza</dt>
                    <dd>
                      {formatPorcentaje(ticket.confianza)}
                      {ticket.confianza_baja && <span className="ml-1 text-xs text-[#c2410c]">(baja)</span>}
                    </dd>
                    <dt className="text-[#667781]">Prioridad</dt>
                    <dd>{ticket.prioridad}</dd>
                    <dt className="text-[#667781]">Soluciones</dt>
                    <dd>{ticket.soluciones.length}</dd>
                  </dl>
                </div>
              )}

              {eventos.length > 0 && (
                <div className="rounded-lg bg-white p-4 shadow-sm">
                  <p className="mb-2 text-xs uppercase tracking-wide text-[#008069]">Eventos en vivo</p>
                  <ul className="space-y-1 font-mono text-[11px] text-[#54656f]">
                    {eventos.map((e, i) => (
                      <li key={i}>
                        {e.time} · {e.agente} · {e.tipo}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          </aside>
        )}
      </div>
    </div>
  );
}

function ChatRow({
  avatar,
  name,
  time,
  last,
  active,
  verified,
  lastTyping,
}: {
  avatar: ReactNode;
  name: string;
  time: string;
  last: string;
  active?: boolean;
  verified?: boolean;
  lastTyping?: boolean;
}) {
  return (
    <div className={`flex items-center gap-3 px-3 ${active ? "bg-[#f0f2f5]" : "opacity-70"}`} aria-current={active ? "true" : undefined}>
      {avatar}
      <div className="min-w-0 flex-1 border-b border-[#e9edef] py-3 pr-1">
        <div className="flex items-baseline justify-between gap-2">
          <p className="flex items-center gap-1 truncate text-[16px]">
            {name} {verified && Icon.verified}
          </p>
          <span className="shrink-0 text-xs text-[#667781]">{time}</span>
        </div>
        <p className={`truncate text-sm ${lastTyping ? "text-[#00a884]" : "text-[#667781]"}`}>{last}</p>
      </div>
    </div>
  );
}

function Bubble({ message, first }: { message: Message; first: boolean }) {
  const mine = message.author === "user";
  return (
    <div className={`flex ${mine ? "justify-end" : "justify-start"} ${first ? "mt-3" : "mt-0.5"}`}>
      <div
        className={`relative max-w-[85%] rounded-lg px-2 pb-1.5 pt-1.5 text-[14.2px] leading-[19px] shadow-[0_1px_0.5px_rgba(11,20,26,.13)] md:max-w-[65%] ${
          mine ? "bg-[#d9fdd3]" : "bg-white"
        } ${first ? (mine ? "rounded-tr-none" : "rounded-tl-none") : ""}`}
      >
        {first && (
          <span
            className={`absolute top-0 h-3 w-2 ${mine ? "-right-2 bg-[#d9fdd3]" : "-left-2 bg-white"}`}
            style={{ clipPath: mine ? "polygon(0 0, 100% 0, 0 100%)" : "polygon(0 0, 100% 0, 100% 100%)" }}
          />
        )}
        <p className="whitespace-pre-wrap break-words pr-1">
          {formatear(message.text)}
          {/* Espacio reservado para que la hora no pise el texto */}
          <span className="inline-block w-[64px]" />
        </p>
        <span className="absolute bottom-1 right-2 flex items-center gap-1 text-[11px] text-[#667781]">
          {message.time}
          {mine && <Ticks read={message.read} />}
        </span>
      </div>
    </div>
  );
}
