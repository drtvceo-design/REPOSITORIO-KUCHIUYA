<?php
declare(strict_types=1);

require_once __DIR__ . '/db.php';

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    json_response(['ok' => false, 'error' => 'Method not allowed'], 405);
}

try {
    $body = read_json_body();
    $action = (string)($body['action'] ?? '');
    $pdo = get_db();
    $ipHash = get_client_ip_hash();
    $nowTs = time();
    $nowIso = gmdate('Y-m-d\TH:i:s\Z');

    if ($action === 'like_nft') {
        $nftId = strtoupper(trim((string)($body['nft_id'] ?? '')));
        if (!preg_match('/^KUCHIUYA-NFT-\d{3}$/', $nftId)) {
            json_response(['ok' => false, 'error' => 'ID de NFT inválido'], 400);
        }

        $targetKey = 'nft:' . $nftId;
        $chk = $pdo->prepare('SELECT COUNT(*) FROM like_events WHERE target_key = ? AND ip_hash = ? AND created_at > ?');
        $chk->execute([$targetKey, $ipHash, $nowTs - 3]);
        $recent = (int)$chk->fetchColumn();

        if ($recent === 0) {
            $ins = $pdo->prepare('
                INSERT INTO nft_likes (nft_id, likes, updated_at) VALUES (?, 1, ?)
                ON CONFLICT(nft_id) DO UPDATE SET likes = likes + 1, updated_at = excluded.updated_at
            ');
            $ins->execute([$nftId, $nowIso]);

            $ev = $pdo->prepare('INSERT INTO like_events (target_key, ip_hash, created_at) VALUES (?, ?, ?)');
            $ev->execute([$targetKey, $ipHash, $nowTs]);
        }

        $cur = $pdo->prepare('SELECT likes FROM nft_likes WHERE nft_id = ?');
        $cur->execute([$nftId]);
        $count = (int)$cur->fetchColumn();

        json_response(['ok' => true, 'nft_id' => $nftId, 'likes' => $count]);
    }

    if ($action === 'like_albur') {
        $alburId = (int)($body['albur_id'] ?? 0);
        if ($alburId <= 0) {
            json_response(['ok' => false, 'error' => 'ID de albur inválido'], 400);
        }

        $targetKey = 'albur:' . $alburId;
        $chk = $pdo->prepare('SELECT COUNT(*) FROM like_events WHERE target_key = ? AND ip_hash = ? AND created_at > ?');
        $chk->execute([$targetKey, $ipHash, $nowTs - 3]);
        if ((int)$chk->fetchColumn() === 0) {
            $upd = $pdo->prepare('UPDATE albur_wall SET aplausos = aplausos + 1 WHERE id = ?');
            $upd->execute([$alburId]);
            $ev = $pdo->prepare('INSERT INTO like_events (target_key, ip_hash, created_at) VALUES (?, ?, ?)');
            $ev->execute([$targetKey, $ipHash, $nowTs]);
        }

        $cur = $pdo->prepare('SELECT aplausos FROM albur_wall WHERE id = ?');
        $cur->execute([$alburId]);
        $aplausos = $cur->fetchColumn();
        if ($aplausos === false) {
            json_response(['ok' => false, 'error' => 'Albur no encontrado'], 404);
        }
        json_response(['ok' => true, 'albur_id' => $alburId, 'aplausos' => (int)$aplausos]);
    }

    json_response(['ok' => false, 'error' => 'Acción no soportada'], 400);
} catch (Throwable $e) {
    json_response(['ok' => false, 'error' => 'Database error'], 500);
}
