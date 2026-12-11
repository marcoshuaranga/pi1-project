---
articulo_id: KEDB-F502629AB1FD
titulo: Problemas de acceso, apertura de documentos y performance en STD por credenciales y proxy
estado: validado
categoria: Aplicaciones MTC > STD
version: 1
fecha_generacion: 2026-12-05T04:03:46.177685+00:00
---

# Problemas de acceso, apertura de documentos y performance en STD por credenciales y proxy

## Síntoma
No se puede ingresar al STD / No carga el aplicativo; no abre archivos adjuntos (Word) en STD; error de usuario y contraseña; uso de clave antigua; cuenta bloqueada o expirada; lentitud en el STD; imposibilidad de firmar con DNI electrónico; mensajes relacionados con proxy o certificado.

## Categoría
Aplicaciones MTC > STD

## Causa probable
Credenciales guardadas (credenciales genéricas/administrador) en el Administrador de Credenciales de Windows que entran en conflicto con las credenciales actuales; contraseña local desincronizada con la contraseña del Directorio Activo o usuario con clave antigua; cuenta de usuario bloqueada o expirada; proxy desactualizado o falta de certificado de seguridad del proxy; certificado DNI electrónico no importado en la máquina; opción de inicio de sesión con contraseña del Directorio Activo deshabilitada.

## Solución
1) Verificar estado de la cuenta del usuario en AD: desbloquear o gestionar reactivación si está expirada (coordinar autorización administrativa si requiere habilitación excepcional). 2) Si el usuario no abre archivos en STD o recibe errores de autenticación: abrir Panel de control > Cuentas de usuario > Administrador de credenciales y eliminar credenciales genéricas/antiguas relacionadas con el STD o administrador. 3) Cerrar sesión de Windows y volver a iniciar sesión con la contraseña actual del Directorio Activo; si corresponde, actualizar las credenciales de Windows con la nueva contraseña. 4) Reiniciar el equipo después de eliminar credenciales o actualizar contraseña y validar abriendo un archivo Word en STD. 5) Si el problema se debe a clave antigua o contraseña cambiada: restablecer/actualizar la contraseña y solicitar al usuario iniciar sesión con la nueva clave. 6) Si hay problemas de comunicación por proxy: actualizar la configuración del proxy y/o instalar el certificado de seguridad del proxy en la máquina cliente; luego validar acceso al STD. 7) Para firma con DNI electrónico: importar correctamente el certificado digital del DNI en la CPU y verificar funcionalidad de firma. 8) Si la opción de inicio de sesión con contraseña del Directorio Activo está deshabilitada, coordinar con la oficina correspondiente (OACGD) para habilitarla. 9) Tras aplicar la solución, realizar pruebas con el usuario (abrir archivo en STD, adjuntar/descargar, firmar) y documentar conformidad.

## Aplicable a
Usuarios del sistema STD en equipos Windows (problemas de inicio de sesión, apertura de archivos Word adjuntos, firma con DNI electrónico y errores relacionados con proxy/certificados).

## Trazabilidad
- Tickets fuente: 45 988, 72 362, 47 473, 69 879, 88 025, 77 998, 70 049, 70 050, 70 045, 69 137, 46 227, 13 113, 13 114, 13 115, 33 084, 26 540, 27 282, 75 568, 70 276, 65 642, 65 090, 63 296, 62 918, 61 714, 61 649, 61 597, 61 435, 61 178, 49 175, 91 594, 36 709, 34 243, 32 360, 28 215, 25 090, 16 331, 15 375, 12 422, 11 921, 7 613, 87 077, 86 944, 79 492, 79 493, 79 501, 79 502, 79 503, 68 823, 68 525, 65 571, 63 326, 62 597, 61 106, 61 107, 59 319, 59 317, 58 571, 54 532, 54 456, 53 378, 49 736, 47 679, 47 676, 37 457, 36 922, 34 208, 34 087, 26 963, 26 344, 25 243, 24 570, 24 003, 78 024, 77 619, 77 623, 77 622, 77 621, 77 620, 77 221, 77 222, 77 223, 77 224, 77 225, 77 226, 77 227, 77 228, 77 229, 76 237, 76 239, 76 240, 76 242, 76 243, 76 244, 76 227, 76 241, 73 909, 73 911, 73 912, 73 913, 73 914, 73 915, 73 910, 73 709, 73 715, 73 714, 73 712, 73 711, 73 713, 73 710, 73 000, 72 998, 72 547, 72 192, 71 875, 71 877, 71 904, 71 225, 71 226, 71 227, 71 228, 71 229, 71 230, 71 231, 71 232, 71 233, 71 224, 70 916, 69 925, 69 927, 69 928, 69 931, 69 932, 69 933, 69 934, 69 092, 69 058, 66 862, 66 863, 66 864, 66 861, 66 472, 65 017, 63 299, 63 308, 63 292, 62 704, 62 063, 61 737, 61 744, 61 759, 61 760, 61 761, 61 762, 61 764, 61 159, 60 502, 49 681, 49 398, 48 361, 48 360, 47 385, 47 273, 45 430, 43 078, 43 195, 41 232, 36 310, 35 661, 35 529, 35 526, 35 270, 34 575, 32 758, 31 327, 31 190, 29 671, 29 580, 26 532, 21 059, 17 319, 9 177, 9 174, 9 134, 8 944, 8 950, 8 850, 8 851, 8 852, 8 854, 8 855, 8 856, 8 857, 8 858, 8 859, 8 860, 8 861, 8 757, 8 755, 8 756, 635, 85 261, 85 300, 84 918, 84 922, 80 641, 80 411, 80 412, 80 413, 80 414, 80 415, 80 416, 80 417, 80 418, 80 419, 80 420, 70 788, 48 139, 47 370, 47 371, 47 372, 47 373, 40 633, 84 204, 73 226
- Última actualización: 2026-12-05
- Estado: validado
