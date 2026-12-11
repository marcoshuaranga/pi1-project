---
articulo_id: KEDB-4D8BE25BB22F
titulo: No se puede firmar en el STD (fallas Signnet / DNIe / certificado / documento)
estado: validado
categoria: Aplicaciones MTC > STD
version: 1
fecha_generacion: 2026-12-05T04:00:39.840548+00:00
---

# No se puede firmar en el STD (fallas Signnet / DNIe / certificado / documento)

## Síntoma
El usuario no puede firmar documentos desde el STD; Signnet queda ‘pensando’ o no responde; el certificado digital no aparece en la administración de certificados; la lectora DNIe no reconoce el DNIe; aparece solicitud de credenciales al abrir el archivo; documentos PDF anexados pierden formato o la firma falla en documentos adjuntos en HR.

## Categoría
Aplicaciones MTC > STD

## Causa probable
- Componente Signnet desconfigurado, corrupto o no instalado
- Drivers o componentes de la lectora DNIe (DNIe) faltantes o no instalados
- Certificado digital no instalado en el equipo MTC, o instalado solo en equipo personal
- Sesión de dominio/credenciales no ingresadas correctamente para abrir el archivo
- Interrupción durante el proceso de firma (archivo quedó en estado inconsistente)
- Equipo personal que no cumple requisitos mínimos (ej. Office o antivirus no licenciado) al usar GlobalProtect
- Documento (PDF) pierde formato al ser anexado en HR o el documento está desajustado; HR sin numeración

## Solución
- Verificar síntoma y reproduccir el error junto al usuario para identificar la causa.
- Reinstalar o reparar el aplicativo Signnet en el equipo afectado y reiniciar el equipo. Validar que el usuario pueda firmar.
- Reinstalar los drivers y componentes de la lectora DNIe; reiniciar el equipo y validar el reconocimiento del DNIe y la lectora.
- Comprobar en 'Administración de certificados de usuario' que el certificado digital aparezca. Si falta, solicitar al usuario instalar el certificado en el equipo MTC o gestionar la emisión/reenvío del certificado por Identidad Digital/RENIEC.
- Si el certificado está instalado solo en un equipo personal y el equipo MTC muestra problemas, recomendar solicitar un nuevo certificado para instalar en el equipo MTC o subsanar requisitos del equipo personal.
- Indicar al usuario que cierre sesión y vuelva a iniciar sesión en el dominio tras instalaciones; en algunos casos es necesario cerrar sesión para que el certificado sea reconocido.
- Si al abrir el archivo pide credenciales, explicar al usuario que use las mismas credenciales con las que ingresa a su PC del MTC para abrir el documento protegido.
- Si el proceso de firma se interrumpió y Signnet queda colgado: descargar el documento, editar si es necesario para corregir el estado, volver a subir y firmar. Reinstalar Signnet si persiste el bloqueo.
- Si el documento PDF pierde formato al ser anexado en HR o está desajustado, escalar a Asistencia STD u OAC para revisión de formato y guía sobre cómo subir correctamente el documento.
- Si el inconveniente se debe a falta de numeración o proceso de HR, indicar al usuario comunicarse con la oficina responsable (según flujo interno) para corregir la HR o escalar a Operaciones cuando corresponda.
- Confirmar con el usuario la funcionalidad de firma y dejar registro de conformidad antes de cerrar el ticket.

## Aplicable a
- Usuarios que usan el STD (Sistema de Trámite Documentario) para firmar documentos
- Equipos de escritorio y portátiles del MTC y equipos personales que acceden vía GlobalProtect
- Lectoras DNIe y drivers asociados
- Certificados digitales emitidos por RENIEC/Identidad Digital
- Documentos en formato Word y PDF anexados a HR y flujo de Asistencia STD/OAC

