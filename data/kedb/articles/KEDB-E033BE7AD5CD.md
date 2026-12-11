---
articulo_id: KEDB-E033BE7AD5CD
titulo: GlobalProtect: configuración y acceso al STD (acceso remoto)
estado: validado
categoria: VPN > Habilitación del servicio
version: 1
fecha_generacion: 2026-12-05T04:04:34.461511+00:00
---

# GlobalProtect: configuración y acceso al STD (acceso remoto)

## Síntoma
El usuario no puede conectarse a GlobalProtect o no logra acceder al Sistema de Trámite Documentario (STD) desde una red externa; acceso solo desde red interna; mensajes de error al intentar conectarse o al acceder al STD.

## Categoría
VPN > Habilitación del servicio

## Causa probable
GlobalProtect no instalado o mal configurado en el equipo; cuenta de Active Directory no pertenece al grupo de VPN requerido; credenciales inválidas; requisitos de validación del equipo no cumplidos (Windows no activado, Office 365 no activo, antivirus sin firmas actualizadas); el usuario no se conecta a la VPN antes de intentar usar el STD.

## Solución
1) Verificar e instalar/configurar GlobalProtect en el equipo del usuario (se puede realizar por soporte remoto). 2) Validar credenciales del usuario en Active Directory. 3) Comprobar pertenencia al grupo VPN correspondiente; si no pertenece, gestionar habilitación mediante el coordinador administrativo (enviar correo a [CORREO] para solicitar habilitación). 4) Ejecutar los 3 filtros de validación: Windows activado, Microsoft Office 365 activo y antivirus (ej. Windows Defender) con firmas actualizadas. 5) Indicar al usuario que debe conectarse a la VPN (GlobalProtect) antes de acceder al STD desde redes externas. 6) Opcional: agregar acceso directo para conexión remota si se requiere. 7) Si persiste el problema, realizar soporte remoto (Anydesk) y escalar al área correspondiente.

## Aplicable a
Usuarios que requieren acceso remoto al STD; equipos con Windows (personales o corporativos); casos donde GlobalProtect no está instalado, mal configurado o la cuenta no pertenece al grupo VPN en AD; coordinadores administrativos que gestionan habilitaciones de acceso.

## Trazabilidad
- Tickets fuente: 61 945, 89 276, 89 275, 89 274, 89 273, 89 263, 89 258, 89 256, 89 255, 89 253, 89 252, 89 251, 89 250, 89 249, 79 117, 79 119, 92 103, 75 825, 74 725, 43 108, 43 109, 43 110, 43 111, 43 112, 43 113, 43 114, 43 115, 43 116, 43 117, 43 118, 43 119, 43 120, 43 121, 43 122, 43 123, 43 124, 43 125, 43 126, 43 128, 43 129, 43 130, 43 131, 43 132, 43 133, 43 134, 43 135, 43 136, 43 137, 43 138, 43 139, 43 140, 43 141, 43 142, 43 143, 72 929, 67 642, 67 643, 66 426, 46 257, 46 012, 46 007, 45 993, 45 496, 45 275, 45 217, 44 665, 44 666, 44 667, 44 668, 44 669, 44 670, 44 671, 44 672, 44 673, 44 674, 44 675, 44 676, 44 677, 44 678, 44 679, 44 680, 44 681, 44 682, 44 683, 44 684, 44 685, 44 686, 44 687, 44 594, 44 595, 44 596, 44 597, 44 598, 44 599, 44 600, 44 601, 44 602, 44 603, 44 604, 43 390, 43 158, 43 159, 43 160, 43 161, 42 812, 42 813, 42 814, 42 815, 42 816, 42 817, 42 818, 42 819, 42 820, 42 821, 42 822, 42 823, 42 824, 42 825, 42 826, 42 827, 42 828, 42 829, 42 830, 42 831, 42 832, 42 833, 42 834, 42 835, 42 836, 42 837, 42 838, 42 839, 42 840, 42 841, 42 842, 42 843, 42 844, 67 270, 67 269, 67 268, 64 993, 46 300, 41 013, 41 015, 41 016, 39 557, 39 485, 39 486, 39 487, 39 488, 39 489, 39 490, 39 491, 39 492, 39 493, 39 494, 39 404, 37 425, 34 358, 33 155, 33 169, 33 162, 33 157, 33 156, 33 150, 33 160, 29 908, 29 118, 21 496, 18 257, 17 132, 14 321, 13 989, 13 987, 6 508, 5 473, 3 544, 3 504, 3 503, 19 085, 3 543, 76 013, 90 649, 76 609, 77 636, 75 451, 75 394, 75 234, 68 196, 67 720, 67 452, 62 578, 62 573, 62 477, 62 087, 82 217, 79 787, 79 755, 79 508, 75 397, 75 399, 68 595, 66 967, 66 877, 66 868, 66 988, 72 675, 72 673, 72 656, 72 653, 82 091, 82 089, 82 021, 82 016, 77 648, 61 254, 3 347, 77 066, 77 060, 77 057, 77 054, 77 051, 77 044, 75 248, 74 647, 74 645, 74 632, 74 631, 73 658, 73 648, 73 486, 73 147, 73 145, 73 142, 73 140, 73 138, 73 135, 73 134, 73 017, 72 710, 72 172, 72 153, 72 120, 71 155, 70 643, 70 647, 70 650, 70 323, 69 448, 69 087, 67 000, 66 224, 65 807, 65 673, 65 672, 65 670, 65 671, 65 674, 65 669, 65 665, 63 160, 62 405, 62 099, 61 873, 61 717, 61 716, 61 715, 61 712, 78 954, 75 218, 51 584, 61 249, 61 253, 61 252, 93 935, 93 949, 61 695, 61 244, 61 250, 84 238, 65 599, 63 832, 63 381, 61 731, 61 730, 58 819, 20 981, 76 016, 76 010, 69 854, 56 048, 60 839, 58 932, 55 537
- Última actualización: 2026-12-05
- Estado: validado
