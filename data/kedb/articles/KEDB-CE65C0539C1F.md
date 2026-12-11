---
articulo_id: KEDB-CE65C0539C1F
titulo: STD - Incapacidad para abrir/visualizar archivos adjuntos (Word) y fallas en la aplicación
estado: validado
categoria: Aplicaciones MTC > STD
version: 1
fecha_generacion: 2026-12-05T03:59:15.393093+00:00
---

# STD - Incapacidad para abrir/visualizar archivos adjuntos (Word) y fallas en la aplicación

## Síntoma
Al intentar abrir archivos adjuntos (Word) en el STD aparece solicitud de credenciales o el documento no se abre; usuario no puede generar/adjuntar documentos en STD; acceso al STD desde fuera de la red falla; mensajes de certificado ausente; usuario recibe error por cuenta expirada.

## Categoría
Aplicaciones MTC > STD

## Causa probable
Problemas en el cliente/usuario: credenciales genéricas almacenadas en Windows que interfieren con la autenticación; usuario no inició sesión con su cuenta corporativa o usa credenciales incorrectas al abrir el documento; certificado digital del token no importado/ausente en el almacén de certificados; cuenta de usuario expirada; acceso externo no habilitado; falta del aplicativo SIGNNET para firma digital.

## Solución
Pasos recomendados:
1) Eliminar credenciales genéricas guardadas en el Administrador de credenciales de Windows. Cerrar sesión y volver a iniciar sesión con la cuenta corporativa del MTC.
2) Indicar al usuario que, cuando el documento solicite usuario y contraseña, ingrese las mismas credenciales con las que inició sesión en Windows (usuario de dominio).
3) Si el token/certificado no aparece en el administrador de certificados, exportar/importar o reinstalar los certificados del token y/o los drivers necesarios. Verificar en "certmgr.msc".
4) Instalar y configurar SIGNNET si la operación requiere firma digital (según proceda).
5) Si la cuenta está expirada, solicitar la reactivación enviando correo al área responsable de gestión de cuentas.
6) Para acceso desde fuera de la red corporativa, solicitar a su dirección la habilitación del acceso externo al STD.
7) Tras aplicar cambios, pedir al usuario que valide generando/abriendo un documento en el STD. Si persiste el fallo, recolectar logs y escalar al equipo de aplicaciones.

## Aplicable a
Usuarios del STD (aplicación interna), estaciones de trabajo Windows (dominio MTC), usuarios que usan token/certificado digital, personas que requieren acceso externo al STD o firma digital (SIGNNET).

## Trazabilidad
- Tickets fuente: 94 428, 70 242, 65 133, 65 120, 62 828, 62 827, 62 289, 62 288, 62 223, 62 224, 62 222, 61 975, 60 685, 60 684, 59 922, 59 921, 59 894, 59 294, 93 932, 93 703, 57 919, 56 621, 56 566, 95 886, 77 809, 78 008, 76 764, 76 249, 76 037, 75 936, 75 675, 75 616, 75 595, 75 475, 75 293, 74 882, 74 782, 74 599, 74 329, 74 159, 73 815, 73 244, 73 092, 72 844, 72 706, 72 497, 72 321, 70 948, 71 147, 70 964, 70 878, 70 554, 70 521, 70 338, 70 281, 70 305, 70 124, 70 040, 69 821, 69 725, 69 690, 69 677, 69 629, 69 596, 69 254, 68 389, 68 491, 68 501, 68 283, 68 172, 68 023, 68 020, 68 027, 67 768, 67 582, 67 585, 67 565, 67 480, 67 380, 67 211, 67 123, 67 048, 66 979, 66 934, 66 935, 66 936, 66 937, 66 938, 66 939, 66 940, 66 941, 66 942, 66 943, 66 944, 66 945, 66 946, 66 947, 66 948, 66 949, 66 950, 66 951, 66 952, 66 838, 66 767, 66 761, 66 598, 66 580, 66 276, 66 186, 65 814, 65 749, 65 750, 65 751, 65 752, 65 753, 65 754, 65 755, 65 756, 65 757, 65 758, 65 759, 65 684, 65 687, 65 688, 65 689, 65 691, 65 695, 65 699, 65 702, 65 705, 65 708, 65 712, 65 718, 65 721, 65 724, 65 728, 65 729, 65 730, 65 731, 65 732, 65 733, 65 734, 64 898, 64 834, 64 219, 63 981, 63 917, 63 824, 62 013, 62 001, 61 924, 61 910, 61 719, 61 691, 61 713, 61 642, 61 659, 61 639, 61 604, 61 608, 61 595, 61 538, 61 571, 61 574, 61 594, 61 567, 61 580, 61 553, 61 560, 61 551, 61 488, 61 496, 61 439, 60 796, 60 749, 60 697, 60 174, 60 106, 59 812, 58 954, 58 737, 58 689, 58 106, 93 824, 93 947, 93 943, 93 724, 93 726, 93 729, 93 723, 93 725, 93 554, 57 883, 57 747, 57 644, 57 629, 57 025, 56 848, 56 823, 56 563, 56 538, 56 377, 56 380, 56 346, 56 307, 56 305, 56 281, 56 244, 56 070, 56 034, 55 963, 55 929, 55 763, 55 646, 55 636, 55 277, 53 692, 49 833, 49 017, 48 787, 46 578, 48 177, 48 157, 47 922, 47 901, 47 875, 47 534, 47 272, 47 270, 47 050, 46 850, 46 598, 46 272, 46 121, 45 308, 45 270, 45 112, 45 082, 45 064, 44 909, 44 885, 44 362, 42 923, 42 945, 42 918, 42 884, 42 795, 42 491, 42 102, 41 250, 41 210, 40 680, 40 600, 37 708, 37 754, 37 688, 32 686, 32 502, 31 318, 31 180, 30 978, 30 226, 30 209, 29 570, 28 503, 26 172, 22 568, 22 543, 20 170, 18 647, 89 568, 89 558, 89 512, 89 614, 89 408, 89 401, 89 442, 89 095, 89 243, 89 091, 89 061, 89 062, 88 966, 88 798, 88 615, 88 382, 16 247, 16 231, 15 181, 14 797, 14 657, 10 413, 9 454, 9 202, 9 147, 8 990, 8 595, 8 886, 8 505, 5 086, 5 092, 5 095, 5 098, 5 100, 5 143, 5 144, 5 145, 85 331, 85 329, 84 894, 84 879, 84 827, 84 824, 84 259, 84 262, 84 106, 81 099, 81 103, 81 105, 81 121, 81 010, 80 958, 81 001, 80 883, 80 885, 80 774, 80 808, 80 621, 80 648, 80 437, 80 110, 80 099, 80 097, 80 092, 79 824, 79 792, 79 694, 79 692, 79 510, 79 365, 79 223, 79 204, 79 183, 79 186, 79 274, 79 225, 79 090, 78 904, 78 689, 78 747, 78 621, 65 715
- Última actualización: 2026-12-05
- Estado: validado
