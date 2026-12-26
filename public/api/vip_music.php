<?php
declare(strict_types=1);

/**
 * API pública para el Estudio "Crear Música VIP" (kuchiuyas.com/vip-musica).
 * - GET: lista últimas 25 propuestas VIP (sin exponer ip_hash ni credenciales privadas).
 * - POST: guarda una nueva idea/enlace Suno con cortafuegos judicial ACTIVE_ZERO_MIX y rate-limit.
 */

require_once __DIR__ . '/db.php';

function contains_judicial_block(string $text): bool
{
    $low = mb_strtolower($text, 'UTF-8');
    $blocked = [
        'sirej', 'nurej', 'cud', 'juzgado', 'expediente',
        'memorial', 'decreto', 'sentencia', 'magistratura',
    ];
    foreach ($blocked as $term) {
        if (str_contains($low, $term)) {
            return true;
        }
    }
    return false;
}

$pdo = get_db();
$method = strtoupper($_SERVER['REQUEST_METHOD'] ?? 'GET');

if ($method === 'GET') {
    $stmt = $pdo->query('
        SELECT id, vip_alias, song_title, genre_route, suno_song_url, status, created_at
        FROM vip_music_requests
        ORDER BY id DESC
        LIMIT 25
    ');
    $rows = $stmt->fetchAll(PDO::FETCH_ASSOC) ?: [];
    json_response([
        'ok' => true,
        'count' => count($rows),
        'items' => $rows,
    ]);
}

if ($method !== 'POST') {
    json_response(['ok' => false, 'error' => 'Método no permitido'], 405);
}

$body = read_json_body();
$vipAlias = clean_text((string)($body['vip_alias'] ?? ''), 60);
$songTitle = clean_text((string)($body['song_title'] ?? ''), 100);
$genreRoute = clean_text((string)($body['genre_route'] ?? ''), 80);
$stylePrompt = clean_text((string)($body['style_prompt'] ?? ''), 900);
$lyricsOrIdea = clean_text((string)($body['lyrics_or_idea'] ?? ''), 3000);
$sunoUrl = trim((string)($body['suno_song_url'] ?? ''));

if ($vipAlias === '' || $songTitle === '' || $lyricsOrIdea === '') {
    json_response(['ok' => false, 'error' => 'Alias VIP, título y letra/idea son obligatorios.'], 400);
}

if (contains_judicial_block($vipAlias . ' ' . $songTitle . ' ' . $stylePrompt . ' ' . $lyricsOrIdea . ' ' . $sunoUrl)) {
    json_response([
        'ok' => false,
        'error' => 'Contenido rechazado por el cortafuegos creativo ACTIVE_ZERO_MIX.',
    ], 403);
}

if ($sunoUrl !== '') {
    $validPrefix = str_starts_with($sunoUrl, 'https://suno.com/song/')
        || str_starts_with($sunoUrl, 'https://suno.com/playlist/');
    if (!$validPrefix || !filter_var($sunoUrl, FILTER_VALIDATE_URL)) {
        json_response([
            'ok' => false,
            'error' => 'El enlace debe comenzar por https://suno.com/song/ o https://suno.com/playlist/.',
        ], 400);
    }
}

$ipHash = get_client_ip_hash();
$oneHourAgo = gmdate('Y-m-d\TH:i:s\Z', time() - 3600);
$rl = $pdo->prepare('SELECT COUNT(*) FROM vip_music_requests WHERE ip_hash = ? AND created_at >= ?');
$rl->execute([$ipHash, $oneHourAgo]);
if ((int)$rl->fetchColumn() >= 5) {
    json_response([
        'ok' => false,
        'error' => 'Límite temporal alcanzado (máx. 5 envíos por hora). Intenta más tarde.',
    ], 429);
}

$now = gmdate('Y-m-d\TH:i:s\Z');
$ins = $pdo->prepare('
    INSERT INTO vip_music_requests
        (vip_alias, song_title, genre_route, style_prompt, lyrics_or_idea, suno_song_url, status, ip_hash, created_at)
    VALUES (?, ?, ?, ?, ?, ?, "pendiente", ?, ?)
');
$ins->execute([
    $vipAlias,
    $songTitle,
    $genreRoute !== '' ? $genreRoute : 'Libre',
    $stylePrompt,
    $lyricsOrIdea,
    $sunoUrl,
    $ipHash,
    $now,
]);

$newId = (int)$pdo->lastInsertId();
json_response([
    'ok' => true,
    'item' => [
        'id' => $newId,
        'vip_alias' => $vipAlias,
        'song_title' => $songTitle,
        'genre_route' => $genreRoute !== '' ? $genreRoute : 'Libre',
        'suno_song_url' => $sunoUrl,
        'status' => 'pendiente',
        'created_at' => $now,
    ],
], 201);
