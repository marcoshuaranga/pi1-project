---
articulo_id: KEDB-A47E3AA963E8
titulo: Fallo al firmar en STD usando SignNet (instalación, configuración o certificado)
estado: validado
categoria: Aplicaciones MTC > STD
version: 1
fecha_generacion: 2026-12-05T04:10:47.222338+00:00
---

# Fallo al firmar en STD usando SignNet (instalación, configuración o certificado)

## Síntoma
Imposibilidad de firmar documentos desde el STD; errores durante la firma; SignNet no responde o no aparece como opción; mensaje de certificado expirado; solicitud de creación de acceso directo para SignNet.

## Categoría
Aplicaciones MTC > STD

## Causa probable
Instalación corrupta o incompleta del aplicativo/plug-in SignNet, componentes necesarios para firma con DNIe no instalados, certificado digital del usuario expirado o con conflictos en el almacén de certificados de Windows, procesos residuales de SignNet en disco o sesión de dominio que impiden la correcta carga, o configuración ausente (p. ej. acceso directo).

## Solución
Pasos recomendados:
1) Verificar validez del certificado digital del usuario. Si está expirado, coordinar renovación o configurar firma temporal con DNI electrónico.
2) Cerrar sesión de dominio del usuario y reiniciar el equipo. Asegurarse de detener procesos/residuos de SignNet (por ejemplo desde unidad C:) antes de reinstalar.
3) Desinstalar SignNet completamente; eliminar restos de la instalación si existen carpetas o servicios residuales.
4) Instalar la versión/plug-in actualizado de SignNet y los componentes adicionales necesarios para firma con DNI electrónico.
5) Si aplica, instalar controladores y software del DNIe y configurar los componentes para que el STD reconozca el DNIe.
6) Revisar y limpiar certificados problemáticos en el almacén de certificados de Windows (eliminar certificados duplicados o expirados) y, si fue necesario, restablecer contraseña de usuario.
7) Crear acceso directo si el usuario lo solicita para facilitar el acceso al aplicativo.
8) Reiniciar el equipo y realizar pruebas de firma en el STD junto con el usuario. Obtener su conformidad explícita tras la verificación.
9) Si el problema persiste, elevar incidente a soporte STD adjuntando logs, capturas y detalle de acciones realizadas para investigación.

## Aplicable a
Usuarios del STD que realizan firma electrónica con SignNet en equipos Windows; firmas con DNI electrónico (DNIe); equipos donde SignNet fue actualizado, reinstalado o presenta errores de certificado.

## Trazabilidad
- Tickets fuente: 40 751, 29 245, 4 530, 95 917, 95 340, 95 165, 77 634, 76 810, 74 173, 74 088, 73 941, 70 801, 69 741, 68 829, 68 138, 66 221, 65 956, 65 952, 65 742, 61 003, 58 131, 93 968, 93 534, 57 646, 57 108, 57 178, 55 689, 55 671, 55 682, 54 550, 35 989, 33 877, 33 649, 33 580, 32 925, 32 575, 32 183, 31 472, 31 456, 30 933, 30 667, 29 974, 29 593, 29 452, 28 965, 29 140, 29 115, 29 094, 28 999, 28 947, 28 283, 28 285, 28 398, 28 580, 28 583, 28 585, 28 594, 28 464, 28 413, 28 563, 28 526, 28 515, 28 481, 28 362, 28 405, 22 575, 22 398, 22 270, 21 896, 89 437, 88 785, 88 792, 17 101, 16 441, 14 010, 4 045, 3 229, 3 221, 85 310, 84 774, 81 342, 80 904, 78 648, 78 123, 70 459, 25 011, 60 609
- Última actualización: 2026-12-05
- Estado: validado
