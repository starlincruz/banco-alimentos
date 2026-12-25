
<?php
session_start();
require_once __DIR__ . '/conexion.php';

$error = '';
$mensaje = '';

function limpiar($valor) {
    return htmlspecialchars((string)$valor, ENT_QUOTES, 'UTF-8');
}

// AGREGAR Y EDITAR PRODUCTOS
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $accion = $_POST['accion'] ?? '';

    try {
        if ($accion === 'agregar' || $accion === 'editar') {
            $nombre = trim($_POST['nombre'] ?? '');
            $categoria = trim($_POST['categoria'] ?? '');
            $unidad = trim($_POST['unidad_medida'] ?? '');

            if ($nombre === '' || $categoria === '' || $unidad === '') {
                throw new Exception('Completa todos los campos.');
            }

            if ($accion === 'agregar') {
                $sql = "INSERT INTO producto
                        (nombre, categoria, unidad_medida)
                        VALUES (?, ?, ?)";
                $stmt = $conexion->prepare($sql);
                $stmt->execute([$nombre, $categoria, $unidad]);
                $mensaje = 'Producto agregado correctamente.';
            } else {
                $id = (int)($_POST['id_producto'] ?? 0);

                $sql = "UPDATE producto
                        SET nombre = ?, categoria = ?, unidad_medida = ?
                        WHERE id_producto = ?";
                $stmt = $conexion->prepare($sql);
                $stmt->execute([$nombre, $categoria, $unidad, $id]);
                $mensaje = 'Producto actualizado correctamente.';
            }
        }

        // ELIMINAR PRODUCTOS
        if ($accion === 'eliminar') {
            $id = (int)($_POST['id_producto'] ?? 0);

            $stmt = $conexion->prepare(
                "DELETE FROM producto WHERE id_producto = ?"
            );
            $stmt->execute([$id]);
            $mensaje = 'Producto eliminado correctamente.';
        }

    } catch (PDOException $e) {
        $error = 'No se pudo realizar la operación. Puede existir una relación con otros registros.';
    } catch (Exception $e) {
        $error = $e->getMessage();
    }
}

// BUSCAR PRODUCTO PARA EDITAR
$editar = null;

if (isset($_GET['editar'])) {
    $stmt = $conexion->prepare(
        "SELECT * FROM producto WHERE id_producto = ?"
    );
    $stmt->execute([(int)$_GET['editar']]);
    $editar = $stmt->fetch(PDO::FETCH_ASSOC);
}

// MOSTRAR PRODUCTOS
try {
    $consulta = $conexion->query("
        SELECT p.id_producto,
               p.nombre,
               p.categoria,
               p.unidad_medida,
               COALESCE(SUM(l.cantidad_disponible), 0)
               AS cantidad_disponible
        FROM producto p
        LEFT JOIN lote l
        ON p.id_producto = l.id_producto
        GROUP BY p.id_producto, p.nombre,
                 p.categoria, p.unidad_medida
        ORDER BY p.id_producto
    ");

    $productos = $consulta->fetchAll(PDO::FETCH_ASSOC);

} catch (PDOException $e) {
    $productos = [];
    $error = 'Error al cargar los productos.';
}
?>

<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CRUD de productos</title>

<style>
body {
    font-family: Arial, sans-serif;
    background: #f4f6f8;
    margin: 25px;
    color: #263238;
}

.contenedor {
    max-width: 1100px;
    margin: auto;
}

h1, h2 {
    color: #176b45;
}

.panel {
    background: white;
    padding: 20px;
    margin-bottom: 20px;
    border-radius: 10px;
}

input {
    padding: 10px;
    margin: 7px 0;
    width: 95%;
    border: 1px solid #ccc;
    border-radius: 5px;
}

button, .boton {
    padding: 9px 14px;
    border: none;
    border-radius: 5px;
    cursor: pointer;
    text-decoration: none;
    display: inline-block;
}

.guardar {
    background: #176b45;
    color: white;
}

.editar {
    background: #2563eb;
    color: white;
}

.eliminar {
    background: #dc2626;
    color: white;
}

.cancelar {
    background: #64748b;
    color: white;
}

table {
    width: 100%;
    border-collapse: collapse;
    background: white;
}

th, td {
    padding: 12px;
    border-bottom: 1px solid #ddd;
    text-align: left;
}

th {
    background: #176b45;
    color: white;
}

.mensaje {
    padding: 12px;
    background: #dcfce7;
    color: #166534;
    margin-bottom: 15px;
}

.error {
    padding: 12px;
    background: #fee2e2;
    color: #991b1b;
    margin-bottom: 15px;
}
</style>
</head>

<body>

<div class="contenedor">

<h1>Inventario de productos</h1>

<?php if ($mensaje): ?>
<div class="mensaje"><?= limpiar($mensaje) ?></div>
<?php endif; ?>

<?php if ($error): ?>
<div class="error"><?= limpiar($error) ?></div>
<?php endif; ?>

<div class="panel">

<h2><?= $editar ? 'Editar producto' : 'Agregar producto' ?></h2>

<form method="POST">

<input type="hidden" name="accion"
value="<?= $editar ? 'editar' : 'agregar' ?>">

<?php if ($editar): ?>
<input type="hidden" name="id_producto"
value="<?= limpiar($editar['id_producto']) ?>">
<?php endif; ?>

<label>Nombre del producto</label>
<input type="text" name="nombre" required
value="<?= limpiar($editar['nombre'] ?? '') ?>">

<label>Categoría</label>
<input type="text" name="categoria" required
value="<?= limpiar($editar['categoria'] ?? '') ?>">

<label>Unidad de medida</label>
<input type="text" name="unidad_medida" required
value="<?= limpiar($editar['unidad_medida'] ?? '') ?>">

<button class="guardar" type="submit">
<?= $editar ? 'Guardar cambios' : 'Agregar producto' ?>
</button>

<?php if ($editar): ?>
<a href="inventario_crud.php" class="boton cancelar">
Cancelar
</a>
<?php endif; ?>

</form>
</div>

<div class="panel">

<h2>Productos registrados</h2>

<table>
<thead>
<tr>
<th>ID</th>
<th>Nombre</th>
<th>Categoría</th>
<th>Unidad</th>
<th>Cantidad disponible</th>
<th>Acciones</th>
</tr>
</thead>

<tbody>

<?php foreach ($productos as $producto): ?>

<tr>
<td><?= limpiar($producto['id_producto']) ?></td>
<td><?= limpiar($producto['nombre']) ?></td>
<td><?= limpiar($producto['categoria']) ?></td>
<td><?= limpiar($producto['unidad_medida']) ?></td>
<td><?= limpiar($producto['cantidad_disponible']) ?></td>

<td>

<a class="boton editar"
href="?editar=<?= limpiar($producto['id_producto']) ?>">
Editar
</a>

<form method="POST"
style="display:inline"
onsubmit="return confirm('¿Deseas eliminar este producto?');">

<input type="hidden" name="accion" value="eliminar">

<input type="hidden" name="id_producto"
value="<?= limpiar($producto['id_producto']) ?>">

<button class="eliminar" type="submit">
Eliminar
</button>

</form>

</td>
</tr>

<?php endforeach; ?>

</tbody>
</table>

</div>

<a href="index.php">Volver al inicio</a>

</div>

</body>
</html>
