"""Generador de un export GLPI **sintético** para reproducir el pipeline sin datos reales.

El export real de la Mesa de Ayuda contiene datos personales y no se puede compartir. Este
módulo produce un `.xlsx` con la misma forma que consume `normalize.load_glpi_excel`
(hoja «Datos Consolidados»; columnas ID, Título, Categoría, Solución, Fecha de apertura),
con texto inventado: sin nombres, correos, teléfonos, DNI ni IP. Es determinista dada la
semilla.

Qué conserva del histórico real (a propósito, para que el flujo completo sea demostrable):
las nueve categorías top-9, títulos que se repiten con variantes de redacción (hay familias
de al menos 5 tickets para la generación KEDB), soluciones de más de 80 caracteres y fechas
repartidas entre los tres splits temporales (train, eval, holdout).

Qué NO es: no reproduce las distribuciones del histórico (cifras del `knowledge/16`), así
que las métricas obtenidas con estos datos no son evidencia de la tesis.
"""

from __future__ import annotations

import random
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd

from pi_core.constants import TOP9_CATEGORIES

SHEET = "Datos Consolidados"
COLUMNS = ["ID", "Título", "Categoría", "Solución", "Fecha de apertura"]

# Por categoría: (problema, [variantes de título], solución). Texto inventado.
_PLANTILLAS: dict[str, list[tuple[list[str], str]]] = {
    TOP9_CATEGORIES[0]: [  # Impresora multifuncional
        (
            ["Impresora no imprime", "La impresora no imprime documentos", "Impresora sin respuesta al imprimir"],
            "Se reinició el servicio de cola de impresión, se eliminaron los trabajos atascados y se "
            "reinstaló el controlador de la impresora. Se imprimió una página de prueba con éxito.",
        ),
        (
            ["Atasco de papel en la multifuncional", "Papel atascado en impresora", "Multifuncional con papel atascado"],
            "Se abrió la bandeja, se retiró el papel atascado con cuidado y se verificó que los rodillos "
            "estuvieran limpios. Se realizó una impresión de prueba sin errores.",
        ),
        (
            ["Escáner no envía a carpeta de red", "Multifuncional no escanea a la carpeta compartida"],
            "Se revisó la ruta de la carpeta compartida y las credenciales configuradas en el panel de la "
            "multifuncional. Se actualizó la contraseña de acceso y se validó el envío del escaneo.",
        ),
    ],
    TOP9_CATEGORIES[1]: [  # Aplicaciones MTC > STD
        (
            ["STD no carga", "El sistema de trámite documentario no carga", "No abre el STD"],
            "Se limpió la caché del navegador, se verificó que el sitio estuviera en la lista de sitios "
            "de confianza y se confirmó el acceso al sistema tras reiniciar el navegador.",
        ),
        (
            ["Error al derivar expediente en STD", "No permite derivar documento en el STD"],
            "Se identificó que el usuario no tenía asignado el perfil de derivación. Se solicitó el "
            "perfil al administrador funcional y, una vez aplicado, la derivación se completó.",
        ),
        (
            ["No se visualizan adjuntos en el STD", "Adjuntos del STD no se descargan"],
            "Se desactivó el bloqueo de ventanas emergentes para el sitio y se actualizó el navegador a "
            "la versión vigente. Los adjuntos se descargaron correctamente.",
        ),
    ],
    TOP9_CATEGORIES[2]: [  # Equipos de escritorio > CPU
        (
            ["Computadora no enciende", "CPU no enciende", "El equipo de escritorio no prende"],
            "Se comprobó la conexión del cable de alimentación y se probó con otra toma. Se reemplazó "
            "la fuente de poder defectuosa y el equipo encendió con normalidad.",
        ),
        (
            ["Computadora muy lenta", "Equipo de escritorio demasiado lento", "CPU con lentitud al iniciar"],
            "Se deshabilitaron programas de inicio innecesarios, se liberó espacio en disco y se "
            "actualizó el sistema operativo. El tiempo de arranque volvió a valores normales.",
        ),
        (
            ["Pantalla azul en la computadora", "CPU muestra pantalla azul al iniciar"],
            "Se analizó el volcado de memoria, se actualizó el controlador de video y se ejecutó la "
            "verificación del disco. El equipo dejó de reiniciarse.",
        ),
    ],
    TOP9_CATEGORIES[3]: [  # VPN > No accede al servicio
        (
            ["No puede conectarse a la VPN", "VPN no conecta", "Error al conectar a la VPN"],
            "Se verificó la vigencia de la cuenta y se reinstaló el cliente VPN con la configuración "
            "vigente. La conexión se estableció y el usuario accedió a los recursos internos.",
        ),
        (
            ["VPN se desconecta constantemente", "La VPN se cae cada pocos minutos"],
            "Se actualizó el cliente VPN y se desactivó el ahorro de energía del adaptador de red. Se "
            "monitoreó la sesión durante la llamada y la conexión se mantuvo estable.",
        ),
    ],
    TOP9_CATEGORIES[4]: [  # VPN > Habilitación del servicio
        (
            ["Solicitud de habilitación de VPN", "Requiere acceso por VPN", "Habilitar VPN para teletrabajo"],
            "Se validó la autorización de la jefatura, se creó el perfil de acceso remoto y se envió al "
            "usuario la guía de instalación del cliente VPN. Se confirmó la primera conexión.",
        ),
        (
            ["Ampliar acceso VPN a nuevo recurso", "Solicita acceso adicional por VPN"],
            "Se agregó la regla de acceso al recurso solicitado en el perfil del usuario, previa "
            "conformidad del responsable del sistema. El usuario confirmó el acceso.",
        ),
    ],
    TOP9_CATEGORIES[5]: [  # Cuenta de usuario > Alta
        (
            ["Alta de cuenta de usuario", "Solicitud de creación de usuario", "Crear cuenta para personal nuevo"],
            "Se creó la cuenta en el directorio con el perfil correspondiente al cargo, se asignó una "
            "contraseña temporal de un solo uso y se notificó a la jefatura inmediata.",
        ),
        (
            ["Alta de usuario en aplicación institucional", "Solicita usuario para sistema institucional"],
            "Se registró al usuario en la aplicación con el rol autorizado por su jefatura y se "
            "verificó el ingreso con las credenciales temporales.",
        ),
    ],
    TOP9_CATEGORIES[6]: [  # Cuenta de usuario > Bloqueo
        (
            ["Cuenta bloqueada", "Usuario bloqueado por intentos fallidos", "No puede ingresar, cuenta bloqueada"],
            "Se verificó la identidad del usuario por el canal autorizado, se desbloqueó la cuenta en el "
            "directorio y se restableció la contraseña con cambio obligatorio en el siguiente inicio.",
        ),
        (
            ["Bloqueo de cuenta en el correo", "Cuenta de correo bloqueada"],
            "Se levantó el bloqueo de la cuenta de correo tras validar la identidad del usuario y se "
            "revisó que no hubiera sesiones sospechosas abiertas.",
        ),
    ],
    TOP9_CATEGORIES[7]: [  # Cuenta de usuario > Vigencia
        (
            ["Cuenta vencida", "Renovar vigencia de cuenta de usuario", "Usuario con vigencia vencida"],
            "Se validó la continuidad contractual con la oficina de personal, se extendió la vigencia de "
            "la cuenta por el período indicado y se confirmó el ingreso del usuario.",
        ),
        (
            ["Ampliación de vigencia de usuario temporal", "Solicita ampliar vigencia de cuenta"],
            "Se recibió la conformidad de la jefatura, se amplió la fecha de expiración de la cuenta "
            "temporal y se notificó al usuario del nuevo plazo.",
        ),
    ],
    TOP9_CATEGORIES[8]: [  # Correo > Buzón lleno
        (
            ["Buzón de correo lleno", "Correo lleno no recibe mensajes", "Casilla de correo llena"],
            "Se archivaron los mensajes antiguos en un archivo local, se vació la carpeta de elementos "
            "eliminados y se amplió temporalmente la cuota. El usuario volvió a recibir correos.",
        ),
        (
            ["Alerta de buzón casi lleno", "Aviso de límite de almacenamiento del correo"],
            "Se orientó al usuario para archivar adjuntos pesados y se aplicó la política de retención. "
            "El uso del buzón bajó del umbral de alerta.",
        ),
    ],
}

