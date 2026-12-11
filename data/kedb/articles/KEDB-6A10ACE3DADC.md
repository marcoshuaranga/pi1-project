---
articulo_id: KEDB-6A10ACE3DADC
titulo: STD Cero Papel - SignNet/credenciales no reconocidos y errores al firmar/generar documentos
estado: validado
categoria: Aplicaciones MTC > STD
version: 1
fecha_generacion: 2026-12-05T04:01:19.608673+00:00
---

# STD Cero Papel - SignNet/credenciales no reconocidos y errores al firmar/generar documentos

## Síntoma
Al intentar usar STD Cero Papel: no reconoce el aplicativo SignNet o la firma digital (token), solicita credenciales repetidamente, no inicia el STD, error al firmar o al generar documentos, documentos no visibles, o pantalla pide usuario/contraseña.

## Categoría
Aplicaciones MTC > STD

## Causa probable
Instalación corrupta o ausencia del aplicativo SignNet; credenciales almacenadas en Windows o en navegador que entran en conflicto; cuenta de usuario inactiva o contraseña inválida; token digital no reconocido o sin firmar; caché/temporales del navegador que generan conflicto; falta de aprobación RENIEC; problemas de red o conectividad local.

## Solución
1) Verificar estado de la cuenta (fecha de vigencia). Si el error es 'Usuario o contraseña inválidos', solicitar reactivación o enviar correo a la mesa indicada. 2) Reinstalar/instalar SignNet y validar que el servicio y drivers del token estén activos. 3) Verificar que el token firme en Refirma (o herramienta de prueba). 4) Eliminar credenciales conflictivas en el Administrador de credenciales de Windows y borrar contraseñas guardadas en el navegador. 5) Limpiar temporales y caché del navegador; probar en modo incógnito o con MS Edge; si procede, habilitar acceso temporalmente hasta resolver (medida excepcional). 6) Confirmar que el usuario ingresa al documento con el mismo usuario y contraseña que usa para su PC si aplica. 7) Solicitar captura de pantalla y número celular si persisten errores; pedir foto del punto de red si hay falta de conectividad. 8) Si corresponde, esperar la aprobación RENIEC antes de firmar. 9) Crear acceso directo del STD en el escritorio y orientar al usuario para nuevas pruebas; documentar conformidad del usuario cuando se solucione. 10) Escalar al área correspondiente si problema es de red, cuenta o aprobación externa.

## Aplicable a
- STD Cero Papel
- SignNet (instalación y reinstalación)
- Token/firmas digitales (Refirma)
- Credenciales de Windows (Administrador de credenciales)
- Navegadores (Edge/Chrome, modo incógnito)
- Conectividad de red local
- Aprobaciones RENIEC / cuentas administrativas

