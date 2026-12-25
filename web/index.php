<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Banco de Alimentos</title>

    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: Arial, sans-serif;
            background: #f4f7f5;
            color: #26352b;
        }

        header {
            background: #176b45;
            color: white;
            padding: 25px;
        }

        header h1 {
            margin-bottom: 8px;
        }

        nav {
            background: white;
            padding: 18px;
            display: flex;
            gap: 25px;
        }

        nav a {
            color: #176b45;
            text-decoration: none;
            font-weight: bold;
        }

        main {
            padding: 35px;
        }

        .panel {
            background: white;
            padding: 25px;
            border-radius: 12px;
            margin-top: 20px;
        }

        .cards {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
            gap: 20px;
            margin-top: 25px;
        }

        .card {
            background: white;
            padding: 25px;
            border-radius: 12px;
            border-left: 5px solid #176b45;
        }

        .card h3 {
            color: #176b45;
            margin-bottom: 10px;
        }
    </style>
</head>

<body>

    <header>
        <h1>Banco de Alimentos</h1>
        <p>Sistema de gestión de donaciones y alimentos</p>
    </header>

    <nav>
        <a href="#">Inicio</a>
        <a href="#">Donaciones</a>
        <a href="#">Inventario</a>
        <a href="#">Entregas</a>
    </nav>

    <main>
        <h2>Panel principal</h2>
        <p>Bienvenido al sistema del Banco de Alimentos.</p>

        <div class="cards">
            <div class="card">
                <h3>Donaciones</h3>
                <p>Gestión de donaciones recibidas.</p>
            </div>

            <div class="card">
                <h3>Inventario</h3>
                <p>Control de productos disponibles.</p>
            </div>

            <div class="card">
                <h3>Entregas</h3>
                <p>Seguimiento de alimentos entregados.</p>
            </div>
        </div>

        <div class="panel">
            <h2>Bienvenido</h2>
            <p>Desde aquí se podrá gestionar la información del Banco de Alimentos.</p>
        </div>
    </main>

</body>
</html>