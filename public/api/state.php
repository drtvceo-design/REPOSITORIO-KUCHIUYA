<?php
declare(strict_types=1);

require_once __DIR__ . '/db.php';

if ($_SERVER['REQUEST_METHOD'] !== 'GET') {
    json_response(['ok' => false, 'error' => 'Method not allowed'], 405);
}

try {
    $pdo = get_db();

    $likesRows = $pdo->query('SELECT nft_id, likes FROM nft_likes')->fetchAll();
    $likes = [];
    $totalLikes = 0;
    foreach ($likesRows as $row) {
        $cnt = (int)$row['likes'];
        $likes[$row['nft_id']] = $cnt;
        $totalLikes += $cnt;
    }

    $wall = $pdo->query('
        SELECT id, author_alias, kuchiuya_name, race_group, sin_tag,
               anagram_source, exact_anagram, anagram_verified, albur_text, aplausos, created_at
        FROM albur_wall
        ORDER BY id DESC
        LIMIT 24
    ')->fetchAll();

    $totalAlbures = (int)$pdo->query('SELECT COUNT(*) FROM albur_wall')->fetchColumn();
    $totalGames = (int)$pdo->query('SELECT COUNT(*) FROM game_scores')->fetchColumn();

    $leaderboard = $pdo->query('
        SELECT id, player_name, score, streak, mode, created_at
        FROM game_scores
        ORDER BY score DESC, streak DESC, id ASC
        LIMIT 10
    ')->fetchAll();

    $nftsTotal = count(glob(dirname(__DIR__) . '/data/arc3/KUCHIUYA-NFT-*.json') ?: []);
    if ($nftsTotal <= 0) {
        $nftsTotal = 72;
    }

    json_response([
        'ok' => true,
        'stats' => [
            'nfts_total' => $nftsTotal,
            'total_likes' => $totalLikes,
            'total_albures' => $totalAlbures,
            'total_games' => $totalGames,
        ],
        'likes' => $likes,
        'wall' => $wall,
        'leaderboard' => $leaderboard,
    ]);
} catch (Throwable $e) {
    json_response(['ok' => false, 'error' => 'Database error'], 500);
}