## Trazabilidad
- Tickets fuente: 35 922, 48 687, 94 832, 57 723, 55 787, 6 797, 55 789, 55 790, 55 791, 55 794, 55 795, 55 788, 94 877, 94 864, 92 720, 49 796, 32 688, 78 051, 93 039, 17 497, 29 193, 35 695, 52 769, 46 927, 32 304, 32 162, 25 442, 25 360, 25 297, 25 300, 25 323, 20 789, 25 365, 25 367, 25 377, 25 302, 25 332, 41 581, 56 770, 77 819, 16 631, 94 946, 95 876, 94 953, 64 117, 60 249, 56 777, 56 584, 50 855, 49 740, 49 102, 48 744, 48 331, 47 913, 47 724, 47 388, 42 928, 41 605, 41 079, 40 929, 34 172, 25 023, 24 728, 19 140, 19 127, 89 329, 89 306, 88 593, 88 434, 88 340, 88 325, 16 646, 16 588, 6 596, 4 104, 3 731, 1 172, 19 129, 19 130, 40 930, 19 128, 17 113, 95 040, 63 763, 36 153, 84 852, 56 799, 36 535, 26 636, 21 751, 89 097, 85 295, 82 577, 78 751, 37 949, 87 953, 85 198, 95 987, 95 927, 95 900, 95 899, 95 837, 95 860, 95 760, 95 742, 95 751, 95 759, 95 733, 95 626, 95 588, 95 577, 95 487, 95 440, 95 341, 95 162, 95 147, 95 062, 94 999, 94 939, 94 860, 94 909, 94 910, 94 952, 94 773, 94 834, 94 801, 94 767, 77 673, 77 303, 76 988, 76 859, 74 323, 65 565, 63 771, 63 602, 63 480, 59 873, 93 222, 92 961, 92 237, 56 734, 55 907, 53 438, 51 519, 51 241, 50 021, 46 936, 46 901, 45 804, 45 352, 40 046, 40 074, 38 264, 38 090, 37 950, 34 335, 33 506, 33 492, 33 364, 33 281, 33 244, 33 203, 32 869, 32 740, 32 309, 29 993, 29 901, 29 885, 29 861, 29 620, 29 550, 29 506, 29 426, 29 354, 29 325, 29 294, 29 282, 29 254, 29 209, 29 191, 29 133, 29 096, 29 108, 28 997, 28 960, 28 561, 28 494, 28 467, 28 397, 28 379, 28 364, 28 281, 27 746, 27 587, 27 451, 26 348, 25 558, 24 806, 21 938, 21 890, 21 543, 20 836, 20 821, 20 516, 20 131, 19 445, 19 244, 19 001, 19 000, 18 091, 89 872, 89 838, 89 079, 17 642, 17 689, 17 550, 17 317, 15 973, 15 984, 15 517, 14 654, 6 615, 5 736, 5 678, 5 521, 4 339, 4 147, 3 637, 3 500, 2 644, 2 453, 958, 758, 88 020, 87 708, 87 254, 86 652, 86 291, 85 436, 84 557, 84 537, 83 758, 78 973, 95 064, 29 212, 29 295, 29 304, 29 328, 29 372, 29 431, 29 470, 29 906, 95 012, 94 915, 27 588, 94 941, 94 947, 94 949, 95 019, 95 050, 95 052, 95 053, 95 054, 95 058, 95 060, 28 381, 95 174, 95 181, 95 188, 95 214, 95 218, 95 220, 95 348, 95 349, 95 354, 95 503, 28 502, 95 578, 95 612, 95 613, 95 632, 95 634, 95 752, 95 758, 28 518, 28 962, 29 001, 29 014, 29 101, 27 452, 73 474, 22 579, 77 517, 74 442, 58 669, 93 673, 93 270, 93 180, 93 050, 56 455, 55 530, 53 680, 53 559, 53 521, 52 298, 51 794, 48 039, 43 444, 41 189, 40 896, 40 210, 39 324, 38 641, 92 007, 37 976, 37 929, 37 912, 36 027, 34 288, 33 002, 32 746, 30 051, 30 050, 30 043, 30 014, 29 831, 27 678, 27 370, 27 198, 27 096, 26 920, 26 868, 26 717, 26 635, 25 160, 23 496, 22 331, 20 209, 19 753, 19 751, 19 350, 19 349, 19 207, 18 787, 90 010, 89 655, 89 262, 88 719, 16 722, 16 638, 15 971, 15 966, 15 965, 15 748, 15 034, 14 924, 14 655, 7 324, 4 965, 4 822, 3 141, 2 248, 87 707, 85 544, 85 498, 85 440, 85 196, 85 165, 85 129, 85 142, 85 136, 84 955, 84 723, 83 800, 83 132, 79 657, 79 658, 78 758, 78 739, 26 926, 32 769, 34 295, 37 914, 37 977, 52 330, 85 130, 26 924, 5 225, 27 201, 28 097, 26 565, 85 435, 64 157, 48 292, 18 134, 63 921, 51 730, 72 474
- Última actualización: 2026-12-05
- Estado: validado