_INICIO = datetime(2024, 3, 1)
_FIN = datetime(2025, 10, 31)  # train mar-2024..may-2025, eval jun-sep 2025, holdout oct-2025
_ID_BASE = 900000  # IDs sintéticos reconocibles; no colisionan con un export real de otra escala


def generate_synthetic_glpi(n: int = 600, seed: int = 42) -> pd.DataFrame:
    """Devuelve `n` tickets sintéticos con la forma del export GLPI. Determinista por `seed`."""
    if n < 1:
        raise ValueError("n debe ser positivo")
    rng = random.Random(seed)
    problemas = [(cat, titulos, sol) for cat, items in _PLANTILLAS.items() for titulos, sol in items]
    # Pesos tipo cola larga: pocos problemas concentran mucha recurrencia, como en una mesa de ayuda.
    pesos = [1.0 / (i + 1) ** 0.6 for i in range(len(problemas))]
    rng.shuffle(pesos)

    span = int((_FIN - _INICIO).total_seconds())
    filas = []
    for i in range(n):
        cat, titulos, sol = rng.choices(problemas, weights=pesos, k=1)[0]
        titulo = rng.choice(titulos)
        fecha = _INICIO + timedelta(seconds=rng.randrange(span))
        # Algunos exports traen HTML en la solución; se conserva para ejercitar `clean_html`.
        solucion = f"<p>{sol}</p>" if rng.random() < 0.3 else sol
        filas.append(
            {
                "ID": _ID_BASE + i,
                "Título": titulo,
                "Categoría": cat,
                "Solución": solucion,
                "Fecha de apertura": fecha.replace(microsecond=0),
            }
        )
    return pd.DataFrame(filas, columns=COLUMNS)


def write_synthetic_glpi(path: str | Path, n: int = 600, seed: int = 42, force: bool = False) -> Path:
    """Escribe el export sintético. Se niega a sobrescribir un archivo existente sin `force`.

    La negativa protege un export real ya colocado en `data/raw/`.
    """
    out = Path(path)
    if out.exists() and not force:
        raise FileExistsError(
            f"{out} ya existe; no se sobrescribe (podría ser el export real). Usa --force si es intencional."
        )
    out.parent.mkdir(parents=True, exist_ok=True)
    df = generate_synthetic_glpi(n=n, seed=seed)
    with pd.ExcelWriter(out, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name=SHEET, index=False)
    return out
