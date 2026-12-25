# Requerimientos del sistema

Amplía la Actividad 1 con actores, prioridades, criterios de aceptación, permisos y reglas de negocio.

## 1. La organización

**Banco de Alimentos del Norte** es un caso ficticio. Las cifras son supuestos para dimensionar el proyecto, no datos reales.

| Dato | Supuesto |
|---|---|
| Ubicación | Santiago de los Caballeros, una bodega |
| Personal | 12 personas, 5 de ellas en bodega |
| Donantes activos | 60, entre supermercados, tiendas y personas |
| Donaciones | Unas 120 al mes, cerca de 15 toneladas de alimentos |
| Organizaciones atendidas | 35: comedores, hogares de ancianos y escuelas |

Hoy registra donaciones y entregas en hojas de cálculo separadas. Por eso hay productos que vencen sin entregarse, registros duplicados o incompletos y reportes poco confiables para donantes y organizaciones.

## 2. Tecnologías

Python con Flask, PostgreSQL 16, HTML, JavaScript y Bootstrap 5, Nginx, Docker Compose y GitHub Actions.

## 3. Usuarios y permisos

| Acción | Administrador | Operador de bodega | Consulta |
|---|:---:|:---:|:---:|
| Ver inventario y alertas | ✅ | ✅ | ✅ |
| Ver y exportar reportes | ✅ | ✅ | ✅ |
| Registrar donaciones, entregas y ajustes | ✅ | ✅ | ❌ |
| Gestionar productos, donantes y organizaciones | ✅ | ✅ | ❌ |
| Gestionar usuarios y roles | ✅ | ❌ | ❌ |

## 4. Requerimientos funcionales

Prioridad **alta**: sin esto el sistema no cumple su objetivo. **Media**: necesario para operar bien. En «Actor», administrador y operador se abrevian como Admin. y Oper.

| ID | Requerimiento | Actor | Prioridad | Criterio de aceptación |
|---|---|---|---|---|
| RF-01 | Registrar donantes | Admin., Oper. | Media | Al guardar un donante con nombre y tipo, aparece en la lista; sin nombre, se rechaza |
| RF-02 | Registrar donaciones | Admin., Oper. | Alta | Cada producto recibido crea un lote con su vencimiento; si una línea falla, no se guarda nada |
| RF-03 | Controlar existencias por lote | Todos | Alta | Se ve la cantidad, el vencimiento y la ubicación de cada lote; la cantidad nunca es negativa |
| RF-04 | Aplicar salida FEFO | Admin., Oper. | Alta | Con un lote A de 30 que vence en 10 días y un lote B de 210 que vence en 120, entregar 35.5 deja A en 0 y B en 204.5 |
| RF-05 | Alertar vencimientos y existencias bajas | Todos | Alta | Un lote que vence en 30 días o menos aparece como «Por vencer»; un producto bajo su mínimo aparece en el aviso |
| RF-06 | Registrar organizaciones | Admin., Oper. | Media | Al guardar una organización, se puede elegir en una entrega; inactiva, deja de aparecer |
| RF-07 | Registrar entregas | Admin., Oper. | Alta | La entrega descuenta existencias y muestra de qué lotes salió |
| RF-08 | Generar reportes por período | Todos | Media | El reporte solo incluye registros entre las fechas elegidas, ambas incluidas |
| RF-09 | Exportar a CSV | Todos | Media | El archivo abre en una hoja de cálculo con tildes y columnas correctas |
| RF-10 | Administrar usuarios y roles | Admin. | Alta | Cada rol solo puede hacer lo indicado en la sección 3, incluso si llama directamente a la API |
| RF-11 | Registrar ajustes | Admin., Oper. | Media | El ajuste descuenta del lote y guarda motivo, responsable y fecha |

Pruebas de cada criterio: [pruebas-aceptacion.md](pruebas-aceptacion.md).

## 5. Reglas de negocio

1. **Entrega mayor que la existencia:** se rechaza completa, no se descuenta nada y se informa cuánto hay disponible.
2. **Orden de salida:** primero el lote que vence antes. Un lote vencido nunca se entrega; se da de baja con un ajuste.
3. **Alerta de vencimiento:** 30 días antes. El día del vencimiento, el lote todavía se puede entregar.
4. **Existencia baja:** la cantidad sin vencer es menor que el `stock_minimo` del producto. Con mínimo 0 no se avisa.
5. **Fechas:** no se aceptan donaciones ni entregas con fecha futura, ni lotes ya vencidos al recibirse.
6. **Historial:** donaciones, entregas y ajustes no se editan ni se eliminan.
7. **Contraseñas:** se guarda solo su *hash* Argon2id, con un mínimo de 8 caracteres. Precisa el RNF-05, que decía «cifradas».
