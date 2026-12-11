---
articulo_id: KEDB-D50F96B91FFB
titulo: Problemas de sincronización de Gmail (Google Workspace) en Microsoft Outlook
estado: validado
categoria: Correo > Buzón lleno
version: 1
fecha_generacion: 2026-12-05T04:07:31.157829+00:00
---

# Problemas de sincronización de Gmail (Google Workspace) en Microsoft Outlook

## Síntoma
Outlook no sincroniza correos de la cuenta institucional Gmail; mensajes no llegan a Outlook; error o carga indefinida al actualizar la cuenta; sincronización incompleta o falla; espacio de buzón lleno que impide sincronizar.

## Categoría
Correo > Buzón lleno

## Causa probable
Falta o mala configuración de la herramienta Google Workspace Sync for Microsoft Outlook (GWSMO); autenticación de la cuenta no validada en Google Workspace; perfil de Outlook corrupto o mal configurado; credenciales/contraseñas guardadas en Windows que interfieren; proxy deshabilitado en el equipo; cuenta atascada en la configuración del Workspace (requiere re-vinculación); buzón con exceso de correos que necesita archivado en PST; necesidad de delegar permisos en Google Accounts para cuentas delegadas.

## Solución
1) Instalar Google Workspace Sync for Microsoft Outlook (GWSMO) en el equipo si no está presente. 
2) Configurar la cuenta institucional (Gmail/Google Workspace) mediante GWSMO en Microsoft Outlook y validar la autenticación en Google Accounts. 
3) Si Outlook queda cargando o muestra error al actualizar la cuenta: eliminar la cuenta del Workspace en el equipo y volver a vincularla (re-agregar la cuenta). 
4) Si persisten problemas, reconfigurar el perfil de correo de Outlook y, si aplica, importar archivos .pst previos. 
5) Eliminar credenciales y contraseñas autoguardadas relacionadas al correo desde el Administrador de credenciales de Windows. 
6) Verificar que el proxy esté habilitado en el equipo si la red lo requiere. 
7) Si el buzón está muy grande, crear archivos PST y archivar correos históricos para liberar espacio; no cerrar Outlook durante la primera sincronización masiva. 
8) En casos de uso de cuentas delegadas, enseñar al usuario a delegar la cuenta en Google Accounts antes de agregarla en Outlook. 
9) Verificar la correcta sincronización y solicitar conformidad del usuario al finalizar.

## Aplicable a
- Usuarios con correo institucional Gmail (Google Workspace) que usan Microsoft Outlook
- Equipos que requieren Google Workspace Sync for Microsoft Outlook (GWSMO)
- Entornos donde existe proxy de red o credenciales guardadas en Windows
- Personal del MTC que sincroniza/archiva correos en PST

## Trazabilidad
- Tickets fuente: 70 834, 62 880, 60 873, 60 830, 60 624, 55 765, 54 071, 52 600, 52 394, 52 086, 51 710, 51 546, 51 566, 51 531, 50 590, 50 559, 50 363, 50 189, 50 134, 49 548, 48 786, 46 530, 46 534, 46 575, 46 523, 46 266, 46 255, 46 186, 46 010, 46 005, 45 991, 45 168, 44 101, 40 918, 39 103, 39 097, 39 092, 38 862, 38 853, 38 846, 38 838, 38 831, 38 825, 38 818, 38 812, 38 752, 38 759, 37 356, 36 766, 36 662, 36 478, 36 232, 36 220, 36 213, 36 137, 35 437, 35 443, 35 025, 34 914, 34 915, 34 830, 34 428, 34 418, 30 867, 27 776, 27 517, 27 314, 27 079, 26 480, 26 400, 25 659, 25 340, 24 853, 24 668, 24 604, 24 431, 24 281, 24 288, 24 165, 24 156, 24 121, 21 598, 14 791, 93 769, 89 134, 89 192, 78 165, 56 832, 56 826, 52 163, 52 171, 52 172, 52 173, 52 174, 47 517, 84 303, 84 113, 83 826, 75 889, 75 541, 74 019, 73 760, 70 785, 70 158, 69 820, 69 264, 68 425, 67 952, 67 939, 67 936, 65 138, 56 240, 56 238, 55 301, 76 081, 69 389, 68 798, 68 644, 68 551, 68 541, 67 053, 33 197, 37 077, 74 321, 89 573, 89 574, 89 575, 78 625
- Última actualización: 2026-12-05
- Estado: validado
