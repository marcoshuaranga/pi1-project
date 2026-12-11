---
articulo_id: KEDB-D51BEB5DC33E
titulo: Disco C lleno por archivos temporales / antivirus (incluye casos recurrentes y afectación de aplicaciones)
estado: validado
categoria: Equipos Informáticos > Equipos de Escritorio > CPU
version: 1
fecha_generacion: 2026-12-05T03:59:52.830165+00:00
---

# Disco C lleno por archivos temporales / antivirus (incluye casos recurrentes y afectación de aplicaciones)

## Síntoma
Unidad de disco C con poco o ningún espacio libre; aplicaciones no inician o muestran errores; imposibilidad de firmar o operar aplicaciones (ej. Signnet); equipo lento o sin acceso a aplicativos; en algunos casos la unidad D se llena y persiste el problema.

## Categoría
Equipos Informáticos > Equipos de Escritorio > CPU

## Causa probable
Acumulación de archivos temporales y cache (generados por Windows, navegador y antivirus, p.ej. Kaspersky); cuarentenas o logs del antivirus que ocupan espacio en C:; almacenamiento excesivo de documentos en la unidad local C:; particionado y tamaño de particiones insuficiente (C: muy pequeña); procesos o servicios que generan archivos temporales indefinidamente; en casos puntuales una aplicación (p. ej. Signnet) o servicio bloqueado requiere reinstalación.

## Solución
Pasos inmediatos: 1) Revisar uso de disco (Explorador o Herramienta de almacenamiento) y localizar carpetas que ocupan más espacio. 2) Eliminar archivos temporales: ejecutar Limpieza de disco (cleanmgr) o eliminar contenido de %temp% y C:\Users\<usuario>\AppData\Local\Temp; vaciar Papelera de reciclaje; limpiar carpetas de Descargas previo acuerdo con el usuario. 3) Verificar y limpiar archivos temporales/quarantine/logs del antivirus (p. ej. Kaspersky) y configurar límites o políticas para evitar acumulación continua. 4) Si una aplicación específica impide operación (ej. Signnet), detener el proceso/servicio relacionado y reinstalar la aplicación; cerrar sesión en dominio y volver a iniciar según sea necesario. 5) Mover archivos personales grandes (documentos, videos) a la unidad D, a un recurso de red o a almacenamiento en la nube; crear redireccionamiento de carpetas si procede. 6) Si la unidad D fue ampliada varias veces y el problema persiste, no ampliar nuevamente sin coordinar con Infraestructura: evaluar la redistribución de particiones o ampliar C: para evitar errores de arranque. 7) Si es recurrente y no se puede mitigar con limpieza/configuración, coordinar cambio de equipo o intervención de Infraestructura para redimensionar particiones o aumentar almacenamiento. Prevención: programar tareas de limpieza periódica, educar al usuario sobre gestión de archivos, y ajustar políticas del antivirus para limitar uso de disco.

## Aplicable a
- unidad de disco lleno
- unidad de disco C lleno
- cpu - disco C lleno
- pc - disco lleno
- disco duro C lleno
- disco duro lleno
- unidad de disco C se llena constantemente
- incidencias relacionadas con Kaspersky / archivos temporales
- problemas de firma con Signnet por espacio en C

