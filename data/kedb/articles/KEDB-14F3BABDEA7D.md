---
articulo_id: KEDB-14F3BABDEA7D
titulo: No accede al servicio VPN / Problemas de conexión remota via VPN
estado: validado
categoria: VPN > No accede al servicio
version: 1
fecha_generacion: 2026-12-05T04:03:08.454466+00:00
---

# No accede al servicio VPN / Problemas de conexión remota via VPN

## Síntoma
Usuario no puede conectarse a la VPN o al Escritorio Remoto; GlobalProtect muestra conectado pero no hay acceso remoto; errores al conectar por nombre de equipo; equipo no responde a ping; acceso intermitente o muy lento.

## Categoría
VPN > No accede al servicio

## Causa probable
Cuenta de usuario expirada; usuario no agregado al grupo VPN o no tiene permiso al HOST en AD; configuración incorrecta del cliente VPN (GlobalProtect/Global Project) o del Escritorio Remoto; entradas de RDP con hostname desactualizado; equipo remoto apagado o fuera de red; conexión a Internet del usuario con baja velocidad; restricción institucional al acceso remoto; incidencia general del proveedor; solicitud de bloqueo por pérdida de equipo (medida de seguridad).

## Solución
1) Verificar vigencia de la cuenta y, si está expirada, solicitar OS/autoridad correspondiente para ampliar/habilitar la cuenta y validar acceso. 2) Comprobar pertenencia a grupos en AD (Grupo_VPN_STD y permisos al HOST); solicitar a RRHH/Operaciones que agreguen al usuario si corresponde. 3) Revisar y corregir la configuración del cliente VPN (GlobalProtect/Global Project) en el equipo del usuario; reinstalar/configurar si es necesario. 4) Si no conecta por nombre de equipo, probar y configurar conexión remota por dirección IP y actualizar entradas RDP con la IPv4 correcta coordinando con el técnico de piso. 5) Verificar que el equipo remoto esté encendido y respondiendo a ping; solicitar a un compañero que encienda el equipo si procede. 6) Brindar soporte remoto para pruebas de funcionamiento y validación. 7) Si la conectividad local es baja, recomendar contacto con el proveedor de Internet. 8) Informar al usuario cuando se trate de una falla general y escalar/coordinador con el proveedor; comunicar la resolución. 9) Ante pérdida de equipo, proceder con la deshabilitación de acceso remoto por seguridad.

## Aplicable a
- Usuarios que no pueden acceder al VPN (GlobalProtect)
- Conexión de Escritorio Remoto vía VPN
- Cuentas expiradas o sin permisos en Active Directory
- Equipos apagados o no alcanzables por ping
- Ambientes con restricción institucional al acceso remoto
- Casos de baja velocidad de Internet
- Incidencias generales por proveedor
- Solicitudes de bloqueo por pérdida de equipo

## Trazabilidad
- Tickets fuente: 75 892, 75 024, 74 726, 73 451, 71 791, 71 667, 71 707, 71 709, 70 160, 68 261, 66 836, 66 857, 65 287, 65 290, 65 316, 65 121, 65 046, 64 923, 64 691, 64 129, 62 339, 61 863, 61 854, 61 690, 61 634, 61 613, 61 559, 61 505, 61 368, 61 367, 60 657, 93 375, 93 042, 57 403, 54 686, 51 791, 51 703, 50 842, 49 822, 49 332, 48 604, 46 975, 46 876, 46 820, 46 821, 46 717, 46 715, 46 705, 46 676, 46 624, 46 315, 45 724, 44 740, 44 614, 44 568, 43 384, 43 223, 42 773, 42 692, 40 822, 40 351, 40 725, 40 696, 40 632, 39 853, 39 517, 39 518, 39 637, 39 635, 39 588, 39 547, 39 544, 39 541, 39 519, 39 497, 39 364, 39 110, 38 980, 38 783, 38 302, 90 529, 37 176, 36 617, 36 118, 88 899, 88 725, 86 553, 86 544, 86 375, 84 354, 83 843, 82 263, 22 265, 22 438, 21 866, 75 124, 31 831, 20 649, 22 055, 21 389, 22 581, 34 091, 21 335, 21 222, 31 693, 22 308, 31 793, 26 962, 37 531, 37 529, 37 528, 71 592, 71 594, 71 595, 71 602, 71 557, 65 069, 62 083, 61 166, 58 687, 56 939, 56 937, 56 102, 54 908, 54 213, 47 218, 44 817, 44 791, 44 254, 41 384, 41 383, 41 382, 41 108, 40 118, 39 994, 38 388, 38 380, 38 377, 34 093, 33 250, 32 763, 31 059, 31 060, 26 734, 26 683, 21 016, 20 774, 20 755, 20 683, 18 136, 18 154, 18 153, 15 782, 14 656, 13 975, 12 507, 8 948, 8 949, 8 866, 7 187, 7 185, 7 184, 6 696, 6 488, 6 027, 6 020, 6 021, 6 022, 6 023, 6 024, 1 269, 1 008, 1 020, 641, 638, 85 289, 1 283, 74 800, 74 804, 74 792, 78 650, 78 647, 78 643, 78 641, 95 813, 73 893, 72 073, 71 128, 71 127, 60 360, 52 144, 91 906, 91 908, 20 921, 89 663, 14 669, 12 179, 5 654, 80 406, 66 627, 61 598, 49 363, 49 361, 47 276, 40 589, 40 586, 40 585, 39 069, 31 807, 28 754, 51 466, 43 184, 39 612, 39 728, 30 098, 29 174, 27 103, 37 162, 42 417, 75 071, 43 687, 77 516, 69 791, 18 356, 18 357, 57 421, 57 183, 21 095, 76 177, 68 037, 68 036, 46 244, 93 123, 92 791, 53 350, 52 455, 52 454, 52 055, 52 007, 51 435, 51 219, 51 216, 51 197, 50 822, 50 802, 48 063, 88 930, 88 726, 88 722, 88 721, 88 435, 88 423, 82 324, 82 070, 82 068
- Última actualización: 2026-12-05
- Estado: validado
