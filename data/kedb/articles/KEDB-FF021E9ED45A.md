---
articulo_id: KEDB-FF021E9ED45A
titulo: Configuración de cuenta de dominio y perfil de usuario (incluye aplicativos, correo e impresora)
estado: validado
categoria: Cuenta de usuario > Alta
version: 1
fecha_generacion: 2026-12-05T03:59:07.089910+00:00
---

# Configuración de cuenta de dominio y perfil de usuario (incluye aplicativos, correo e impresora)

## Síntoma
Usuario nuevo o con cambio de equipo sin acceso al dominio; inicio de sesión falla; perfil de dominio no habilitado; correo no sincroniza; impresora no configurada; requerimiento de aplicativos solicitados en formulario.

## Categoría
Cuenta de usuario > Alta

## Causa probable
Cuenta de dominio no creada o no habilitada en Active Directory; equipo no unido al dominio o perfil local no migrado; contraseña genérica no modificada; aplicativos no instalados; configuración de correo/impresora pendiente; permisos de perfil o grupos incompletos.

## Solución
1) Verificar solicitud y datos del usuario (nombre, DNI, puesto, equipo asignado y formulario de aplicativos).
2) Crear o habilitar la cuenta en Active Directory y asignar los grupos y permisos correspondientes.
3) Unir el equipo al dominio (si aplica) y reiniciar. Iniciar sesión con las credenciales provisionales proporcionadas.
4) Levantar/activar el perfil de usuario en el equipo: comprobar carpeta de perfil, permisos y políticas de red.
5) Entregar credenciales al usuario y recomendar el cambio inmediato de la contraseña genérica por una contraseña fuerte (mayúsculas, minúsculas, números y símbolos).
6) Configurar la cuenta de correo en el cliente correspondiente y verificar sincronización.
7) Instalar y configurar los aplicativos solicitados según el formulario de solicitudes; verificar licencias y accesos.
8) Configurar impresoras necesarias y probar impresión.
9) Validar acceso a recursos compartidos y unidades mapeadas, así como políticas de seguridad y perfiles roaming (si aplican).
10) En caso de cambio de equipo: migrar datos del perfil anterior al nuevo, reinstalar aplicativos solicitados y comprobar que las políticas aplicadas sean las mismas.
11) Informar al usuario del usuario habilitado y pasos realizados; documentar credenciales entregadas y cerrar ticket una vez el usuario confirme acceso y funcionamiento.
En caso de errores persistentes, recopilar logs de inicio de sesión, evento de dominio y comunicarlos al área de infraestructura AD para exámenes más profundos.

## Aplicable a
- Nuevos ingresos
- Cambio de equipo
- Perfiles de dominio no habilitados
- Solicitudes de instalación de aplicativos
- Configuración de correo y/o impresora en equipos del MTC

