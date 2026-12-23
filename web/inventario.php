<?php
require_once 'conexion.php';

try {
    $consulta = $conexion->query(
        "SELECT nombre, categoria, unidad_medida
         FROM producto
         ORDER BY nombre"
    );

    $productos = $consulta->fetchAll(PDO::FETCH_ASSOC);

} catch (PDOException $e) {
    die("No se pudieron cargar los productos.");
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
            background: #f4f6f4;
            margin: 0;
            padding: 30px;
        }

        h1 {
            color: #168b43;
        }

        .contenedor {
            background: white;
            padding: 25px;
            border-radius: 10px;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }

        th, td {
            padding: 14px;
            border-bottom: 1px solid #ddd;
            text-align: left;
        }

        th {
            background: #168b43;
            color: white;
        }

        a {
            color: #168b43;
        }
    </style>
</head>

<body>

<div class="contenedor">

    <h1>Inventario de Productos</h1>

    <p>Productos registrados en el Banco de Alimentos.</p>

    <table>
        <tr>
            <th>Producto</th>
            <th>Categoría</th>
            <th>Unidad de medida</th>
        </tr>

        <?php foreach ($productos as $producto): ?>
            <tr>
                <td><?= htmlspecialchars($producto['nombre']) ?></td>
                <td><?= htmlspecialchars($producto['categoria']) ?></td>
                <td><?= htmlspecialchars($producto['unidad_medida']) ?></td>
            </tr>
        <?php endforeach; ?>

    </table>

    <p>Total de productos: <?= count($productos) ?></p>

    <a href="index.php">Volver al inicio</a>

</div>

</body>
</html>