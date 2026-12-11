---
articulo_id: KEDB-D2D0BAF1805B
titulo: Configuración y sincronización de correo institucional (Gmail/Google Workspace) con Outlook y dispositivos móviles
estado: validado
categoria: Correo > Buzón lleno
version: 1
fecha_generacion: 2026-12-05T04:02:43.445832+00:00
---

# Configuración y sincronización de correo institucional (Gmail/Google Workspace) con Outlook y dispositivos móviles

## Síntoma
- Usuario no puede enviar o recibir correos desde Outlook
- Cuenta de correo no está configurada en Outlook o en el móvil
- Sincronización de correo muestra 'terminado' pero faltan mensajes
- Buzón lleno; necesita archivar o mover correos antiguos
- Solicitud de respaldo/exportación de correos a PST
- Mensaje de caducidad o imposibilidad de inicio de sesión por contraseña

## Categoría
Correo > Buzón lleno

## Causa probable
- Cuenta de Google Workspace/Gmail no configurada o no autenticada en el equipo
- Credenciales incorrectas o contraseña caducada/expirada
- Sincronización incompleta por perfil mal configurado o problemas de conectividad
- Google Workspace no habilitado para el usuario o falta de IMAP/GWSMO según el método de conexión
- Buzón con exceso de datos y sin archivo PST/archivado
- Necesidad de app password o autorización OAuth (2FA) para sincronizar con Outlook

## Solución
- Verificar identidad del usuario y confirmar el correo institucional. Si la contraseña está caducada, proceder a restablecerla y comunicarla al usuario.
- Comprobar que la cuenta exista y esté activa en Google Workspace; habilitar IMAP o instalar Google Workspace Sync for Microsoft Outlook (GWSMO) según la política.
- Configurar la cuenta en Outlook: Archivo > Agregar cuenta. Autenticar con OAuth (recomendado) o usar app password si el usuario tiene 2FA. Alternativa: configurar vía IMAP/SMTP si aplica.
- Si la sincronización aparece 'terminada' pero faltan elementos: eliminar y volver a añadir la cuenta en Outlook, reiniciar la aplicación y validar la conexión de red. Esperar a que complete la sincronización inicial para buzones grandes.
- Realizar exportación/backup a PST para liberar espacio: Archivo > Abrir y exportar > Importar/Exportar > Exportar a un archivo > Archivo de datos de Outlook (.pst). Mover correos antiguos al PST y comprobar espacio liberado.
- Para móviles, configurar la cuenta en la app Gmail o en el cliente de correo usando IMAP/Exchange según instructivo; se puede configurar de forma remota si el usuario lo autoriza.
- Confirmar envío y recepción de correos realizando prueba de envío, y solicitar conformidad del usuario. Brindar instrucción básica sobre uso de Gmail/Outlook y, si corresponde, capacitación breve en Google Meet/Calendar.
- Registrar acciones realizadas y dejar indicaciones sobre la contraseña (ej.: la contraseña del correo institucional puede coincidir con la de inicio de sesión Windows, según política local) y pasos a seguir si vuelve a ocurrir.

## Aplicable a
- configuracion de correo
- configuracion de correo electronico
- configuracion de buzon
- ms outlook - configuracion de buzon de correo
- configuracion del outlook
- configurar correo
- configuracion de buzón de correo
- configuración de correo electrónico

## Trazabilidad
- Tickets fuente: 96 049, 96 036, 95 971, 95 619, 95 444, 95 425, 94 903, 94 583, 94 555, 94 537, 77 969, 77 959, 77 794, 65 523, 65 551, 65 540, 65 519, 65 502, 43 891, 40 681, 91 802, 91 794, 91 789, 91 781, 91 774, 91 761, 91 767, 91 754, 90 365, 90 333, 90 226, 35 570, 90 201, 90 049, 89 906, 89 813, 89 806, 89 798, 89 560, 89 548, 89 541, 86 812, 86 865, 86 775, 86 766, 86 044, 84 958, 84 573, 82 173, 81 600, 81 356, 80 245, 80 051, 79 669, 32 998, 24 279, 38 065, 38 063, 68 449, 74 319, 76 073, 77 278, 77 252, 76 812, 75 126, 72 319, 71 241, 70 724, 69 566, 69 019, 68 944, 68 496, 67 401, 67 214, 67 072, 66 477, 65 087, 60 398, 58 053, 57 203, 57 219, 57 220, 57 179, 57 167, 54 236, 54 209, 50 475, 50 173, 49 645, 48 839, 48 831, 48 678, 45 061, 44 901, 43 277, 41 025, 92 004, 37 751, 35 488, 35 006, 34 712, 34 299, 34 271, 32 713, 32 700, 32 603, 32 604, 32 605, 32 606, 32 608, 32 607, 32 187, 32 188, 32 135, 31 207, 31 187, 26 784, 23 651, 23 142, 23 128, 23 137, 22 694, 22 381, 22 380, 22 373, 22 037, 22 048, 22 054, 21 907, 16 913, 15 640, 14 695, 11 338, 1 363, 1 032, 87 281, 85 623, 85 461, 85 195, 83 996, 83 813, 78 314, 77 737, 75 627, 76 413, 74 217, 71 539, 70 534, 69 387, 68 799, 67 821, 66 169, 66 173, 66 175, 66 213, 65 373, 63 631, 58 981, 58 994, 58 995, 53 419, 52 699, 51 387, 46 617, 46 612, 45 974, 44 219, 42 975, 42 889, 41 363, 41 217, 40 307, 39 251, 36 943, 36 944, 36 945, 36 946, 35 963, 35 964, 35 965, 35 128, 35 129, 35 130, 34 700, 34 701, 33 292, 31 108, 31 109, 31 110, 31 111, 31 112, 31 113, 31 105, 31 106, 31 107, 31 266, 28 139, 28 140, 28 142, 27 507, 22 212, 86 804, 18 941, 86 808, 73 690, 71 847, 71 848, 69 633, 69 381, 66 323, 65 110, 65 111, 49 343, 41 263, 40 623, 40 112, 37 842, 37 823, 32 348, 32 361, 32 362, 32 363, 32 364, 32 365, 31 470, 74 175, 32 367, 8 884, 59 397, 34 811, 81 572, 9 463, 9 813, 50 796, 24 614, 24 168, 20 808, 7 970, 3 949, 32 577, 23 215, 32 400, 6 083, 85 710, 85 697, 77 750, 77 101, 77 099, 76 807, 76 652, 74 290, 22 126
- Última actualización: 2026-12-05
- Estado: validado
