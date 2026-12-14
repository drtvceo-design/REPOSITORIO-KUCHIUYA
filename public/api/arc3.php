<?php
declare(strict_types=1);

require_once __DIR__ . '/db.php';

if ($_SERVER['REQUEST_METHOD'] !== 'GET') {
    json_response(['ok' => false, 'error' => 'Method not allowed'], 405);
}

$id = strtoupper(trim((string)($_GET['id'] ?? '')));
if (!preg_match('/^KUCHIUYA-NFT-\d{3}$/', $id)) {
    json_response(['ok' => false, 'error' => 'ID de NFT inválido'], 400);
}

$file = dirname(__DIR__) . '/data/arc3/' . $id . '.json';
if (!is_file($file)) {
    json_response(['ok' => false, 'error' => 'Metadato ARC-3 no encontrado'], 404);
}

header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff');
header('Access-Control-Allow-Origin: *');
if (isset($_GET['download']) && $_GET['download'] === '1') {
    header('Content-Disposition: attachment; filename="' . $id . '_ARC3.json"');
} else {
    header('Cache-Control: public, max-age=3600');
}
readfile($file);
exit;
