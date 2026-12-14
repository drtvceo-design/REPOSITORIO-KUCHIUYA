<?php
declare(strict_types=1);

require_once __DIR__ . '/db.php';

$method = $_SERVER['REQUEST_METHOD'] ?? 'GET';

try {
    $pdo = get_db();

    if ($method === 'GET') {
        $rows = $pdo->query('
            SELECT id, player_name, score, streak, mode, created_at
            FROM game_scores
            ORDER BY score DESC, streak DESC, id ASC
            LIMIT 10
        ')->fetchAll();
        json_response(['ok' => true, 'leaderboard' => $rows]);
    }

    if ($method === 'POST') {
        $body = read_json_body();
        $player = clean_text((string)($body['player_name'] ?? ''), 28);
        $score = (int)($body['score'] ?? -1);
        $streak = (int)($body['streak'] ?? 0);
        $mode = clean_text((string)($body['mode'] ?? 'duelo-60s'), 24);

        if (mb_strlen($player, 'UTF-8') < 2) {
            json_response(['ok' => false, 'error' => 'Ingresa un alias de al menos 2 caracteres.'], 400);
        }
        if ($score < 0 || $score > 10000 || $streak < 0 || $streak > 72) {
            json_response(['ok' => false, 'error' => 'Puntaje fuera de rango.'], 400);
        }

        $nowIso = gmdate('Y-m-d\TH:i:s\Z');
        $stmt = $pdo->prepare('
            INSERT INTO game_scores (player_name, score, streak, mode, created_at)
            VALUES (?, ?, ?, ?, ?)
        ');
        $stmt->execute([$player, $score, $streak, $mode ?: 'duelo-60s', $nowIso]);

        $rows = $pdo->query('
            SELECT id, player_name, score, streak, mode, created_at
            FROM game_scores
            ORDER BY score DESC, streak DESC, id ASC
            LIMIT 10
        ')->fetchAll();

        json_response(['ok' => true, 'leaderboard' => $rows], 201);
    }

    json_response(['ok' => false, 'error' => 'Method not allowed'], 405);
} catch (Throwable $e) {
    json_response(['ok' => false, 'error' => 'Database error'], 500);
}