## Trazabilidad
- Tickets fuente: 61 359, 54 106, 27 931, 22 445, 17 105, 15 917, 15 414, 15 092, 15 035, 12 320, 10 745, 8 166, 5 813, 4 625, 4 623, 3 947, 3 948, 3 063, 2 614, 1 586, 57 540, 56 196, 44 696, 33 997, 27 888, 27 399, 26 545, 25 189, 31 695, 31 491, 31 315, 31 071, 30 974, 30 820, 30 524, 30 285, 30 013, 72 713, 67 676, 56 060, 19 854, 17 016, 13 342, 11 665, 82 834, 20 653, 3 134, 3 067, 2 302, 1 050, 61 866, 46 689, 19 786, 18 318, 17 492, 17 067, 15 922, 14 575, 12 639, 10 832, 9 577, 9 578, 4 919, 3 427, 1 059, 69 086, 58 298, 53 485, 25 854, 22 156, 18 340, 7 044, 72 714, 69 481, 92 789, 54 148, 48 101, 41 753, 41 756, 27 087, 24 019, 20 073, 19 877, 18 868, 18 693, 18 697, 18 711, 18 718, 17 156, 16 765, 16 766, 16 767, 16 768, 16 769, 16 468, 16 469, 16 470, 16 442, 16 444, 16 445, 16 025, 16 027, 16 028, 15 646, 15 647, 15 648, 15 649, 15 471, 15 472, 15 473, 15 109, 15 110, 15 043, 15 044, 14 784, 14 785, 14 786, 14 787, 14 780, 14 788, 14 517, 14 338, 14 339, 14 189, 13 882, 13 883, 13 884, 13 885, 13 886, 13 548, 13 549, 13 550, 13 551, 13 552, 13 015, 13 016, 13 017, 12 517, 12 518, 12 519, 12 331, 12 333, 12 334, 12 117, 12 119, 12 120, 12 121, 12 122, 11 732, 11 839, 11 840, 11 382, 11 297, 11 299, 11 300, 11 301, 11 103, 11 105, 11 106, 11 107, 11 108, 10 760, 10 762, 10 759, 10 424, 10 425, 10 426, 10 456, 10 457, 10 458, 10 459, 10 275, 10 276, 10 277, 10 278, 10 279, 9 979, 9 980, 9 978, 9 981, 9 982, 9 811, 9 812, 9 326, 9 327, 9 235, 9 236, 9 237, 9 238, 9 239, 9 240, 9 241, 9 070, 9 071, 9 072, 9 073, 9 074, 9 075, 9 076, 9 077, 9 078, 8 624, 8 625, 8 626, 8 627, 8 628, 8 629, 8 630, 8 685, 8 686, 7 946, 7 947, 7 948, 7 586, 7 590, 7 373, 7 391, 7 392, 7 393, 7 332, 7 180, 7 090, 7 091, 7 092, 7 094, 7 095, 6 917, 6 845, 6 846, 6 847, 6 870, 6 645, 6 646, 6 647, 6 648, 6 342, 6 388, 6 389, 5 979, 5 969, 5 867, 5 868, 5 869, 5 866, 5 870, 5 871, 5 764, 5 714, 5 715, 5 716, 5 605, 5 533, 5 514, 5 362, 5 398, 5 142, 5 157, 5 053, 5 054, 5 055, 5 056, 4 821, 4 825, 4 826, 4 827, 4 883, 4 553, 4 555, 4 559, 4 178, 4 088, 4 029, 3 907, 3 908, 3 909, 3 910, 3 911, 3 779, 3 780, 3 700, 3 701, 3 702, 3 508, 3 510, 3 511, 3 443, 3 444, 3 445, 3 001, 3 093, 3 094, 3 095, 3 096, 3 097, 2 891, 2 896, 2 897, 2 553, 2 489, 2 439, 2 441, 2 442, 2 303, 2 304, 2 305, 2 306, 2 307, 1 998, 1 999, 2 000, 2 001, 2 002, 2 003, 2 161, 2 166, 2 167, 2 168, 2 169, 2 170, 2 171, 2 181, 1 765, 1 766, 1 767, 1 773, 1 774, 1 775, 1 776, 1 699, 1 700, 1 701, 1 762, 1 763, 1 764, 1 528, 1 531, 1 532, 1 533, 1 534, 1 606, 1 607, 1 608, 1 609, 1 610, 1 195, 1 196, 1 197, 1 198, 1 199, 1 200, 1 201, 1 202, 1 203, 1 204, 1 166, 1 167, 87 970, 83 948, 83 575, 3 065
- Última actualización: 2026-12-05
- Estado: validado
