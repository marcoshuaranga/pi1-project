---
articulo_id: KEDB-C1B15BFEE706
titulo: STD - Problemas de acceso por credenciales (no ingresa / no valida / Word pide credenciales)
estado: validado
categoria: Aplicaciones MTC > STD
version: 1
fecha_generacion: 2026-12-05T04:01:50.387541+00:00
---

# STD - Problemas de acceso por credenciales (no ingresa / no valida / Word pide credenciales)

## Síntoma
El usuario no puede ingresar a la aplicación STD o al documento Word asociado; el sistema indica que las credenciales no son válidas, pide usuario/contraseña o no reconoce la cuenta.

## Categoría
Aplicaciones MTC > STD

## Causa probable
Causas comunes detectadas: 1) El usuario no tiene cuenta STD creada o su cuenta SSO está suspendida/bloqueada. 2) Contraseña incorrecta o requiere restablecimiento (contraseña vencida/temporal). 3) Uso de enlace/URL erróneo para ingresar al STD. 4) Credenciales almacenadas en Windows Credential Manager conflictivas. 5) Documentos Word protegidos requieren las credenciales del dominio (usuario PC) en lugar de otra cuenta.

## Solución
Procedimiento recomendado (orden de verificación y acciones): 1) Confirmar el síntoma exacto y preguntar si el problema ocurre al ingresar al portal STD o al abrir un documento Word adjunto. 2) Verificar que el usuario tenga cuenta STD creada: si no, solicitar que envíe su correo al área correspondiente para creación ([CORREO]). 3) Revisar estado de la cuenta SSO/AD: desbloquear o reactivar si está suspendida. 4) Si la contraseña no es reconocida, restablecerla desde Active Directory y asignar contraseña temporal; pedir al usuario cambiarla en su primer inicio. 5) Indicar al usuario usar las credenciales de su PC/dominio cuando el Word solicite usuario/contraseña (dominio\usuario o usuario@dominio según configuración). 6) Confirmar que están usando la URL correcta del STD; corregir el link si es necesario. 7) En equipos Windows con problemas persistentes, abrir Credential Manager (Administrador de credenciales) y eliminar las credenciales guardadas relacionadas; luego ejecutar gpupdate /force y reiniciar el equipo. 8) Probar nuevamente ingreso al STD y apertura del documento. 9) Si persiste, escalar con logs de SSO/AD y capturas del error para análisis por el equipo de infraestructura.

## Aplicable a
- STD (Sistema de Trámite Documentario)
- SSO / Cuenta de usuario en Active Directory
- Documentos Word protegidos que solicitan credenciales
- Equipos Windows (Credential Manager, GPUPDATE)

## Trazabilidad
- Tickets fuente: 94 116, 90 075, 89 068, 75 237, 95 094, 30 238, 47 231, 31 131, 29 856, 27 589, 16 282, 16 295, 16 279, 15 919, 14 759, 4 427, 32 072, 16 275, 15 408, 9 988, 34 650, 68 582, 30 150, 25 590, 72 063, 57 057, 52 718, 52 713, 52 679, 52 724, 49 453, 49 448, 49 340, 49 227, 49 226, 49 225, 49 224, 48 880, 48 879, 48 878, 48 877, 48 876, 48 875, 48 874, 48 873, 48 620, 48 619, 48 618, 48 617, 48 616, 48 615, 48 088, 48 080, 48 079, 48 077, 48 064, 47 955, 47 946, 47 943, 47 557, 47 556, 47 553, 47 551, 47 549, 47 546, 47 545, 43 936, 42 268, 41 482, 41 483, 40 421, 37 880, 36 681, 36 487, 36 486, 36 485, 36 492, 36 496, 36 497, 36 498, 36 500, 36 501, 36 502, 36 503, 36 476, 36 547, 36 495, 36 484, 36 375, 36 069, 36 075, 36 076, 36 077, 36 079, 36 083, 36 084, 35 267, 35 022, 33 679, 33 678, 33 677, 33 676, 33 675, 33 202, 32 752, 32 755, 31 905, 31 904, 31 819, 31 651, 31 650, 31 608, 31 591, 31 292, 31 298, 31 054, 31 049, 31 036, 31 031, 31 029, 30 754, 30 762, 30 767, 30 769, 30 408, 29 859, 29 849, 29 847, 29 843, 29 810, 29 806, 29 567, 29 515, 29 498, 29 497, 29 494, 29 490, 29 434, 28 871, 27 966, 27 959, 27 867, 27 863, 27 862, 27 859, 27 855, 27 854, 27 850, 27 845, 27 841, 27 837, 27 830, 27 602, 27 597, 27 592, 27 244, 27 274, 26 802, 26 769, 26 768, 26 340, 26 242, 24 956, 23 577, 22 025, 21 806, 21 810, 21 816, 21 432, 20 579, 20 570, 20 399, 20 397, 20 408, 20 409, 20 411, 20 417, 20 226, 19 818, 19 795, 19 794, 19 700, 19 692, 19 693, 19 694, 19 695, 19 224, 19 223, 19 221, 19 191, 19 192, 19 194, 19 196, 19 208, 19 209, 19 210, 19 211, 19 212, 19 213, 19 214, 19 218, 19 220, 19 199, 18 734, 18 316, 18 313, 18 312, 17 726, 17 445, 94 260, 94 233, 94 227, 91 409, 88 214, 81 723, 79 356, 79 152, 16 822, 16 764, 16 777, 16 747, 16 735, 16 782, 16 795, 16 479, 16 478, 16 259, 16 262, 15 416, 15 394, 15 068, 14 826, 14 809, 13 610, 10 329, 10 326, 3 824, 3 823, 3 822, 2 860, 2 861, 2 862, 2 869, 2 870, 2 871, 2 873, 2 874, 2 875, 2 848, 2 849, 2 847, 2 846, 2 845, 2 844, 2 843, 2 841, 2 839, 2 838, 2 835, 2 833, 2 832, 2 831, 2 876, 46 843, 41 266, 19 386, 88 117, 87 845, 86 154, 86 052, 85 941, 85 439, 84 892, 82 745, 33 349, 39 116, 33 347, 73 522, 71 223, 57 418, 56 841, 78 809, 319
- Última actualización: 2026-12-05
- Estado: validado
