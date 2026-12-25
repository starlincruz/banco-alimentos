# Pruebas de aceptación

Relaciona cada [requerimiento](requerimientos.md) con la prueba que lo comprueba.

- **Automática:** está en `tests/test_api.py` y se ejecuta con `docker compose run --rm --build pruebas`.
- **Manual:** la hace un integrante en <http://localhost:8080> con los datos de demostración. Anota el resultado, tu nombre y la fecha.

## Requerimientos funcionales

| ID | Prueba automática | Prueba manual | Resultado manual, integrante y fecha |
|---|---|---|---|
| RF-01 Donantes | `test_crud_completo[donantes]` | Crear, editar y eliminar un donante | |
| RF-02 Donaciones | `test_donacion_crea_lotes_y_no_deja_nada_si_falla`, `test_fechas_de_movimientos` | Registrar una donación con dos productos; ambos lotes aparecen en Inventario | |
| RF-03 Existencias por lote | `test_donacion_crea_lotes…`, `test_ajuste_descuenta` | Buscar un lote y comprobar su ubicación y cantidad | |
| RF-04 FEFO | `test_entrega_reparte_por_fefo_entre_lotes` | Con dos lotes de un producto, entregar más de lo que tiene el primero en vencer; se agota ese y sigue el otro | |
| RF-05 Alertas | `test_existencias_bajas_segun_minimo` | Subir el mínimo de un producto por encima de su existencia; aparece en el aviso de Inventario | |
| RF-06 Organizaciones | `test_crud_completo[organizaciones]` | Crear, editar y eliminar una organización | |
| RF-07 Entregas | `test_entrega_reparte…`, `test_entrega_rechaza_exceso…` | Pedir más de lo disponible; el sistema lo rechaza y no descuenta nada | |
| RF-08 Reportes | `test_reportes_filtran_por_fecha` | Filtrar cada reporte por fechas | |
| RF-09 CSV | — | Exportar un listado y un reporte, y abrirlos en Excel o LibreOffice con tildes y columnas correctas | |
| RF-10 Usuarios y roles | `test_permisos_por_rol`, `test_usuario_desactivado…` | Entrar con los tres roles y comparar los menús | |
| RF-11 Ajustes | `test_ajuste_descuenta`, `test_cantidades_invalidas` | Dar de baja el lote vencido L-0001 | |

## Requerimientos no funcionales

Mediciones del 25 de diciembre de 2026, en un equipo con 4 procesadores y 8 GB asignados a WSL.

| ID | Cómo se comprobó | Resultado |
|---|---|---|
| RNF-01 Licencia | Repositorio público con GPLv3 | Cumple |
| RNF-02 Instalación | Instalación desde cero con Docker Compose | Funciona. Falta cronometrarla en el equipo de otro integrante (límite: 30 min) |
| RNF-03 Rendimiento | `tests/carga.py`: 50 usuarios simultáneos durante 30 s, solo consultas | Cumple: p95 de 0.21 s en 2356 peticiones, sin errores. Los 50 inicios de sesión en el mismo instante tuvieron un p95 de 1.3 s |
| RNF-04 Accesibilidad | axe-core con las reglas WCAG 2.1 A y AA en todas las pantallas, a 1360 y 320 px | Sin fallos detectados. Falta la revisión manual con teclado y lector de pantalla: una herramienta no detecta todo |
| RNF-05 Seguridad | Contraseñas con *hash* Argon2id, permisos por rol y bitácora; `test_sin_sesion_no_hay_acceso`, `test_permisos_por_rol`, `test_hash_anterior_se_actualiza_a_argon2` | Cumple en local. Para publicarlo en red hacen falta HTTPS y quitar los usuarios de demostración |
| RNF-06 Datos personales | Aviso de privacidad y recordatorio de consentimiento en los formularios | Implementado. No sustituye una revisión legal |
| RNF-07 Respaldo | Copia diaria; se borraron los lotes y se restauraron | Cumple: restauración en 1 s con los datos de demostración (límite: 4 h) |
| RNF-08 Cobertura | `pytest-cov`; la prueba falla por debajo del 70 % | Cumple: 94 % |
| RNF-09 Compatibilidad | Chrome, a 1360 y 320 px | Cumple en Chrome. Falta probar en Firefox, Edge y un teléfono real |

Repetir la prueba de carga (el sistema debe estar encendido y con datos de demostración):

```bash
docker compose run --rm --no-deps pruebas python tests/carga.py
```
