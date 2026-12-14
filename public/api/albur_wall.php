<?php
declare(strict_types=1);

require_once __DIR__ . '/db.php';

$method = $_SERVER['REQUEST_METHOD'] ?? 'GET';

try {
    $pdo = get_db();

    if ($method === 'GET') {
        $rows = $pdo->query('
            SELECT id, author_alias, kuchiuya_name, race_group, sin_tag,
                   anagram_source, exact_anagram, anagram_verified, albur_text, aplausos, created_at
            FROM albur_wall
            ORDER BY id DESC
            LIMIT 24
        ')->fetchAll();
        json_response(['ok' => true, 'wall' => $rows]);
    }

    if ($method === 'POST') {
        $body = read_json_body();
        $alias = clean_text((string)($body['author_alias'] ?? ''), 36);
        $kuchiuyaName = clean_text((string)($body['kuchiuya_name'] ?? ''), 60);
        $raceGroup = clean_text((string)($body['race_group'] ?? 'Kuchiuyas'), 36);
        $sinTag = clean_text((string)($body['sin_tag'] ?? 'Virtud / Albur'), 30);
        $anagramSource = clean_text((string)($body['anagram_source'] ?? ''), 60);
        $exactAnagram = clean_text((string)($body['exact_anagram'] ?? ''), 60);
        $alburText = clean_text((string)($body['albur_text'] ?? ''), 220);

        if (mb_strlen($alias, 'UTF-8') < 2 || mb_strlen($kuchiuyaName, 'UTF-8') < 2) {
            json_response(['ok' => false, 'error' => 'Escribe tu alias y el nombre de tu Kuchiuya (mín. 2 caracteres).'], 400);
        }
        if (mb_strlen($alburText, 'UTF-8') < 8) {
            json_response(['ok' => false, 'error' => 'El albur o verso debe tener al menos 8 caracteres.'], 400);
        }

        $ipHash = get_client_ip_hash();
        $chk = $pdo->prepare('SELECT COUNT(*) FROM albur_wall WHERE ip_hash = ? AND created_at > ?');
        $tenMinAgo = gmdate('Y-m-d\TH:i:s\Z', time() - 600);
        $chk->execute([$ipHash, $tenMinAgo]);
        if ((int)$chk->fetchColumn() >= 5) {
            json_response(['ok' => false, 'error' => 'Límite temporal alcanzado: espera unos minutos antes de publicar otro albur.'], 429);
        }

        $verified = 0;
        if ($anagramSource !== '' && $exactAnagram !== '') {
            $verified = check_exact_anagram($anagramSource, $exactAnagram) ? 1 : 0;
        }

        $nowIso = gmdate('Y-m-d\TH:i:s\Z');
        $stmt = $pdo->prepare('
            INSERT INTO albur_wall
            (author_alias, kuchiuya_name, race_group, sin_tag, anagram_source, exact_anagram, anagram_verified, albur_text, aplausos, ip_hash, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1, ?, ?)
        ');
        $stmt->execute([
            $alias,
            $kuchiuyaName,
            $raceGroup,
            $sinTag,
            $anagramSource,
            $exactAnagram,
            $verified,
            $alburText,
            $ipHash,
            $nowIso,
        ]);

        $id = (int)$pdo->lastInsertId();
        $entry = [
            'id' => $id,
            'author_alias' => $alias,
            'kuchiuya_name' => $kuchiuyaName,
            'race_group' => $raceGroup,
            'sin_tag' => $sinTag,
            'anagram_source' => $anagramSource,
            'exact_anagram' => $exactAnagram,
            'anagram_verified' => $verified,
            'albur_text' => $alburText,
            'aplausos' => 1,
            'created_at' => $nowIso,
        ];

        json_response(['ok' => true, 'entry' => $entry], 201);
    }

    json_response(['ok' => false, 'error' => 'Method not allowed'], 405);
} catch (Throwable $e) {
    json_response(['ok' => false, 'error' => 'Database error'], 500);
}
