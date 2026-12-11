---
articulo_id: KEDB-3FBDB5DA38DD
titulo: Creación y configuración de acceso directo del Aplicativo STD en el escritorio
estado: validado
categoria: Aplicaciones MTC > STD
version: 1
fecha_generacion: 2026-12-05T04:06:49.687487+00:00
---

# Creación y configuración de acceso directo del Aplicativo STD en el escritorio

## Síntoma
El usuario solicita crear el acceso directo del aplicativo STD o no encuentra/puede acceder al icono en su escritorio; el acceso directo no abre la aplicación o no tiene acceso remoto.

## Categoría
Aplicaciones MTC > STD

## Causa probable
No se ha creado o configurado el acceso directo; la ruta al ejecutable/URL es incorrecta; falta parametrización del aplicativo; el usuario no tiene la conectividad remota necesaria (VPN GlobalProtect) o permisos requeridos.

## Solución
1) Verificar que el aplicativo STD esté instalado o accesible (localmente o vía servidor/URL). 
2) Para aplicación local: localizar el ejecutable (.exe), clic derecho -> Crear acceso directo y moverlo al Escritorio; o en el Escritorio: clic derecho -> Nuevo -> Acceso directo -> ingresar la ruta completa al ejecutable -> Siguiente -> Nombre -> Finalizar. 
3) Para aplicación web o URL: crear acceso directo nuevo e ingresar la URL correspondiente. 
4) Revisar propiedades del acceso directo (Destino, Iniciar en, Ejecutar como administrador si aplica) y ajustar argumentos necesarios. 
5) Si el acceso es remoto, confirmar y configurar GlobalProtect (VPN) antes de validar acceso al STD. 
6) Validar con el usuario que el acceso abre correctamente y solicitar conformidad. 
7) Si persiste el problema por permisos de cuenta o gestión documental, escalar a la Oficina de Atención al Ciudadano y Gestión Documentaria o al soporte de aplicaciones para parametrización avanzada.

## Aplicable a
Usuarios finales con equipos Windows que requieran acceso al Aplicativo STD (equipos de escritorio y portátiles, usuarios en red local o remotos que usan VPN GlobalProtect).

## Trazabilidad
- Tickets fuente: 44 986, 44 638, 44 251, 44 264, 44 081, 43 729, 43 738, 43 744, 43 756, 87 525, 83 817, 79 718, 77 741, 76 450, 76 416, 74 144, 71 536, 67 824, 46 623, 46 620, 44 220, 78 774, 78 772, 51 549, 90 637, 90 643, 66 109, 66 105, 62 443, 62 054, 34 900, 87 011, 53 411, 37 076, 69 810, 76 059, 70 532, 90 103, 90 168, 90 169, 90 170, 90 171, 90 172, 90 173, 90 174, 90 175, 90 176, 90 177, 83 175, 43 617, 43 631, 43 647, 41 086, 40 965, 40 972, 40 796, 40 747, 40 781, 77 758, 77 759, 77 762, 73 340, 67 007, 42 265, 35 867, 35 868, 94 797, 71 402, 10 169, 96 043, 96 058, 95 982, 95 644, 95 451, 95 436, 94 920, 94 594, 94 548, 94 566, 77 974, 77 960, 67 750, 67 415, 65 508, 65 557, 65 548, 65 535, 65 527, 65 497, 65 411, 61 272, 60 859, 56 855, 56 598, 55 250, 91 803, 91 795, 91 790, 91 783, 91 776, 91 769, 91 762, 91 755, 90 342, 90 380, 90 235, 19 778, 90 208, 90 062, 89 563, 89 549, 89 544, 89 217, 89 215, 89 212, 89 210, 89 206, 89 203, 89 202, 89 201, 89 200, 89 199, 89 198, 89 197, 89 196, 89 195, 89 194, 89 193, 89 191, 89 190, 89 189, 89 188, 89 186, 89 185, 89 182, 89 181, 10 764, 10 212, 86 878, 86 824, 86 778, 86 767, 86 045, 84 975, 84 647, 82 175, 81 602, 81 357, 80 248, 80 052, 79 670, 39 229, 19 584, 19 572, 19 564, 19 557, 19 080, 19 002, 19 033, 19 045, 19 053, 19 072
- Última actualización: 2026-12-05
- Estado: validado
