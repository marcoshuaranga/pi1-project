---
articulo_id: KEDB-DCA0E25420B4
titulo: Equipo de escritorio - Evaluar operatividad: congelamientos, lentitud, reinicios y fallas de pantalla/teclado/disco
estado: validado
categoria: Equipos Informáticos > Equipos de Escritorio > CPU
version: 1
fecha_generacion: 2026-12-05T04:06:41.342694+00:00
---

# Equipo de escritorio - Evaluar operatividad: congelamientos, lentitud, reinicios y fallas de pantalla/teclado/disco

## Síntoma
- Equipo se congela
- Reinicios inesperados
- Lentitud del sistema operativo
- Pantalla intermitente o dañada
- Teclas presionadas continuamente / comportamiento errático del teclado
- Errores al generar documentos o al usar aplicaciones
- Mensaje de contraseña expirada
- Páginas bloqueadas por antivirus
- Indicadores de disco con archivos dañados

## Categoría
Equipos Informáticos > Equipos de Escritorio > CPU

## Causa probable
- Conexiones físicas flojas (ej. DisplayPort) o monitor defectuoso
- Teclado con teclas atascadas o dañadas
- Disco duro con sectores dañados o fallo inminente
- Perfil de usuario alojado en disco mecánico (D) provocando lentitud
- Archivos de sistema o credenciales de Windows corruptos
- Contraseña de usuario expirada
- Antivirus o políticas de seguridad bloqueando páginas o funciones
- Falla de hardware general que requiere diagnóstico en laboratorio
- Uso inadecuado (p. ej. no apagar monitor) que puede agravar síntomas

## Solución
- Verificar conexiones físicas: comprobar y reapretar cables DisplayPort/HDMI; si persiste la intermitencia, coordinar cambio de monitor.
- Revisar teclado: identificar teclas pegadas (ej. F2, F12); reparar o reemplazar teclado y reiniciar sesión/sistema.
- Ejecutar diagnóstico de disco: chkdsk /f /r y sfc /scannow; si se detectan sectores o archivos irrecuperables, internar equipo en laboratorio para reemplazo de disco y recuperación de datos.
- Limpiar temporales y caché del sistema, ejecutar limpieza de credenciales de Windows y cerrar navegadores; reiniciar equipo y validar comportamiento.
- Verificar ubicación del perfil de usuario; si está en disco mecánico (D) y genera lentitud, migrar perfil a disco SSD o a la unidad principal (C) y/o recomendar internamiento para optimización.
- Ayudar al usuario a restablecer o actualizar su contraseña si está expirada y validar acceso.
- Coordinar con Seguridad de la Información para revisar reglas del antivirus y aplicar excepciones o ajustes cuando corresponda.
- Si el problema no se resuelve in situ o el equipo deja de funcionar, internar en laboratorio (OTI) para diagnóstico avanzado o cambio de equipo.
- Informar y capacitar al usuario sobre buenas prácticas (apagar monitor al terminar jornada, notificar cuando puede bajar el equipo al laboratorio).

## Aplicable a
- Equipos de escritorio (CPU, monitor, teclado)
- Incidencias clasificadas como 'Evaluar operatividad' y variantes: congelado, reinicios, lentitud, pantalla, teclado, disco
- Casos que requieren intervención del laboratorio (internamiento, reemplazo de disco, cambio de monitor)
- Coordinación con Seguridad de la Información para bloqueos por antivirus
- Usuarios con perfil en disco D (disco mecánico) o con alto uso de disco

## Trazabilidad
- Tickets fuente: 707, 95 085, 94 448, 94 251, 64 701, 60 085, 93 407, 41 606, 22 170, 20 865, 17 240, 12 190, 87 738, 83 597, 78 458, 76 261, 76 223, 74 471, 74 293, 74 040, 73 977, 72 855, 71 218, 67 566, 65 119, 64 956, 63 705, 63 711, 61 413, 61 101, 60 209, 58 953, 56 583, 55 628, 55 393, 55 194, 54 557, 53 691, 48 084, 47 920, 47 720, 44 998, 44 958, 42 644, 41 251, 41 142, 39 306, 33 473, 33 168, 32 924, 31 796, 30 884, 30 322, 30 085, 30 116, 30 109, 29 405, 28 996, 27 448, 27 168, 21 887, 21 370, 21 347, 21 270, 20 485, 20 631, 20 368, 20 132, 18 994, 18 770, 18 084, 18 379, 18 074, 89 332, 88 817, 17 910, 17 489, 13 341, 16 806, 16 150, 14 082, 15 129, 14 500, 14 087, 13 695, 13 331, 13 326, 11 043, 10 635, 10 633, 10 618, 10 156, 10 124, 9 710, 8 984, 8 808, 7 484, 7 523, 6 715, 6 716, 6 106, 5 752, 5 733, 5 701, 5 046, 4 628, 3 666, 3 668, 3 323, 3 138, 2 029, 1 054, 791, 463, 85 309, 85 089, 84 545, 84 423, 81 079, 80 918, 80 620, 78 661, 1 052, 74 930, 48 324, 45 227, 40 653, 37 350, 37 047, 36 199, 32 936, 32 594, 32 411, 31 459, 29 827, 27 771, 27 659, 27 672, 27 437, 25 371, 25 384, 22 578, 4 037, 1 044, 6 591, 1 241, 95 045
- Última actualización: 2026-12-05
- Estado: validado
