
<?php
require_once __DIR__ . '/conexion.php';

$productos = [];
$error = '';

try {
    $consulta = $conexion->query("
        SELECT
            p.id_producto,
            p.nombre,
            p.categoria,
            p.unidad_medida,
            COALESCE(SUM(l.cantidad_disponible), 0) AS cantidad_disponible
        FROM producto p
        LEFT JOIN lote l ON p.id_producto = l.id_producto
        GROUP BY
            p.id_producto,
            p.nombre,
            p.categoria,
            p.unidad_medida
        ORDER BY p.id_producto
    ");

    $productos = $consulta->fetchAll(PDO::FETCH_ASSOC);

} catch (PDOException $e) {
    $error = "No se pudo cargar el inventario: " . $e->getMessage();
}
?>
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Inventario - Banco de Alimentos</title>

    <style>
        body {
            font-family: Arial, sans-serif;
            background: #f4f6f9;
            margin: 0;
            padding: 30px;
            color: #333;
        }

        .contenedor {
            max-width: 1000px;
            margin: 40px auto;
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px #00000015;
        }

        h1 {
            color: #243e70;
            text-align: center;
        }

        .subtitulo {
            text-align: center;
            margin-bottom: 25px;
        }

        a {
            color: #243e70;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 25px;
        }

        th {
            background: #243e70;
            color: white;
            padding: 14px;
        }

        td {
            padding: 13px;
            border-bottom: 1px solid #ddd;
            text-align: center;
        }

        tr:hover {
            background: #f1f4f8;
        }

        .total {
            font-weight: bold;
            margin-top: 20px;
        }

        .error {
            background: #ffe5e5;
            color: #a00000;
            padding: 12px;
            border-radius: 5px;
        }

        .vacio {
            text-align: center;
            padding: 20px;
        }
    </style>
</head>

<body>

<div class="contenedor">

    <h1>Inventario de Productos</h1>

    <p class="subtitulo">Banco de Alimentos</p>

    <a href="index.php">Volver al inicio</a>

    <?php if ($error !== ''): ?>

        <p class="error">
            <?= htmlspecialchars($error) ?>
        </p>

    <?php elseif (count($productos) === 0): ?>

        <p class="vacio">No hay productos registrados.</p>

    <?php else: ?>

        <table>
            <thead>
                <tr>
                    <th>ID</th>
                    <th>Producto</th>
                    <th>Categoría</th>
                    <th>Unidad de medida</th>
                    <th>Cantidad disponible</th>
                </tr>
            </thead>

            <tbody>
                <?php foreach ($productos as $producto): ?>
                    <tr>
                        <td><?= htmlspecialchars((string)$producto['id_producto']) ?></td>
                        <td><?= htmlspecialchars($producto['nombre']) ?></td>
                        <td><?= htmlspecialchars($producto['categoria']) ?></td>
                        <td><?= htmlspecialchars($producto['unidad_medida']) ?></td>
                        <td><?= htmlspecialchars((string)$producto['cantidad_disponible']) ?></td>
                    </tr>
                <?php endforeach; ?>
            </tbody>
        </table>

        <p class="total">
            Total de productos: <?= count($productos) ?>
        </p>

    <?php endif; ?>

</div>

</body>
</html>