## Trazabilidad
- Tickets fuente: 50 533, 50 538, 45 117, 45 118, 45 119, 45 120, 45 121, 42 485, 35 644, 35 645, 20 578, 20 520, 20 182, 19 459, 19 460, 18 721, 15 484, 17 135, 15 662, 15 097, 14 527, 14 362, 14 204, 14 205, 13 913, 29 938, 21 165, 73 899, 73 898, 88 140, 95 854, 95 851, 95 850, 95 848, 95 847, 95 763, 95 683, 95 682, 95 681, 95 680, 95 679, 95 678, 95 677, 95 676, 95 675, 95 674, 95 673, 95 672, 95 528, 95 527, 95 526, 95 525, 94 977, 23 958, 40 964, 28 450, 71 219, 69 870, 67 294, 67 217, 67 044, 66 428, 66 118, 66 022, 66 021, 66 019, 65 983, 65 979, 65 978, 65 977, 65 976, 65 904, 65 910, 65 805, 65 804, 60 993, 60 851, 60 139, 58 708, 58 404, 58 390, 57 283, 57 271, 56 395, 56 015, 54 238, 53 429, 51 571, 50 294, 50 227, 50 220, 49 005, 47 785, 47 268, 46 785, 46 243, 43 706, 43 419, 43 426, 43 386, 41 567, 41 267, 40 056, 39 482, 35 988, 34 756, 33 782, 31 853, 31 497, 30 257, 30 096, 29 911, 29 822, 29 685, 29 408, 29 311, 29 293, 29 178, 29 025, 28 800, 28 707, 28 674, 28 648, 28 587, 28 498, 28 500, 28 374, 27 829, 24 163, 23 988, 20 317, 19 375, 19 203, 13 324, 9 280, 6 802, 6 270, 4 160, 3 561, 82 996, 94 970, 28 590, 20 312, 30 132, 73 079, 10 545, 10 546, 10 547, 10 549, 5 944, 5 948, 5 951, 5 953, 5 954, 77 321, 76 455, 67 246, 67 254, 67 255, 78 006, 78 000, 77 994, 77 971, 77 309, 76 973, 76 084, 76 080, 76 088, 90 092, 90 128, 90 129, 90 130, 90 131, 90 132, 90 133, 90 134, 90 135, 90 136, 90 137, 89 627, 89 184, 87 229, 86 761, 86 797, 86 506, 86 360, 86 333, 84 795, 84 771, 84 207, 84 247, 82 571, 81 849, 81 853, 81 766, 81 746, 81 682, 81 730, 76 751, 80 789, 80 820, 79 889, 79 897, 79 881, 78 773, 78 780, 92 826, 60 071, 55 642, 54 930, 52 158, 51 879, 51 870, 51 744, 50 795, 50 569, 47 849, 46 859, 33 348, 30 214, 30 190, 30 125, 30 131, 29 594, 29 483, 29 460, 29 349, 29 297, 29 258, 29 223, 29 227, 29 106, 29 015, 28 967, 29 002, 28 887, 28 829, 28 804, 28 794, 28 781, 28 717, 28 712, 28 698, 28 680, 28 616, 28 554, 88 036, 88 038, 82 977, 81 143, 44 587, 73 084, 66 240, 65 820, 63 459, 63 348, 63 354, 60 950, 60 949, 60 948, 93 805, 92 755, 91 872, 82 001, 81 893, 81 899, 76 457, 35 831, 25 257, 30 845, 20 716, 48 631, 47 092, 33 552, 28 751, 28 661, 28 643, 28 633, 26 008, 25 723, 22 052, 21 687, 21 387, 29 477, 32 729, 29 677, 29 480, 28 734, 28 530, 28 548, 28 541, 28 531, 28 537, 28 532, 28 533, 28 542, 28 534, 28 536, 28 543, 28 544, 28 545, 28 547, 28 549, 28 540, 28 527, 28 482, 28 432, 28 431, 28 430, 29 018, 28 535, 28 538, 28 546, 20 720, 29 312, 28 407, 30 677, 7 076, 94 798, 94 658, 77 702, 76 451, 94 867, 95 836, 95 387, 95 389, 95 390, 95 386, 95 323, 95 321, 95 320, 95 319, 77 464, 77 466, 77 468, 76 372, 75 733, 75 748, 75 362, 73 146, 69 354, 69 357, 66 256, 64 241, 63 294, 50 690, 50 696, 41 007, 40 605, 34 327, 32 007, 28 631, 28 650, 23 819, 23 755, 23 648, 12 335, 79 489, 79 490, 78 863, 78 127, 86 491, 70 555, 65 201, 59 320, 57 443, 40 289, 41 601, 27 995, 85 144, 74 361, 34 567, 51 521, 43 016
- Última actualización: 2026-12-05
- Estado: validado
