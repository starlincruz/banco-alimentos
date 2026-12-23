<?php

$archivoEnv = dirname(__DIR__) . '/.env';

$config = parse_ini_file($archivoEnv);

$host = '127.0.0.1';
$puerto = '5433';
$baseDatos = $config['POSTGRES_DB'];
$usuario = $config['POSTGRES_USER'];
$password = $config['POSTGRES_PASSWORD'];

try {
    $conexion = new PDO(
        "pgsql:host=$host;port=$puerto;dbname=$baseDatos",
        $usuario,
        $password
    );

    $conexion->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);

} catch (PDOException $e) {
    die("Error de conexión con la base de datos.");
}