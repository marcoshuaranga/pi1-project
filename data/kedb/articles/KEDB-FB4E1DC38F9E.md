---
articulo_id: KEDB-FB4E1DC38F9E
titulo: Problemas frecuentes de configuración y acceso al SIGA Gestor
estado: validado
categoria: Aplicaciones MTC > STD
version: 1
fecha_generacion: 2026-12-05T04:02:15.703213+00:00
---

# Problemas frecuentes de configuración y acceso al SIGA Gestor

## Síntoma
- No puede ingresar al SIGA Gestor / problemas para ingresar.
- La aplicación SIGA Gestor no inicia o presenta errores al arrancar.
- Usuario no encuentra las credenciales o no puede autenticarse.
- Falta el icono/acceso directo en el escritorio.
- Acceso funciona tras activar una característica de Windows.
- Aplicación queda operativa tras reconectar cable de red.
- Reinstalación no soluciona el ingreso (posible obsolescencia de equipo).

## Categoría
Aplicaciones MTC > STD

## Causa probable
- SIGA Gestor no instalado o no parametrizado correctamente en el equipo.
- Cuenta de usuario no habilitada para SIGA (acceso no creado).
- Usuario no dispone de o no recuerda las credenciales (usuario/contraseña).
- Falta conectividad de red (cable desconectado, IP/DNS, red inactiva).
- Dependencia/feature de Windows deshabilitada que impide el funcionamiento del aplicativo.
- Equipo con fallas u obsoleto que impide la correcta ejecución del sistema.
- Acceso directo/icono no creado tras instalación.

## Solución
- Verificar instalación: comprobar si SIGA Gestor está instalado. Si no lo está, instalar el aplicativo y realizar la parametrización según las especificaciones del usuario.
- Configurar y probar: despues de la instalación, configurar parámetros, dejar acceso directo en el escritorio y ejecutar pruebas básicas de acceso/consulta junto con el usuario para validar operatividad.
- Comprobar credenciales: indicar al usuario que verifique su correo donde se envían credenciales; asistir en el ingreso. Si procede, restablecer contraseña o guiar al usuario para recuperar credenciales.
- Validar habilitación de cuenta: si el usuario no tiene el SIGA habilitado, solicitar que envíe el formulario de accesos informáticos correspondiente o gestionar la creación/habilitación de la cuenta desde Mesa de Ayuda/Operaciones.
- Revisar conectividad de red: comprobar estado del cable de red, puertos y conectividad; reconectar cable o reiniciar la interfaz de red para restablecer la conexión.
- Habilitar características de Windows necesarias: revisar y activar la(s) característica(s) de Windows requeridas por SIGA (según documentación del aplicativo) y reiniciar si es necesario.
- Reinstalación y escalamiento: si tras reinstalar el sistema el problema persiste, verificar historial de equipo; si está en lista de renovación o presenta fallas de hardware, gestionar cambio de equipo con la unidad correspondiente.
- Escalar cuando corresponda: si la solución requiere intervención de Operaciones o cambios en servidores/servicios centrales, escalar con evidencia (logs, pruebas) para atención por el equipo responsable.
- Cierre con verificación: confirmar con el usuario la validación y conformidad de la instalación/configuración antes de cerrar el ticket.

## Aplicable a
- Usuarios del SIGA Gestor y SIGA Web en puestos de trabajo Windows.
- Solicitudes de instalación, configuración y acceso al SIGA Gestor.
- Casos con problemas de conectividad de red que afectan la ejecución del SIGA.
- Usuarios que no tienen habilitado el acceso (requieren formulario de accesos informáticos).
- Equipos marcados para renovación o con fallas de hardware.

## Trazabilidad
- Tickets fuente: 89 724, 72 451, 23 823, 73 141, 72 173, 68 335, 66 955, 62 361, 60 944, 58 430, 55 503, 54 640, 54 211, 53 219, 50 598, 49 941, 49 846, 47 899, 46 661, 42 853, 41 677, 41 500, 38 603, 91 855, 90 345, 34 984, 30 399, 30 367, 29 007, 28 797, 27 235, 25 286, 25 092, 22 130, 11 863, 88 884, 8 221, 7 318, 7 253, 7 125, 5 453, 4 050, 3 837, 2 981, 2 742, 85 762, 82 562, 82 003, 81 323, 79 745, 78 095, 78 080, 2 344, 30 119, 88 028, 45 761, 51 110, 58 607, 94 664, 89 809, 75 127, 52 680, 27 495, 78 039, 76 820, 74 007, 73 746, 69 818, 69 832, 69 194, 68 421, 66 408, 61 004, 46 584, 44 250, 44 263, 44 080, 43 758, 41 704, 41 085, 24 995, 1 550, 294, 83 998, 78 579, 69 835, 44 249, 44 262, 43 755, 41 972, 41 973, 49 438, 29 385, 26 416, 94 173, 77 174, 77 178, 77 185, 76 289, 72 803, 72 812, 71 108, 70 529, 70 081, 69 624, 67 690, 67 077, 66 399, 66 415, 65 970, 65 971, 63 924, 63 634, 61 012, 61 055, 60 596, 59 849, 92 475, 54 277, 53 164, 52 845, 52 684, 50 829, 49 953, 49 856, 49 449, 48 828, 48 743, 48 742, 48 693, 47 095, 47 081, 46 647, 45 972, 42 953, 39 142, 92 056, 90 880, 36 209, 36 203, 36 264, 35 396, 35 399, 35 400, 34 425, 32 867, 32 097, 29 914, 29 883, 29 390, 27 508, 27 445, 27 295, 26 298, 25 827, 25 406, 23 868, 22 240, 22 242, 21 491, 89 021, 16 425, 12 435, 10 320, 9 396, 7 356, 7 288, 6 504, 5 148, 4 127, 1 551, 1 554, 1 555, 1 556, 1 557, 1 558, 1 559, 1 561, 1 562, 1 564, 1 565, 1 567, 87 656, 85 170, 83 336, 82 066, 79 762, 78 997, 79 010, 78 613, 48 011, 73 692, 73 279, 69 634, 66 929, 57 448, 73 413, 12 596, 12 598, 43 019, 27 434, 7 018, 9 762, 49 640, 19 318, 13 728, 13 407, 3 766, 84 276, 82 575, 74 779, 14 646, 82 574, 59 844, 36 399, 62 352, 62 354, 62 356, 62 357, 55 589, 55 590, 55 591, 55 592, 55 593, 54 276, 51 210, 36 394, 36 393, 36 398, 36 403, 36 404, 36 405, 36 406, 36 373, 35 447, 35 448, 28 798, 12 873, 7 127, 5 169, 4 052, 4 053, 3 539, 3 540, 83 383, 79 794, 79 746, 36 392, 55 665, 35 449, 17 364, 65 327, 47 238, 6 056, 71 854, 5 524, 45 133, 49 293, 74 458, 48 586, 5 938, 82 067, 79 264, 78 752, 21 575, 71 881, 30 081, 37 703, 89 173, 70 694, 64 314, 64 324, 64 323, 64 322, 64 320, 64 319, 64 318, 64 317, 64 316, 64 321, 57 163, 56 982, 56 996, 56 519, 51 613, 25 805, 15 905, 12 508, 93 767, 35 835, 70 528, 50 572, 14 919, 68 676, 33 366, 42 891, 54 275, 21 931, 81 759, 50 957
- Última actualización: 2026-12-05
- Estado: validado
