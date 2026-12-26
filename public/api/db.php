<?php
declare(strict_types=1);

/**
 * Shared SQLite connection, schema initialization, and helpers for kuchiuyas.com.
 */

function json_response(array $data, int $status = 200): never
{
    http_response_code($status);
    header('Content-Type: application/json; charset=utf-8');
    header('Cache-Control: no-store, no-cache, must-revalidate, max-age=0');
    header('X-Content-Type-Options: nosniff');
    echo json_encode($data, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
    exit;
}

function get_client_ip_hash(): string
{
    $ip = $_SERVER['HTTP_X_FORWARDED_FOR'] ?? $_SERVER['REMOTE_ADDR'] ?? '0.0.0.0';
    if (str_contains($ip, ',')) {
        $ip = trim(explode(',', $ip)[0]);
    }
    return hash('sha256', 'kuchiuyas_salt_2026_' . $ip);
}

function read_json_body(): array
{
    $raw = file_get_contents('php://input');
    if ($raw === false || trim($raw) === '') {
        return [];
    }
    $decoded = json_decode($raw, true);
    return is_array($decoded) ? $decoded : [];
}

function clean_text(string $val, int $maxLen = 200): string
{
    $val = strip_tags($val);
    $val = preg_replace('/\s+/u', ' ', trim($val)) ?? '';
    return mb_substr($val, 0, $maxLen, 'UTF-8');
}

function normalize_anagram_letters(string $text): string
{
    $text = mb_strtolower($text, 'UTF-8');
    $map = [
        'á' => 'a', 'à' => 'a', 'ä' => 'a', 'â' => 'a',
        'é' => 'e', 'è' => 'e', 'ë' => 'e', 'ê' => 'e',
        'í' => 'i', 'ì' => 'i', 'ï' => 'i', 'î' => 'i',
        'ó' => 'o', 'ò' => 'o', 'ö' => 'o', 'ô' => 'o',
        'ú' => 'u', 'ù' => 'u', 'ü' => 'u', 'û' => 'u',
    ];
    $text = strtr($text, $map);
    $text = preg_replace('/[^a-zñ]/u', '', $text) ?? '';
    $chars = preg_split('//u', $text, -1, PREG_SPLIT_NO_EMPTY);
    if (!is_array($chars) || count($chars) === 0) {
        return '';
    }
    sort($chars, SORT_STRING);
    return implode('', $chars);
}

function check_exact_anagram(string $a, string $b): bool
{
    $na = normalize_anagram_letters($a);
    $nb = normalize_anagram_letters($b);
    return $na !== '' && $na === $nb;
}

function get_db(): PDO
{
    static $pdo = null;
    if ($pdo instanceof PDO) {
        return $pdo;
    }

    $dataDir = dirname(__DIR__) . '/data';
    if (!is_dir($dataDir)) {
        mkdir($dataDir, 0755, true);
    }
    $dbPath = $dataDir . '/kuchiuyas.sqlite';

    $pdo = new PDO('sqlite:' . $dbPath, null, null, [
        PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
        PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
    ]);
    $pdo->exec('PRAGMA journal_mode = WAL;');
    $pdo->exec('PRAGMA busy_timeout = 5000;');

    $pdo->exec('
        CREATE TABLE IF NOT EXISTS nft_likes (
            nft_id TEXT PRIMARY KEY,
            likes INTEGER NOT NULL DEFAULT 0,
            updated_at TEXT NOT NULL
        );
    ');

    $pdo->exec('
        CREATE TABLE IF NOT EXISTS like_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            target_key TEXT NOT NULL,
            ip_hash TEXT NOT NULL,
            created_at INTEGER NOT NULL
        );
    ');

    $pdo->exec('
        CREATE TABLE IF NOT EXISTS albur_wall (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            author_alias TEXT NOT NULL,
            kuchiuya_name TEXT NOT NULL,
            race_group TEXT NOT NULL,
            sin_tag TEXT NOT NULL,
            anagram_source TEXT NOT NULL DEFAULT "",
            exact_anagram TEXT NOT NULL DEFAULT "",
            anagram_verified INTEGER NOT NULL DEFAULT 0,
            albur_text TEXT NOT NULL,
            aplausos INTEGER NOT NULL DEFAULT 1,
            ip_hash TEXT NOT NULL DEFAULT "",
            created_at TEXT NOT NULL
        );
    ');

    $pdo->exec('
        CREATE TABLE IF NOT EXISTS game_scores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_name TEXT NOT NULL,
            score INTEGER NOT NULL,
            streak INTEGER NOT NULL,
            mode TEXT NOT NULL DEFAULT "duelo-60s",
            created_at TEXT NOT NULL
        );
    ');

    $pdo->exec('
        CREATE TABLE IF NOT EXISTS dao_proposals (
            kip_code TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            chamber TEXT NOT NULL,
            summary TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT "borrador",
            votes_for INTEGER NOT NULL DEFAULT 0,
            votes_against INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL
        );
    ');

    $pdo->exec('
        CREATE TABLE IF NOT EXISTS dao_votes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kip_code TEXT NOT NULL,
            chamber TEXT NOT NULL,
            choice TEXT NOT NULL,
            ip_hash TEXT NOT NULL,
            created_at TEXT NOT NULL,
            UNIQUE(kip_code, ip_hash)
        );
    ');

    $pdo->exec('
        CREATE TABLE IF NOT EXISTS vip_music_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vip_alias TEXT NOT NULL,
            song_title TEXT NOT NULL,
            genre_route TEXT NOT NULL,
            style_prompt TEXT NOT NULL,
            lyrics_or_idea TEXT NOT NULL,
            suno_song_url TEXT NOT NULL DEFAULT "",
            status TEXT NOT NULL DEFAULT "pendiente",
            ip_hash TEXT NOT NULL DEFAULT "",
            created_at TEXT NOT NULL
        );
    ');

    seed_initial_data($pdo);
    return $pdo;
}

function seed_initial_data(PDO $pdo): void
{
    $countWall = (int)$pdo->query('SELECT COUNT(*) FROM albur_wall')->fetchColumn();
    if ($countWall === 0) {
        $seeds = [
            [
                'Dr. Aquiles Castro',
                'El Cronista del Hocico Barroco',
                'Kuchiuyas',
                'Virtud / Albur',
                'AQUILES CASTRO VERGARA',
                'AQUEL AVISO TRAGAR SECA',
                1,
                '«Te receto mi tratado en pura prosa: entre más me criticas el hocico, más largo te sale el sermón»',
                18,
            ],
            [
                'Jabancho Makongo',
                'King Tusk del Isiboro',
                'Jabanchos',
                'Ira',
                'MAKONGO KING TUSK',
                'TUSK MANGO KING OK',
                1,
                '«El colmillo de acero no se dobla ni en la selva ni en la plaza: primero mide el terreno y luego da el empujón»',
                14,
            ],
            [
                'Satoshi Porkamoto',
                'El Profeta del Bloque Porcino',
                'Kuchiuyas',
                'Virtud / Albur',
                'SATOSHI PORKAMOTO',
                'AMO PORTO KITOS HAS',
                1,
                '«Aquí nadie imprime billetes de papel mojado: cada moneda lleva sello criptográfico y el que la duda, que la toque»',
                21,
            ],
            [
                'Frida de Khando',
                'La Muralista del Albur Profético',
                'Kuchiuyas',
                'Ira',
                'FRIDA KAHLO CALDERON',
                'LA RICA FLOR DE KHANDO',
                1,
                '«Pinto pinceladas en lienzo bravo: si te asusta la espina, mejor no te acerques al maguey»',
                16,
            ],
            [
                'Kuchi-Lee',
                'El Dragón de Una Pulgada',
                'Pukakuchis',
                'Ira',
                'BRUCE LEE',
                'CELEBRE U',
                1,
                '«Fluye como el agua mansa, pero cuando te descuidas te clavo el golpe de una pulgada en el orgullo»',
                19,
            ],
        ];
        $stmt = $pdo->prepare('
            INSERT INTO albur_wall
            (author_alias, kuchiuya_name, race_group, sin_tag, anagram_source, exact_anagram, anagram_verified, albur_text, aplausos, ip_hash, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, "seed", ?)
        ');
        $now = gmdate('Y-m-d\TH:i:s\Z');
        foreach ($seeds as $s) {
            $stmt->execute([$s[0], $s[1], $s[2], $s[3], $s[4], $s[5], $s[6], $s[7], $s[8], $now]);
        }
    }

    $countLikes = (int)$pdo->query('SELECT COUNT(*) FROM nft_likes')->fetchColumn();
    if ($countLikes === 0) {
        $initial = [
            'KUCHIUYA-NFT-000' => 14,
            'KUCHIUYA-NFT-005' => 22,
            'KUCHIUYA-NFT-010' => 19,
            'KUCHIUYA-NFT-018' => 27,
            'KUCHIUYA-NFT-033' => 31,
            'KUCHIUYA-NFT-022' => 25,
            'KUCHIUYA-NFT-034' => 29,
            'KUCHIUYA-NFT-038' => 24,
        ];
        $stmt = $pdo->prepare('INSERT OR IGNORE INTO nft_likes (nft_id, likes, updated_at) VALUES (?, ?, ?)');
        $now = gmdate('Y-m-d\TH:i:s\Z');
        foreach ($initial as $id => $cnt) {
            $stmt->execute([$id, $cnt, $now]);
        }
    }

    $countDao = (int)$pdo->query('SELECT COUNT(*) FROM dao_proposals')->fetchColumn();
    if ($countDao === 0) {
        $daoSeeds = [
            [
                'KIP-001',
                'Puente Interactivo Flow EVM 747 / Cadence para 54 NFTs ARC-3',
                'Cámara Económica (Comunidad)',
                'Conectar la galería ARC-3 de Algorand con contratos ERC-721 / Cadence en Flow MainNet (Chain ID 747).',
                'debate',
                18,
                1,
            ],
            [
                'KIP-002',
                'Estreno Piloto 55 Min El Anestesiólogo & Admisión Serie III',
                'Cámara de Estirpes (Identidad)',
                'Aprobar la hoja de ruta audiovisual de 6 Mesas bajo MUSA (Sucre, Hacienda El Romeral, La Paz, Chapare, Beni) y votación comunitaria de la Serie III.',
                'votacion',
                24,
                0,
            ],
        ];
        $stmt = $pdo->prepare('
            INSERT OR IGNORE INTO dao_proposals
            (kip_code, title, chamber, summary, status, votes_for, votes_against, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ');
        $now = gmdate('Y-m-d\TH:i:s\Z');
        foreach ($daoSeeds as $p) {
            $stmt->execute([$p[0], $p[1], $p[2], $p[3], $p[4], $p[5], $p[6], $now]);
        }
    }
}
