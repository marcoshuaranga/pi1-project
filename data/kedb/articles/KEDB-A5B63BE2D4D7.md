---
articulo_id: KEDB-A5B63BE2D4D7
titulo: Sin acceso al Sistema de Trámite Documentario (STD) - causas y soluciones frecuentes
estado: validado
categoria: Aplicaciones MTC > STD
version: 1
fecha_generacion: 2026-12-04T22:36:17.897953+00:00
---

# Sin acceso al Sistema de Trámite Documentario (STD) - causas y soluciones frecuentes

## Síntoma
Usuario no puede ingresar al STD; página queda en carga indefinida; mensaje 'Usuario/Contraseña incorrecta'; no se pueden abrir o descargar archivos adjuntos; errores al abrir documentos Word desde STD; acceso denegado por falta de permisos o cuenta no registrada.

## Categoría
Aplicaciones MTC > STD

## Causa probable
- Contraseña errónea por parte del usuario (teclas mayúsculas, error tipográfico).
- Contraseña caducada o la cuenta requiere cambio de contraseña por políticas de dominio.
- Cuenta no creada o usuario no registrado en el STD.
- Permisos de acceso al STD no habilitados para el usuario.
- Restricciones administrativas o reestructuración de accesos ordenada por la OAC (requiere memo de coordinación).
- Problemas locales del equipo: credenciales genéricas almacenadas, caché/ cookies/ historial del navegador, certificados de proxy antiguos.
- Conectividad/VPN (GlobalProtect) o políticas de seguridad impiden el acceso.
- Falla general del sistema STD a nivel MTC (plataforma caída o rendimiento degradado).

## Solución
- Verificar con el usuario que ingrese correctamente su usuario y contraseña (revisar Caps Lock).
- Si el sistema indica cambio de contraseña por política, orientar al usuario a cambiarla e intentar nuevamente.
- Confirmar que la cuenta exista en STD; si no, solicitar a la coordinación administrativa que tramite la creación/habilitación ante la OACGD u oficina responsable.
- Comprobar y solicitar la habilitación de permisos para STD si el usuario carece de acceso.
- Indicar al usuario que elimine caché, historial y cookies del navegador y reinicie el navegador; volver a intentar acceso.
- Desde el equipo: eliminar credenciales genéricas guardadas y cerrar sesión de Windows; limpiar caché local y reiniciar sesión.
- Eliminar certificados de proxy antiguos desde el administrador si aplicara y reforzar políticas de navegador/entorno.
- Verificar estado del VPN/GlobalProtect y restablecer contraseña o reconectar si fuera necesario.
- Si hay indicios de falla general del STD, escalar al equipo de plataformas/sistema y comunicar al usuario que se está a la espera de la solución central.
- Si el acceso está restringido por reestructuración administrativa, indicar al usuario que su coordinación envíe el memo/relación requerida a OACGD para habilitación.
- Si no hay respuesta del usuario tras intentos de contacto, cerrar el ticket por exceso de tiempo e indicar pasos a seguir para reabrir cuando el usuario responda.

## Aplicable a
- sin acceso al std
- no puede acceder al std
- no puede ingresar al std
- problemas para ingresar al std
- problemas para acceder al std
- inconvenientes para ingresar al std
- inconvenientes para acceder al std
- no puede acceder a plataforma std
- problemas con el acceso al std
- acceso al std
- restriccion de acceso al std

