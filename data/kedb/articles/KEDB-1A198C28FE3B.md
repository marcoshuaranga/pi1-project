---
articulo_id: KEDB-1A198C28FE3B
titulo: Error de Java en SNC/SNS — configurar navegador en modo compatibilidad Internet Explorer y ajustar Java
estado: validado
categoria: Aplicaciones MTC > STD
version: 1
fecha_generacion: 2026-12-05T04:09:36.808539+00:00
---

# Error de Java en SNC/SNS — configurar navegador en modo compatibilidad Internet Explorer y ajustar Java

## Síntoma
Aparecen mensajes de error de Java, la aplicación no carga applets o «no reconoce Java», o el sistema no inicia correctamente cuando se usa Chrome u otro navegador moderno.

## Categoría
Aplicaciones MTC > STD

## Causa probable
Navegador incompatible o sin modo de compatibilidad con Java (p. ej. Chrome o Edge sin IE mode), plugin/Java deshabilitado o mal configurado, o ausencia de Java Runtime/ajustes de seguridad que impiden la ejecución de applets legacy.

## Solución
1) Indicar al usuario que abra el sistema usando Internet Explorer o activando el modo de compatibilidad Internet Explorer (IE Mode) en el navegador (o establecer Internet Explorer como navegador predeterminado).
2) Si se usa Edge, habilitar IE Mode siguiendo la política de la organización o las opciones de configuración del navegador.
3) Verificar que Java Runtime (JRE) esté instalado y actualizado en el equipo; reinstalar/actualizar si es necesario.
4) Abrir el Panel de Control de Java → Seguridad → agregar la URL del sistema a la "Exception Site List" si aplica.
5) En el navegador/IE, permitir controles ActiveX y complementos para el sitio o activar la compatibilidad con applets Java.
6) Reiniciar el navegador y volver a iniciar sesión en el sistema para validar el correcto inicio de Java.
7) Si persiste el problema, revisar logs de Java y reinstalar el plugin/versión requerida por el sistema, o contactar mesa de ayuda con detalles del error.

## Aplicable a
- SNC
- SNS
- DCV

## Trazabilidad
- Tickets fuente: 92 899, 73 378, 71 711, 71 030, 71 028, 71 025, 67 536, 67 065, 65 787, 64 641, 64 636, 63 400, 63 154, 63 126, 60 607, 60 579, 56 867, 54 454, 52 734, 52 387, 49 365, 47 522, 46 883, 46 871, 46 691, 46 332, 40 121, 40 097, 40 084, 91 119, 91 106, 31 201, 31 081, 31 078, 30 785, 29 713, 26 050, 23 478, 23 093, 23 076, 19 849, 19 606, 17 052, 12 489, 11 887, 11 886, 10 795, 10 175, 4 646, 87 897, 87 886, 86 565, 86 554, 85 525, 85 520, 84 343, 84 340, 78 697, 78 404, 7 086, 71 705, 71 027, 68 772, 67 535, 67 408, 67 064, 64 635, 60 606, 60 577, 58 650, 56 870, 56 399, 49 367, 47 523, 39 938, 38 725, 91 120, 34 708, 31 082, 31 079, 30 786, 26 051, 19 848, 19 607, 13 356, 12 488, 86 552, 79 023, 78 695
- Última actualización: 2026-12-05
- Estado: validado