## Trazabilidad
- Tickets fuente: 19 092, 19 313, 19 319, 19 330, 19 340, 19 051, 19 065, 19 074, 19 086, 19 098, 19 154, 19 171, 18 982, 18 965, 18 973, 18 989, 18 951, 18 558, 18 324, 18 332, 18 344, 18 431, 18 440, 18 525, 18 540, 18 593, 18 611, 18 627, 18 633, 18 640, 18 649, 18 659, 18 735, 18 743, 18 752, 18 371, 78 066, 72 995, 57 323, 66 536, 63 648, 56 132, 6 230, 77 021, 77 030, 66 166, 66 170, 66 176, 66 215, 65 560, 58 979, 58 988, 58 989, 52 410, 45 986, 41 026, 38 496, 36 939, 36 941, 36 942, 36 940, 34 736, 34 697, 34 698, 32 075, 32 084, 32 085, 32 087, 27 890, 27 505, 27 051, 27 058, 27 059, 27 060, 26 838, 26 841, 26 842, 26 843, 26 844, 24 993, 22 802, 22 807, 22 808, 22 809, 22 810, 22 811, 89 747, 89 748, 89 749, 89 737, 17 847, 17 862, 17 863, 17 864, 17 865, 17 866, 17 867, 17 868, 17 869, 17 870, 17 871, 17 872, 17 873, 17 874, 17 165, 17 182, 17 183, 17 184, 17 185, 17 186, 17 187, 17 188, 17 189, 17 190, 17 191, 17 192, 17 193, 17 194, 17 195, 17 196, 12 728, 12 744, 12 745, 12 746, 12 747, 12 748, 12 749, 12 750, 12 751, 12 752, 12 753, 12 754, 12 755, 12 756, 12 757, 12 438, 12 457, 12 458, 12 459, 12 460, 12 461, 12 462, 12 463, 12 464, 12 465, 12 466, 12 467, 12 468, 12 469, 12 470, 10 847, 6 592, 6 593, 6 515, 6 204, 6 225, 6 226, 6 227, 6 228, 6 229, 6 231, 6 232, 6 233, 6 234, 6 235, 6 236, 6 237, 6 238, 6 239, 6 240, 6 241, 4 786, 4 787, 4 788, 4 789, 4 790, 4 791, 4 792, 4 793, 4 794, 4 795, 4 796, 4 797, 2 697, 2 700, 2 703, 2 706, 2 709, 2 712, 2 715, 2 718, 2 673, 2 676, 2 679, 2 685, 2 688, 2 691, 2 430, 2 462, 2 619, 2 631, 2 341, 2 338, 2 335, 2 332, 2 329, 2 326, 2 323, 2 320, 2 317, 1 060, 1 061, 1 062, 1 063, 1 064, 1 065, 1 066, 1 067, 1 068, 1 069, 1 070, 1 071, 1 072, 1 073, 1 074, 1 075, 1 076, 1 077, 1 078, 1 079, 1 080, 1 081, 1 082, 1 083, 1 084, 1 085, 1 086, 1 087, 1 088, 1 089, 87 009, 82 409, 79 134, 32 086, 57 446, 92 339, 8 240, 8 241, 2 694, 2 398, 2 023, 2 031, 2 037, 2 058, 1 601, 1 624, 1 640, 1 769, 1 777, 2 829, 2 408, 2 421, 2 446, 35 388, 32 347, 32 350, 32 351, 32 352, 32 353, 32 354, 74 313, 61 670, 79 589, 79 590, 40 179, 40 105, 34 809, 92 393, 92 394, 92 395, 92 396, 92 397, 92 398, 92 399, 92 400, 92 401, 48 638, 48 886, 33 003, 32 611, 24 621, 8 250, 8 249, 67 854, 67 853, 51 474, 47 742, 44 188, 91 861, 91 519, 91 182, 91 212, 91 218, 91 225, 91 233, 90 898, 90 790, 90 764, 36 963, 29 693, 27 836, 27 494, 26 553, 26 597, 25 724, 25 735, 24 920, 24 855, 24 861, 17 998, 18 002, 18 003, 18 006, 18 005, 18 001, 18 004, 18 007, 18 008, 18 009, 17 991, 16 582, 11 156, 10 253, 8 921, 8 557, 7 103, 6 086, 22 530, 22 536, 22 537, 22 535, 88 003, 75 422, 74 886, 74 889, 74 890, 74 891, 74 892, 74 893, 74 895, 74 894, 74 071, 74 074, 73 227, 73 139, 71 178, 70 683, 70 685, 70 686, 70 688, 70 687, 70 689, 68 997, 68 995, 68 996, 68 994, 68 993, 68 992, 68 991, 68 990, 68 989, 68 988, 54 007, 87 626, 87 964, 87 627, 86 181, 84 643, 84 661, 84 636, 83 530, 83 529, 81 217, 81 059, 81 058, 81 057, 81 056, 80 900, 80 903, 80 901, 80 902, 80 440, 80 441, 80 442, 80 443, 80 444, 79 703, 79 707, 79 706, 79 705, 79 704, 78 815, 78 816, 78 814, 78 813, 78 812, 68 998, 6 783, 6 569, 6 566, 5 189, 4 542, 4 340, 4 423, 4 011, 1 614, 3 349, 3 359, 3 175, 3 190, 2 850, 2 865, 2 877, 2 887, 2 909, 82 466, 82 467, 82 465, 81 631, 81 668, 81 666, 81 478, 81 470, 22 699, 15 094, 78 060, 72 971, 53 318, 2 176, 2 178, 53 784, 41 272, 41 268, 41 074
- Última actualización: 2026-12-05
- Estado: validado