## Trazabilidad
- Tickets fuente: 33 314, 26 821, 76 607, 69 455, 63 399, 63 535, 63 402, 63 386, 62 323, 61 955, 61 978, 46 899, 45 973, 91 330, 91 083, 1 791, 73 487, 68 031, 61 096, 76 599, 92 001, 89 221, 84 428, 73 434, 73 438, 73 436, 73 435, 82 692, 26 311, 21 600, 43 711, 47 980, 47 990, 22 668, 22 669, 39 232, 69 841, 85 634, 87 220, 42 793, 42 791, 42 792, 42 789, 42 790, 42 788, 42 549, 42 528, 42 519, 87 424, 74 534, 73 973, 73 895, 73 175, 72 776, 72 638, 94 100, 92 517, 91 666, 90 102, 90 104, 87 954, 84 976, 79 350, 57 051, 48 860, 48 280, 47 918, 47 919, 47 886, 47 885, 47 884, 47 883, 47 882, 47 881, 47 880, 47 879, 47 831, 47 796, 47 747, 47 748, 47 749, 47 750, 47 751, 47 752, 47 753, 47 754, 47 755, 47 768, 47 677, 47 672, 47 671, 47 670, 47 669, 47 668, 47 667, 47 666, 47 665, 47 664, 47 663, 47 662, 47 661, 47 660, 47 624, 47 515, 47 537, 47 528, 47 367, 47 389, 47 323, 47 321, 47 320, 47 319, 47 318, 47 317, 47 316, 47 315, 47 314, 47 248, 47 241, 47 213, 47 212, 47 211, 40 577, 25 167, 29 203, 6 929, 2 915, 2 916, 2 917, 2 926, 2 937, 2 938, 2 939, 2 940, 2 942, 2 943, 2 467, 2 478, 2 490, 2 516, 77 320, 77 350, 77 351, 93 139, 93 140, 93 141, 93 142, 93 143, 93 144, 93 145, 93 151, 93 152, 93 154, 93 156, 92 719, 92 721, 92 722, 92 723, 92 732, 92 733, 92 734, 92 735, 92 736, 92 737, 92 739, 92 740, 92 741, 92 742, 92 326, 92 327, 92 328, 92 329, 92 330, 92 331, 92 332, 92 333, 92 334, 92 335, 92 336, 92 304, 92 305, 92 307, 92 309, 92 310, 92 311, 92 313, 92 315, 92 318, 92 319, 92 322, 92 323, 92 324, 92 325, 55 556, 55 558, 41 174, 91 070, 90 997, 90 998, 90 999, 91 000, 91 001, 91 002, 91 004, 91 006, 90 468, 90 471, 90 472, 90 473, 90 474, 90 475, 90 477, 90 478, 90 479, 90 481, 90 482, 90 483, 90 484, 90 485, 90 486, 90 487, 90 488, 90 489, 90 490, 90 491, 31 311, 31 038, 31 047, 29 162, 29 163, 29 165, 29 166, 29 167, 28 514, 28 520, 28 528, 28 529, 28 550, 28 555, 28 556, 28 559, 28 560, 28 562, 26 787, 26 819, 26 820, 25 852, 25 853, 25 858, 25 258, 25 261, 23 728, 23 748, 22 201, 22 202, 22 203, 21 972, 21 288, 21 289, 20 432, 20 437, 20 438, 19 478, 19 480, 89 398, 89 404, 89 406, 89 409, 89 411, 89 415, 89 416, 89 420, 89 432, 89 434, 89 435, 89 436, 89 439, 89 440, 89 441, 89 453, 89 459, 89 461, 89 462, 89 463, 68 365, 58 693, 58 198, 57 599, 52 903, 52 902, 48 658, 48 409, 47 280, 47 274, 47 114, 46 654, 46 650, 46 217, 45 687, 45 356, 42 160, 17 525, 17 528, 16 350, 15 750, 15 756, 14 851, 14 852, 14 496, 14 531, 14 533, 14 165, 14 169, 14 184, 12 589, 12 618, 12 619, 10 971, 10 978, 10 532, 10 538, 9 818, 9 820, 9 514, 9 515, 9 519, 9 559, 8 247, 7 528, 7 531, 7 540, 6 901, 6 902, 6 903, 6 905, 6 915, 6 919, 6 920, 6 927, 5 913, 5 919, 5 922, 5 966, 5 967, 5 968, 5 970, 5 266, 5 268, 5 272, 3 379, 3 380, 3 381, 9 827, 26 538, 72 414, 72 415, 20 852, 52 120, 77 725, 77 726, 77 727, 77 728, 55 561, 43 339, 43 341, 42 182, 42 183, 41 779, 37 904, 35 074, 34 746, 34 750, 34 016, 33 653, 33 658, 33 663, 33 666, 33 667, 33 684, 33 221, 33 223, 33 174, 32 236, 24 789, 21 285, 88 629, 88 631, 88 632, 88 634, 88 635, 88 636, 88 637, 88 638, 88 639, 88 643, 88 570, 88 571, 88 582, 88 584, 88 585, 88 586, 88 588, 88 589, 88 591, 88 592, 88 289, 88 290, 88 291, 88 292, 88 293, 88 294, 88 295, 88 296, 4 691, 4 693, 4 694, 4 696, 4 677, 2 471, 2 199, 74 666, 74 667, 74 668, 74 462, 74 243, 71 907, 71 908, 71 909, 70 426, 70 427, 70 429, 70 431, 70 432, 70 433, 70 097, 70 090, 70 082, 70 075, 70 080, 70 079, 70 078, 70 077, 70 076, 70 074, 67 340, 67 341, 67 342, 65 861, 65 862, 65 863, 65 864, 65 865, 65 866, 65 867, 62 960, 62 954, 62 955, 62 438, 58 963, 58 964, 58 967, 58 969, 56 126, 55 182, 55 184, 50 645, 50 652, 47 798, 47 799, 47 800, 47 801, 47 802, 47 803, 47 804, 47 805, 47 806, 47 807, 85 704, 85 688, 83 838, 81 782, 81 783, 81 458, 81 460, 81 461, 81 462, 81 463, 80 320, 80 321, 80 322, 79 050, 79 051, 78 376, 95 385, 94 356, 75 650, 75 651, 75 652, 75 446, 71 660, 71 105, 69 649, 69 043, 66 932, 65 738, 65 639, 65 638, 65 598, 65 600, 64 630, 64 580, 93 487, 93 489, 93 490, 93 491, 93 492, 93 493, 93 495, 93 498, 92 320, 56 124, 55 846, 55 553, 52 421, 52 402, 52 342, 52 292, 52 230, 52 231, 52 115, 51 741, 50 793, 49 999, 49 928, 49 659, 49 311, 48 911, 48 052, 47 840, 47 653, 47 502, 47 229, 46 990, 46 652, 44 127, 43 950, 36 555, 34 375, 18 075, 16 131, 11 717, 8 566, 86 752, 86 198, 86 199, 86 200, 86 201, 86 202, 82 529, 82 448, 78 468, 78 507, 78 416, 74 555, 74 557, 80 582, 50 543, 44 190, 44 191, 85 281, 74 454, 74 455, 74 456, 74 457, 71 552, 71 553, 71 554, 71 555, 71 556, 33 783, 33 784, 29 362, 22 550, 32 194, 28 796, 26 856, 22 727, 20 641, 31 486, 45 856, 57 872, 29 466, 57 742, 1 311, 1 314, 1 315, 1 320, 71 739, 23 223, 61 372, 81 496, 70 012, 70 017, 70 018, 70 019, 70 028, 70 029, 70 030, 70 031, 70 032, 70 033, 70 014, 70 015, 70 016, 70 020, 70 021, 70 022, 70 023, 70 024, 70 025, 70 035, 69 817, 41 793, 78 204, 78 202, 49 126, 90 651, 90 658, 90 659, 90 660, 35 158, 21 606, 70 115, 70 114, 70 112, 70 111, 70 107, 70 106, 69 131, 65 271, 60 197, 59 714, 59 705, 59 331, 58 970, 58 971, 58 667, 58 616, 42 648, 2 747, 2 754, 2 752, 2 751, 2 750, 2 749, 2 748, 2 667, 2 666, 2 665, 2 671, 2 670, 2 669, 2 668, 40 707, 53 467, 52 379, 17 412, 10 972, 10 839, 8 870, 6 960, 1 530, 1 448, 1 435, 95 460, 77 215, 76 994, 76 620, 74 386, 72 781, 72 295, 72 174, 71 841, 71 136, 70 824, 70 825, 70 826, 68 720, 68 723, 68 724, 68 725, 68 726, 68 193, 66 119, 63 745, 61 320, 61 322, 61 323, 61 324, 61 325, 61 326, 57 753, 57 699, 57 700, 57 701, 57 702, 57 703, 57 596, 57 597, 56 005, 55 643, 54 912, 54 913, 54 162, 54 163, 54 164, 52 109, 51 485, 50 377, 48 913, 48 767, 48 220, 48 221, 48 222, 48 223, 48 224, 48 225, 48 226, 48 227, 48 228, 48 229, 48 192, 47 787, 47 788, 47 789, 47 790, 47 791, 47 792, 47 793, 47 786, 47 634, 47 632, 47 630, 47 635, 47 466, 47 336, 46 862, 46 831, 46 603, 46 163, 46 164, 46 165, 46 166, 46 167, 46 168, 46 169, 46 174, 46 088, 46 090, 46 091, 46 092, 46 093, 46 094, 46 095, 46 098, 45 676, 45 619, 45 265, 44 215, 43 564, 42 362, 41 747, 41 748, 41 749, 41 750, 41 751, 39 843, 39 195, 39 197, 39 198, 39 199, 91 750, 35 642, 35 643, 34 053, 34 054, 34 055, 33 934, 33 631, 32 520, 32 042, 32 044, 32 045, 32 046, 32 041, 32 043, 31 975, 31 977, 31 976, 31 613, 31 620, 30 574, 29 894, 28 634, 28 141, 27 510, 27 521, 27 525, 27 160, 27 021, 25 641, 23 939, 20 721, 20 362, 20 363, 20 385, 20 422, 20 305, 20 259, 20 178, 20 179, 20 048, 20 049, 20 050, 19 457, 19 456, 19 139, 19 141, 18 720, 18 722, 18 302, 18 303, 18 304, 89 231, 89 063, 17 414, 17 415, 17 417, 17 423, 16 752, 16 753, 16 754, 16 755, 16 756, 16 757, 16 758, 16 759, 16 760, 16 763, 16 453, 16 454, 16 254, 16 255, 16 256, 16 257, 15 747, 15 731, 15 487, 14 908, 14 805, 14 827, 14 687, 14 523, 14 360, 14 202, 13 892, 13 112, 12 626, 12 545, 11 743, 11 567, 11 568, 11 569, 11 545, 11 330, 11 119, 10 453, 9 825, 9 082, 9 083, 8 656, 8 675, 8 130, 7 397, 7 398, 7 261, 7 326, 7 140, 7 203, 7 059, 6 976, 6 655, 6 656, 6 657, 6 407, 5 500, 5 513, 5 393, 5 415, 5 240, 4 913, 4 557, 4 558, 4 185, 4 089, 3 956, 3 745, 3 746, 3 634, 3 635, 3 636, 3 184, 1 969, 2 212, 2 213, 1 685, 1 692, 1 588, 1 590, 1 591, 1 592, 1 437, 1 177, 1 178, 87 452, 87 455, 86 667, 84 124, 81 630, 80 766, 80 378, 79 992, 79 660, 79 343, 79 174, 78 586, 68 195, 58 346, 4 486, 6 800, 70 256, 50 786, 49 025, 52 835, 42 625
- Última actualización: 2026-12-04
- Estado: validado
