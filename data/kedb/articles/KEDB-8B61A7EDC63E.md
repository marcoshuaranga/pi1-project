---
articulo_id: KEDB-8B61A7EDC63E
titulo: VPN GlobalProtect - No conecta / No puede acceder (Acceso STD Externo deshabilitado por seguridad)
estado: validado
categoria: VPN > No accede al servicio
version: 1
fecha_generacion: 2026-12-05T04:08:15.877897+00:00
---

# VPN GlobalProtect - No conecta / No puede acceder (Acceso STD Externo deshabilitado por seguridad)

## Síntoma
El usuario no puede establecer conexión VPN GlobalProtect (mensajes tipo 'no conecta', 'sin conexión' o 'no puede acceder'); la conexión falla en el intento de acceso remoto; algunos casos muestran falta total de red en el equipo cliente.

## Categoría
VPN > No accede al servicio

## Causa probable
1) Permisos para acceso STD Externo deshabilitados a nivel institucional como medida de seguridad tras detección de vulnerabilidades; 2) Problemas de red local o del ISP en la ubicación del usuario; 3) Cliente GlobalProtect mal configurado o perfiles corruptos en el equipo del usuario; 4) Credenciales no enviadas, caducadas o erróneas.

## Solución
Acciones según causa: 1) Permisos deshabilitados: informar al usuario que debe coordinar con su coordinador administrativo para solicitar, mediante memo, el restablecimiento del acceso STD Externo. Si es de suma urgencia, el director del área debe comunicarse con el director de [NOMBRE] para evaluación y posible restablecimiento; 2) Problemas de red local: verificar conectividad local (ping, acceso a internet), confirmar si el operador de línea tiene mantenimiento y coordinar con el ISP; 3) Cliente/configuración: reenviar o reinstalar GlobalProtect, eliminar perfiles antiguos, reconfigurar con el perfil institucional, reiniciar el equipo y comprobar que no haya bloqueos por firewall/antivirus; 4) Credenciales: verificar envío al correo institucional y reenviar credenciales si es necesario; 5) Si tras aplicar las acciones anteriores persiste el problema, escalar a Mesa de Ayuda/Soporte de Redes y Seguridad para revisión de logs, estado del servicio y autorización de acceso.

## Aplicable a
Usuarios remotos que usan VPN GlobalProtect; usuarios que requieren acceso STD Externo; coordinadores administrativos y directores que gestionan solicitudes de acceso; personal de Mesa de Ayuda y Soporte de Redes/Security.

## Trazabilidad
- Tickets fuente: 94 238, 94 206, 62 985, 62 983, 62 980, 62 976, 62 974, 62 973, 62 972, 62 971, 62 970, 62 956, 94 266, 94 198, 77 293, 77 294, 77 263, 77 261, 77 251, 77 230, 76 399, 76 383, 76 396, 76 392, 76 032, 76 030, 76 024, 75 828, 75 961, 75 946, 75 596, 75 830, 75 914, 75 817, 75 845, 75 820, 75 055, 75 057, 75 060, 75 061, 75 062, 75 064, 75 069, 75 073, 74 922, 74 923, 74 931, 74 967, 74 964, 74 950, 74 949, 74 948, 74 945, 74 941, 74 939, 74 932, 74 918, 74 914, 74 902, 74 899, 74 887, 74 874, 92 846, 92 667, 92 403, 91 408, 89 695, 89 056, 88 208, 86 057, 86 058, 86 061, 85 840, 85 000, 84 998, 84 667, 84 568, 84 628, 84 627, 84 626, 84 619, 84 595, 84 575, 84 533, 81 694, 81 696, 81 732, 81 733, 81 752, 81 421, 81 415, 81 380, 81 019, 80 833, 80 279, 79 927, 79 931, 79 479, 79 340, 79 111, 79 066, 78 480
- Última actualización: 2026-12-05
- Estado: validado
