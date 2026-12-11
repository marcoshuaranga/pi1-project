---
articulo_id: KEDB-11C2C18EEBBA
titulo: Incidencias frecuentes en el acceso y uso del Sistema de Trámite Documentario (STD)
estado: validado
categoria: Aplicaciones MTC > STD
version: 1
fecha_generacion: 2026-12-05T04:06:21.935382+00:00
---

# Incidencias frecuentes en el acceso y uso del Sistema de Trámite Documentario (STD)

## Síntoma
- No se puede acceder al STD desde ubicaciones externas.
- Al abrir o descargar documentos desde el STD pide credenciales constantemente.
- No se pueden generar o firmar documentos en Word desde el STD.
- Cuenta de usuario bloqueada o contraseña sin efecto en el STD.
- Firmado o subida de documentos falla con archivos pesados.
- Descargas fallidas por disco lleno.
- Acceso intermitente o caída general del servicio.

## Categoría
Aplicaciones MTC > STD

## Causa probable
- Acceso externo al STD restringido por normativa interna (Memorando Múltiple No. 0017-2025-MTC/23).
- Acceso remoto no a través de VPN (GlobalProtect) y/o reglas de red que bloquean el servicio.
- Credenciales almacenadas en el Administrador de Credenciales de Windows están corruptas o desactualizadas.
- Cuenta bloqueada por cambio reciente de contraseña o políticas de seguridad; sincronización pendiente entre AD y el STD.
- Certificado de firma digital (Signnet/Refirma) está en el equipo anterior y no fue exportado/importado.
- Archivos muy pesados que generan errores al firmar desde el STD; limitaciones del componente de firma.
- Espacio en disco insuficiente en la unidad donde el usuario guarda/descarga documentos.
- Incidencia general del servicio (caída o degradación) que requiere atención del área de operaciones.

## Solución
- Verificar si el acceso externo al STD está habilitado para su perfil. Si requiere acceso externo permanente, solicitarlo mediante Memorando dirigido a la OGTI conforme al Memorando Múltiple No. 0017-2025-MTC/23.
- Si trabaja desde fuera de la red institucional, conectarse usando GlobalProtect (VPN) antes de ingresar al STD.
- Realizar limpieza de Credenciales de Windows (Administrador de Credenciales): eliminar entradas relacionadas al STD/Office, cerrar todos los documentos Word y volver a iniciar sesión en el STD.
- Si la cuenta queda bloqueada o la nueva contraseña no surte efecto: restablecer contraseña en Active Directory y, si persiste el problema, enviar solicitud al soporte del STD para re-sincronización/desbloqueo.
- Si cambió de PC y su certificado de firma quedó en el equipo anterior: gestionar la exportación/importación del certificado o solicitar un nuevo certificado/CD según procedimiento interno.
- Para documentos pesados que fallan al firmar: reinstalar/comprobar componente Signnet, limpiar caché y temporales; alternativa: firmar el documento usando Refirma y luego subir el archivo ya firmado al STD.
- Liberar espacio en disco (mover archivos personales a disco externo o borrar temporales) cuando la unidad de almacenamiento esté llena.
- Si el problema es general (caída o degradación del servicio): reportar e informar al área de operaciones para su revisión y seguimiento; esperar la resolución y reintentar minutos después.
- Cuando el documento solicita credenciales para visualizarse, ingresar las mismas credenciales de usuario que se usan para iniciar sesión en la PC/MTC.

## Aplicable a
- Usuarios del STD (personal del MTC)
- Especialistas y personal de sedes externas (p. ej. DINPTRA, DDP, DGPPT, sedes de proyecto)
- Usuarios que trabajan desde equipos personales
- Usuarios que cambiaron de equipo y requieren migración de certificado
- Cuentas bloqueadas por política de contraseñas o sincronización AD

## Trazabilidad
- Tickets fuente: 95 384, 95 376, 95 380, 95 347, 94 994, 95 006, 95 023, 77 783, 77 047, 77 052, 77 056, 77 058, 77 062, 77 067, 77 090, 74 857, 73 812, 73 391, 71 551, 69 663, 69 800, 69 803, 69 704, 69 727, 69 723, 69 684, 69 767, 69 641, 68 821, 66 930, 66 618, 66 229, 65 577, 65 602, 64 916, 64 199, 63 779, 63 481, 63 230, 63 162, 62 989, 62 749, 62 338, 62 293, 62 283, 61 952, 60 497, 60 275, 60 289, 59 592, 58 812, 58 763, 58 735, 58 626, 93 415, 93 347, 93 257, 92 866, 92 936, 92 643, 92 532, 92 102, 57 600, 57 412, 57 242, 57 170, 57 157, 57 056, 56 768, 56 467, 56 332, 55 894, 55 908, 55 897, 55 835, 55 786, 55 390, 55 338, 55 293, 54 725, 54 711, 54 721, 53 522, 51 543, 51 350, 50 760, 50 602, 50 587, 49 967, 49 791, 48 984, 48 574, 48 501, 48 285, 48 208, 47 975, 47 957, 47 845, 47 415, 46 817, 46 653, 45 225, 44 550, 43 976, 42 623, 42 645, 42 570, 41 662, 40 639, 40 511, 40 517, 40 197, 39 444, 38 648, 38 399, 92 027, 91 820, 91 372, 90 480, 90 430, 37 735, 37 283, 36 648, 36 653, 36 466, 36 284, 36 085, 89 856, 89 645, 89 643, 88 755, 88 226, 87 458, 87 434, 87 398, 86 789, 84 165, 83 726, 83 477, 83 475, 82 151, 81 351, 81 127, 79 925, 78 957, 78 959
- Última actualización: 2026-12-05
- Estado: validado
