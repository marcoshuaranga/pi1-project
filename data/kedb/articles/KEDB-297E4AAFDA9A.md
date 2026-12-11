---
articulo_id: KEDB-297E4AAFDA9A
titulo: VPN - GlobalProtect: instalación, configuración y resolución cuando no inicia
estado: validado
categoria: VPN > No accede al servicio
version: 1
fecha_generacion: 2026-12-05T04:04:15.606914+00:00
---

# VPN - GlobalProtect: instalación, configuración y resolución cuando no inicia

## Síntoma
GlobalProtect no inicia o no conecta; requiere instalación/configuración tras cambio o formateo de PC; error al iniciar sesión en GlobalProtect; necesidad de configurar acceso para STD (externo/interno).

## Categoría
VPN > No accede al servicio

## Causa probable
- Usuario no autorizado para trabajo remoto o no registrado en AD/relación de personal para acceso remoto.
- Cliente GlobalProtect no instalado, mal instalado o configuración dañada tras formateo/cambio de equipo.
- Credenciales del usuario no configuradas o desactualizadas en el cliente VPN.
- Perfil de conexión para STD o STD externo no configurado correctamente.
- Problemas de conectividad local (red/firewall) que impiden la conexión al gateway VPN.
- Cuenta deshabilitada, sin vigencia o pendiente de activación por parte de Operaciones.

## Solución
- Verificar en Active Directory (AD) que el usuario esté autorizado para trabajo remoto y figure en la relación de personal correspondiente. Si no está autorizado, coordinar con RR.HH. o Operaciones para regularizar el acceso.
- Si el usuario no está autorizado y es necesario acceso temporal, solicitar a Operaciones la activación excepcional de la cuenta por periodo limitado (por ejemplo, 3 días hábiles) y documentar la excepción.
- Instalar la versión soportada de GlobalProtect en el equipo del usuario cuando corresponda (nuevo equipo o formateo).
- Configurar el perfil de conexión y las credenciales del usuario en GlobalProtect; probar la conexión y solicitar conformidad del usuario.
- Configurar el perfil específico para STD o STD externo cuando aplique (importar/seleccionar el portal/gateway correcto y parámetros de STD).
- Verificar conectividad local: pruebas de red, comprobación de firewall/antivirus que puedan bloquear el cliente VPN y resolución de problemas de red si es necesario.
- Si la incidencia requiere cambios de cuentas o políticas, escalar y coordinar con el equipo de Operaciones para activar/corregir la cuenta y notificar al usuario.
- Registrar las acciones realizadas (instalación, configuración, excepciones otorgadas y vigencia) y cerrar cuando el usuario confirme que la VPN queda operativa.

## Aplicable a
- vpn - global protect no inicia
- vpn - instalacion y configuracion de global protect
- vpn - instalacion y configuracion de global protect para el std
- vpn global protect - instalacion
- vpn - configuracion globalprotect
- vpn - no inicia sesion global protec
- vpn - configurar global protect para std externo
- vpn - instalacion y configuracion de global protect para el std (copia 10)
- vpn - instalacion y configuracion de global protect para el std (copia 11)
- vpn - instalacion y configuracion de global protect para el std (copia 12)
- vpn - instalacion y configuracion de global protect para el std (copia 21)
- vpn - global protect no inicia (copia 4)
- vpn - global protect no inicia (copia 4) (copia)

## Trazabilidad
- Tickets fuente: 49 087, 91 467, 73 939, 42 554, 42 486, 42 490, 74 387, 74 389, 74 388, 95 649, 94 993, 94 696, 94 710, 94 544, 78 028, 77 441, 75 599, 74 735, 74 685, 74 641, 74 550, 74 591, 73 865, 73 771, 72 948, 72 651, 65 422, 64 800, 64 528, 64 002, 62 753, 62 368, 62 162, 61 872, 61 581, 61 635, 61 507, 60 622, 60 447, 60 191, 58 973, 58 595, 58 127, 94 085, 94 109, 93 912, 93 795, 93 405, 93 337, 93 268, 92 544, 58 000, 57 355, 57 367, 57 322, 56 773, 56 695, 56 560, 56 440, 55 769, 55 706, 55 532, 55 456, 55 441, 55 404, 54 357, 54 427, 53 910, 53 326, 53 104, 52 961, 52 201, 52 164, 51 901, 51 900, 51 536, 51 356, 51 280, 48 740, 48 490, 46 980, 46 911, 46 900, 46 848, 46 175, 45 759, 45 624, 45 622, 45 309, 45 277, 44 862, 41 641, 41 539, 41 423, 40 889, 39 599, 39 308, 38 901, 38 574, 38 555, 38 395, 38 245, 91 884, 90 924, 37 943, 37 169, 36 357, 35 691, 35 404, 35 204, 34 542, 34 484, 33 826, 33 725, 33 480, 33 238, 32 859, 32 029, 31 772, 30 049, 29 754, 29 265, 28 264, 27 899, 27 288, 22 341, 21 645, 20 552, 18 772, 89 875, 88 323, 17 789, 16 417, 15 960, 15 778, 14 671, 7 026, 6 995, 5 844, 5 494, 4 311, 3 085, 2 051, 764, 87 761, 87 709, 87 425, 86 903, 86 574, 85 479, 85 108, 84 693, 84 418, 84 093, 83 848, 83 595, 83 585, 83 574, 83 038, 82 453, 82 367, 79 191, 79 154, 78 708, 61 637, 61 926, 61 951, 62 174, 65 436, 83 056, 83 065, 94 712, 46 849, 46 855, 51 281, 51 283, 55 405, 55 407, 61 536, 61 636, 33 838, 77 410, 15 642, 77 411, 94 347, 51 225, 46 928, 40 217, 36 623, 34 846, 34 676, 34 470, 33 017, 25 399, 15 821, 84 989, 83 905, 83 456, 83 428, 78 963, 34 471, 83 419, 83 417, 62 282, 53 683, 43 093, 42 954, 42 895, 42 757, 42 699, 42 505, 42 326, 41 995, 42 336, 42 005, 42 337, 42 006, 42 506, 42 007, 42 507, 42 508, 42 509, 42 510, 42 511, 42 512, 42 513, 42 328, 41 997, 42 514, 42 515, 42 516, 42 700, 42 701, 42 702, 42 703, 42 704, 42 705, 42 706, 42 329, 41 998, 42 708, 43 094, 62 284, 42 330, 41 999, 42 331, 42 000, 42 332, 42 001, 42 333, 42 002, 42 334, 42 003, 42 335, 42 004, 42 327, 41 996, 48 412, 56 067, 55 639, 55 421, 47 230, 77 767, 90 807, 90 806, 86 084, 84 987, 84 984
- Última actualización: 2026-12-05
- Estado: validado
