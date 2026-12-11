---
articulo_id: KEDB-EBD03BF0E283
titulo: Configuración de perfil de usuario
estado: validado
categoria: Cuenta de usuario > Alta
version: 1
fecha_generacion: 2026-12-05T04:01:42.739267+00:00
---

# Configuración de perfil de usuario

## Síntoma
Solicitud para crear o configurar el perfil de usuario en un equipo (nuevo, por renovación o cambio de equipo) o perfil local/del dominio; el usuario no tiene su entorno, configuraciones o acceso adecuados en el equipo nuevo o actualizado.

## Categoría
Cuenta de usuario > Alta

## Causa probable
El perfil de usuario no fue creado o migrado al equipo destino; falta la parametrización inicial (permisos, grupo, carpeta de usuario, aplicaciones y configuraciones); o no se aplicaron las especificaciones solicitadas por el usuario durante el cambio/renovación de equipo.

## Solución
1) Verificar y registrar datos del solicitante: nombre completo, usuario (DOM\usuario o local), equipo destino (hostname), motivo (equipo nuevo, renovación, reemplazo) y requisitos específicos (aplicaciones, impresoras, permisos). 
2) Comprobar conectividad al dominio y estados de servicios necesarios (DNS, controlador de dominio) si aplica. 
3) Crear o habilitar la cuenta en el equipo destino: 
   - Para perfil de dominio: asegurar que el usuario haya iniciado sesión en el dominio en el equipo destino para generar el perfil o forzar la creación mediante credenciales. 
   - Para perfil local: crear la cuenta local con nombre y permisos requeridos. 
4) Migrar configuraciones y datos del perfil anterior: copiar carpeta de usuario (Documentos, Escritorio, AppData) desde el equipo origen o restaurar desde backup; ajustar permisos NTFS del perfil copiado. 
5) Aplicar parametrizaciones solicitadas: configurar impresoras, accesos a recursos compartidos, perfiles de correo y aplicaciones, políticas locales o de grupo según corresponda. 
6) Verificar acceso y funcionamiento: el usuario inicia sesión, valida que sus datos, aplicaciones y permisos funcionan según lo solicitado. 
7) Registrar conformidad del usuario y cerrar la solicitud. 
Notas y acciones adicionales: si la migración falla, restaurar desde backup o recrear configuraciones manualmente; documentar cambios y tiempos; escalar a redes o AD si existen problemas de dominio.

## Aplicable a
Equipos de usuario final Windows (dominio o local); cambios por equipo nuevo, renovación o reemplazo; perfiles locales y de dominio; migración de perfiles y restauración desde copias de seguridad.

## Trazabilidad
- Tickets fuente: 24 430, 77 271, 77 279, 75 515, 75 512, 75 125, 71 234, 70 721, 69 557, 69 016, 68 941, 68 494, 67 398, 67 057, 66 475, 65 067, 60 396, 58 052, 92 794, 57 185, 57 177, 57 166, 54 234, 54 208, 50 477, 50 474, 50 171, 49 644, 45 060, 44 900, 43 257, 41 096, 39 400, 39 254, 38 803, 91 972, 91 853, 91 327, 91 082, 90 989, 90 838, 37 741, 35 487, 34 996, 34 272, 33 362, 32 712, 32 699, 32 186, 32 134, 31 199, 26 777, 23 653, 23 187, 23 140, 23 129, 22 708, 22 719, 22 692, 22 030, 22 036, 22 045, 22 053, 4 432, 1 468, 1 323, 1 035, 87 610, 87 282, 86 377, 85 622, 84 439, 84 400, 83 995, 82 816, 81 892, 81 831, 78 321, 94 679, 94 688, 94 363, 76 813, 76 017, 75 532, 72 100, 72 099, 72 097, 69 577, 69 443, 69 578, 68 416, 67 425, 67 106, 66 553, 66 546, 65 413, 65 260, 65 009, 64 832, 64 444, 64 167, 64 064, 60 982, 93 800, 93 765, 56 824, 56 831, 52 139, 52 138, 52 140, 52 137, 52 136, 52 135, 52 134, 52 133, 52 132, 52 131, 52 130, 52 141, 52 129, 52 128, 52 127, 52 126, 52 124, 52 142, 49 026, 48 341, 48 342, 48 343, 48 344, 45 100, 43 610, 40 736, 40 703, 92 050, 36 345, 31 406, 24 291, 24 238, 24 239, 24 240, 24 251, 24 178, 24 179, 24 180, 24 181, 24 182, 24 183, 22 383, 22 382, 22 374, 18 370, 89 532, 89 534, 89 537, 89 124, 89 175, 16 357, 16 358, 16 359, 16 360, 16 361, 16 362, 16 363, 16 364, 16 365, 16 366, 16 367, 16 368, 16 369, 16 370, 16 371, 16 372, 16 373, 16 374, 16 375, 16 376, 16 377, 16 378, 16 379, 16 380, 16 381, 16 382, 16 383, 16 384, 16 385, 16 386, 7 043, 87 521, 84 295, 83 824, 82 907, 79 717, 79 126, 78 617, 78 160, 24 854, 24 670, 45 230, 30 436, 30 437, 30 438, 30 439, 30 440, 32 919, 32 922, 32 926, 32 927, 60 389, 60 388, 58 740, 58 731, 58 732, 58 733, 58 734, 58 730, 58 417, 57 444, 54 738, 54 745, 50 376, 48 834, 44 247, 44 256, 44 260, 44 079, 43 727, 43 733, 43 743, 43 754, 43 626, 43 642, 41 075, 40 960, 40 793, 40 755, 40 775, 37 475, 37 486, 32 783, 32 794, 31 348, 8 256, 8 257, 8 258, 8 259, 8 260, 8 261, 8 262, 8 263, 8 264, 8 265, 8 266, 8 267, 8 268, 8 269, 8 270, 8 271, 8 272, 8 273, 8 274, 8 275, 8 276, 8 277, 8 278, 8 279, 8 280, 8 281, 8 282, 8 283, 8 284, 8 285, 4 278, 4 279, 4 280, 4 235, 4 236, 4 237, 4 238, 4 239, 4 240, 4 241, 4 242, 4 243, 4 244, 4 245, 4 246, 4 247, 4 248, 4 254, 4 255, 4 256, 4 257, 4 258, 4 259, 4 260, 4 261, 4 262, 4 234, 4 249, 4 250, 4 251, 4 252, 4 253, 84 108
- Última actualización: 2026-12-05
- Estado: validado
