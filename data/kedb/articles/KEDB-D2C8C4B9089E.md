---
articulo_id: KEDB-D2C8C4B9089E
titulo: Incidencia al firmar en STD: problemas con Signnet, certificados y credenciales
estado: validado
categoria: Aplicaciones MTC > STD
version: 1
fecha_generacion: 2026-12-05T04:01:10.086960+00:00
---

# Incidencia al firmar en STD: problemas con Signnet, certificados y credenciales

## Síntoma
No se puede firmar en el STD o en la aplicación; firma exitosa en otras plataformas (aislado al STD); mensajes de error al validar firma; solicitud de credenciales al abrir documentos Word; reportes/Excel no abren correctamente; petición de reinicio o recarga del sistema.

## Categoría
Aplicaciones MTC > STD

## Causa probable
Componentes de firma (Signnet) faltantes o corruptos; certificado digital no instalado, instalado en token cuando se usa certificado de escritorio, o contraseña del certificado errada; credenciales de Windows (Credential Manager) con entradas obsoletas o corruptas; documentos Word abiertos bloqueando la generación/firma; temporales o caché del navegador/cliente que impiden la descarga/visualización correcta; sesión del STD con incidencia en el servidor o necesidad de coordinación con operaciones.

## Solución
1) Verificar e instalar/reinstalar el componente Signnet en el equipo. 2) Reiniciar la PC y/o cerrar sesión de dominio; luego validar firma en STD. 3) Confirmar que el certificado digital esté correctamente instalado (importar desde token o instalar paquete de escritorio según corresponda); anular certificados no deseados (token vs escritorio). 4) En caso de contraseña errada del certificado, solicitar restablecimiento a la cuenta indicada. 5) Limpiar Credenciales de Windows (Credential Manager) y cerrar todos los documentos Word antes de intentar firmar nuevamente. 6) Limpiar temporales y caché del navegador/cliente; volver a descargar reportes y verificar apertura de Excel/Word. 7) Si al abrir Word pide credenciales, usar las credenciales del dominio/PC del MTC. 8) Recargar o reiniciar la página del STD si no permite el ingreso. 9) Si no hay certificados instalados, orientar al usuario a gestionar su certificado con Identidad Digital. 10) Coordinar con el área de operaciones si la incidencia persiste tras los pasos anteriores.

## Aplicable a
STD; Signnet; certificados digitales (token y escritorio); Credenciales de Windows (Credential Manager); Microsoft Word / Office; reportes Excel; Identidad Digital; área de operaciones.

## Trazabilidad
- Tickets fuente: 93 125, 95 161, 95 223, 95 278, 95 283, 95 243, 95 184, 95 159, 95 153, 95 234, 95 142, 95 231, 95 039, 95 229, 95 158, 95 106, 95 109, 95 057, 95 076, 95 079, 95 090, 94 995, 94 997, 95 001, 95 027, 95 028, 95 102, 95 098, 95 091, 95 074, 95 069, 95 065, 95 043, 94 992, 94 991, 94 987, 95 021, 95 017, 95 044, 94 751, 94 429, 94 087, 76 008, 71 661, 70 812, 70 428, 68 478, 66 750, 66 204, 65 251, 65 252, 65 253, 65 254, 65 255, 64 733, 64 371, 63 423, 60 247, 59 178, 93 349, 93 316, 57 695, 55 263, 55 243, 54 218, 53 612, 53 613, 53 614, 53 615, 53 616, 52 939, 52 945, 52 946, 52 947, 52 948, 52 412, 52 414, 52 415, 52 416, 52 417, 52 017, 51 134, 49 756, 49 577, 49 544, 49 530, 49 307, 48 546, 48 181, 48 184, 48 185, 48 186, 48 055, 46 836, 46 759, 46 769, 46 727, 46 683, 46 122, 44 992, 44 077, 44 116, 44 163, 44 095, 44 041, 44 042, 44 043, 44 044, 44 045, 44 046, 43 653, 43 447, 43 252, 43 245, 42 401, 42 356, 42 357, 41 220, 41 097, 41 099, 41 106, 41 107, 38 263, 38 262, 38 191, 37 784, 37 365, 37 265, 37 266, 37 267, 37 268, 37 269, 37 059, 37 060, 37 061, 37 062, 37 063, 36 108, 36 070, 36 071, 36 072, 36 073, 36 074, 36 090, 35 544, 35 545, 35 405, 35 406, 34 077, 34 078, 34 044, 33 440, 33 206, 32 218, 31 929, 31 933, 31 934, 31 935, 31 936, 31 937, 31 940, 31 854, 31 859, 31 862, 31 864, 31 684, 31 685, 31 686, 31 687, 31 688, 31 532, 31 533, 31 534, 31 535, 31 536, 31 537, 31 538, 31 539, 31 422, 31 222, 31 139, 31 140, 31 141, 31 142, 31 143, 31 144, 31 145, 31 146, 30 918, 30 921, 30 922, 30 923, 30 924, 30 882, 30 103, 28 799, 28 777, 28 733, 28 638, 28 612, 28 632, 28 504, 28 506, 28 507, 28 513, 27 758, 27 650, 27 652, 27 653, 27 654, 27 655, 27 656, 27 526, 22 483, 20 859, 20 555, 20 556, 20 273, 20 183, 20 184, 20 066, 20 067, 19 876, 19 880, 19 681, 19 451, 19 452, 19 453, 19 245, 19 247, 19 248, 18 874, 18 875, 18 876, 18 877, 18 878, 18 879, 88 814, 17 943, 17 944, 17 371, 16 460, 15 741, 14 829, 14 522, 14 324, 14 190, 13 909, 13 563, 13 111, 12 416, 12 417, 12 418, 12 150, 12 151, 11 741, 11 606, 10 471, 10 274, 9 990, 9 837, 9 826, 9 349, 9 351, 9 253, 9 254, 8 679, 8 682, 8 683, 8 647, 8 648, 8 650, 8 568, 7 956, 8 174, 8 179, 8 022, 6 520, 5 722, 5 416, 5 442, 5 241, 5 063, 4 182, 87 998, 86 908, 85 923, 84 535, 82 418, 80 053, 79 650, 78 974, 78 169, 3 994, 3 916, 3 805, 3 738, 3 633, 3 008, 2 432, 2 194, 2 195, 2 196, 2 197, 1 417, 1 418, 4 389, 4 450, 4 451, 4 446, 47 470, 28 001, 73 336
- Última actualización: 2026-12-05
- Estado: validado
