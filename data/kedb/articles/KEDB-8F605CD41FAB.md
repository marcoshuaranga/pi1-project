---
articulo_id: KEDB-8F605CD41FAB
titulo: Restablecimiento de contraseña en Active Directory
estado: validado
categoria: Cuenta de usuario > Bloqueo
version: 1
fecha_generacion: 2026-12-05T04:07:18.550653+00:00
---

# Restablecimiento de contraseña en Active Directory

## Síntoma
Usuario no puede iniciar sesión o solicita restablecimiento de contraseña; acceso denegado en aplicaciones que usan autenticación AD (p. ej. Sistema Nómina de conductores); cuenta bloqueada o contraseña expirada.

## Categoría
Cuenta de usuario > Bloqueo

## Causa probable
Contraseña olvidada, expirada o bloqueada; solicitud de restablecimiento de credenciales administradas en Active Directory; sincronización de contraseñas entre servicios dependientes de AD.

## Solución
1) Verificar identidad del solicitante según política interna. 2) Abrir Active Directory Users and Computers (ADUC). 3) Buscar la cuenta de usuario (nombre o sAMAccountName). 4) Si la cuenta está bloqueada, desbloquearla. 5) Seleccionar 'Reset Password' y establecer nueva contraseña temporal conforme a la política de contraseñas; opcionalmente activar 'User must change password at next logon'. 6) Confirmar que el atributo 'Account is disabled' no esté marcado y revisar pertenencia a grupos si aplica. 7) Informar al usuario del nuevo acceso y pasos para cambiar la contraseña en su primer inicio. 8) Si el servicio depende de sincronización (AD FS, Azure AD Connect u otros), verificar replicación/sincronización y probar acceso. 9) Registrar la acción en el ticket con evidencias mínimas (usuario, hora y cambio realizado).

## Aplicable a
Cuentas de usuario del dominio gestionadas por Active Directory; accesos a aplicaciones corporativas que usan autenticación AD, incluyendo Sistema Nómina de conductores y otros servicios internos.

## Trazabilidad
- Tickets fuente: 95 372, 95 225, 95 071, 71 659, 69 678, 64 788, 93 814, 93 175, 92 255, 46 347, 43 432, 43 433, 43 434, 43 435, 43 436, 43 442, 43 443, 42 458, 42 459, 42 460, 42 461, 42 462, 42 463, 42 464, 42 466, 42 469, 42 470, 42 471, 42 473, 42 474, 42 475, 42 477, 42 476, 42 478, 42 479, 42 480, 42 481, 42 008, 42 009, 42 010, 42 015, 42 020, 42 022, 91 636, 91 637, 91 645, 91 647, 91 646, 91 649, 91 651, 91 652, 91 653, 91 616, 91 618, 19 906, 15 111, 13 321, 12 852, 12 853, 12 829, 12 188, 10 926, 10 927, 10 932, 10 934, 10 935, 10 936, 10 938, 10 937, 10 939, 10 940, 10 941, 10 944, 10 942, 10 945, 10 946, 10 947, 10 950, 10 948, 10 951, 10 953, 10 955, 10 957, 10 958, 10 960, 10 962, 10 965, 10 966, 10 967, 10 969, 10 970, 10 973, 10 974, 10 975, 10 977, 10 979, 10 980, 10 858, 9 966, 8 207, 8 208, 8 209, 8 210, 8 211, 8 212, 8 213, 8 214, 8 215, 8 216, 8 217, 8 201, 8 203, 8 204, 8 205, 5 523, 5 313, 5 299, 5 228, 769, 770, 771, 773, 775, 4 487, 42 456
- Última actualización: 2026-12-05
- Estado: validado
