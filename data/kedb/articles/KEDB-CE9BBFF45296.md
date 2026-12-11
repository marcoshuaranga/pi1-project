---
articulo_id: KEDB-CE9BBFF45296
titulo: STD - Error al firmar en 'Cero Papel' (mensaje de error / no reconoce dispositivo)
estado: validado
categoria: Aplicaciones MTC > STD
version: 1
fecha_generacion: 2026-12-05T04:05:41.695592+00:00
---

# STD - Error al firmar en 'Cero Papel' (mensaje de error / no reconoce dispositivo)

## Síntoma
Usuarios no pueden firmar en el STD; al intentar firmar aparece mensaje de error o no sucede nada. En varios casos el archivo Word no se visualiza por pedir credenciales; otros casos el SIGNET/SAINET no es reconocido o la firma con DNI-e requiere múltiples intentos.

## Categoría
Aplicaciones MTC > STD

## Causa probable
1) Documento almacenado en unidad de red o recurso que solicita credenciales del dominio; sin autenticación no se puede acceder al archivo para firmar. 2) El middleware del certificado (SIGNET/SAINET) no está instalado, está corrupto o no es reconocido por el equipo. 3) Conflicto con antivirus (ej. Kaspersky) que impide la instalación/operación del SIGNET. 4) Problemas temporales o fallas en la aplicación STD (servicio/actualización). 5) Uso de DNI-e con comportamiento distinto: algunos procesos no pasan por SIGNET y requieren comprobaciones adicionales de drivers/middleware.

## Solución
Procedimiento recomendado (ordenado):
1) Verificar que el usuario tenga expedientes/documents disponibles para firmar; si no los tiene, realizar una prueba de firma (ej. ReFirma) para aislar el problema.  
2) Si al abrir el documento Word aparece solicitud de credenciales: indicar al usuario que ingrese su usuario y contraseña del equipo/dominio (las que usa para iniciar sesión en su PC MTC) para permitir acceso al archivo; volver a intentar la firma.  
3) Verificar reconocimiento del SIGNET/SAINET: en caso de no reconocido, desinstalar y reinstalar el SIGNET/SAINET. Tras la reinstalación cerrar sesión o reiniciar el equipo para aplicar cambios y volver a probar.  
4) Si el equipo tiene Kaspersky u otro antivirus que interfiera, desinstalar o deshabilitar temporalmente según política antes de reinstalar el SIGNET; luego reinstalar antivirus si procede.  
5) Confirmar que los controladores del lector de tarjetas y el middleware del DNI-e estén instalados y actualizados.  
6) Si la aplicación STD presenta fallas persistentes, reportar y escalar al encargado del sistema para reparación/actualización; una vez solucionado, validar operación con pruebas de firma.  
7) Si el problema persiste, recolectar evidencias (capturas del error, logs del SIGNET/STD, versión de antivirus, modelo de lector y tipo de certificado) y generar ticket escalado con la información recopilada.

## Aplicable a
- Usuarios del STD (Cero Papel) con imposibilidad de firmar
- Firmantes que usan DNI-e o tokens/lectores de tarjeta
- Equipos con SIGNET/SAINET no reconocido
- Equipos con Kaspersky/antivirus que interfieren
- Documentos almacenados en unidades de red que solicitan credenciales

## Trazabilidad
- Tickets fuente: 89 688, 93 522, 92 513, 92 515, 89 219, 15 603, 14 487, 86 026, 80 860, 55 079, 82 820, 82 758, 82 008, 55 968, 86 371, 86 072, 85 801, 85 811, 84 433, 84 416, 84 072, 84 071, 83 930, 83 935, 83 934, 83 932, 83 803, 83 804, 83 700, 83 571, 83 566, 58 526, 83 443, 83 450, 83 455, 17 093, 30 817, 30 273, 30 193, 28 393, 27 286, 24 891, 24 892, 24 889, 24 888, 28 358, 2 049, 58 628, 27 552, 1 142, 2 990, 555, 28 206, 28 209, 16 725, 11 322, 58 569, 44 911, 44 359, 61 366, 59 754, 51 723, 35 878, 35 170, 76 760, 76 767, 76 805, 76 766, 95 919, 93 925, 51 109, 2 530, 26 290, 95 737, 95 736, 95 631, 95 623, 95 571, 95 511, 95 498, 34 835, 95 956, 95 878, 95 844, 95 735, 95 686, 95 481, 95 482, 95 396, 95 392, 95 391, 95 353, 95 378, 95 377, 95 357, 95 338, 95 346, 95 350, 95 143, 95 259, 95 262, 95 247, 95 246, 95 240, 95 239, 95 238, 95 186, 95 167, 95 164, 95 157, 95 049, 95 072, 95 112, 95 113, 95 034, 95 046, 94 530, 77 307, 63 849, 61 393, 92 602, 92 233, 56 559, 49 962, 47 368, 46 328, 46 301, 45 509, 44 337, 38 559, 90 445, 34 388, 33 716, 33 715, 32 598, 31 555, 31 554, 30 725, 30 583, 30 274, 29 230, 29 189, 29 196, 29 019, 28 954, 28 557, 28 558, 28 553, 28 552, 28 525, 28 551, 28 523, 28 524, 28 496, 28 490, 28 486, 28 483, 28 469, 28 468, 28 433, 28 423, 28 408, 28 406, 28 392, 28 378, 28 385, 28 377, 28 279, 28 278, 24 796, 22 677, 22 246, 21 158, 20 704, 20 536, 20 535, 20 302, 19 824, 19 762, 19 312, 18 906, 18 797, 89 338, 88 430, 17 827, 17 104, 17 074, 13 416, 13 396, 12 307, 5 040, 5 051, 3 550, 3 522, 2 556, 2 297, 87 808, 83 926, 82 473, 61 328, 61 333, 69 360, 69 361, 69 362, 64 436, 28 713
- Última actualización: 2026-12-05
- Estado: validado
