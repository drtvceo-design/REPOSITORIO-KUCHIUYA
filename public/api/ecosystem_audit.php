<?php
declare(strict_types=1);

require_once __DIR__ . '/db.php';

if ($_SERVER['REQUEST_METHOD'] !== 'GET') {
    json_response(['ok' => false, 'error' => 'Method not allowed'], 405);
}

$publicDir = dirname(__DIR__);
$dataDir = $publicDir . '/data';
$cacheFile = $dataDir . '/ecosystem_cache.json';
$forceRefresh = isset($_GET['refresh']) && $_GET['refresh'] === '1';
$now = time();

if (is_file($cacheFile)) {
    $cachedRaw = @file_get_contents($cacheFile);
    $cachedJson = $cachedRaw ? json_decode($cachedRaw, true) : null;
    if (is_array($cachedJson) && isset($cachedJson['timestamp'])) {
        $age = $now - (int)$cachedJson['timestamp'];
        if ((!$forceRefresh && $age < 600) || ($forceRefresh && $age < 60)) {
            $cachedJson['cached'] = true;
            json_response($cachedJson);
        }
    }
}

$targets = [
    ['id' => 'kuchiuyas', 'name' => 'kuchiuyas.com', 'url' => 'https://kuchiuyas.com/'],
    ['id' => 'porno-kuchiuyas', 'name' => 'porno.kuchiuyas.com', 'url' => 'https://porno.kuchiuyas.com/'],
    ['id' => 'civitai-kuchiuyas', 'name' => 'civitai.kuchiuyas.com', 'url' => 'https://civitai.kuchiuyas.com/'],
    ['id' => 'karapanza', 'name' => 'karapanza.in', 'url' => 'https://karapanza.in/'],
    ['id' => 'boliviachic', 'name' => 'boliviachic.com', 'url' => 'https://boliviachic.com/'],
    ['id' => 'panacea', 'name' => 'panacea-icono.org', 'url' => 'https://www.panacea-icono.org/'],
    ['id' => 'apple-war', 'name' => 'apple-war.com', 'url' => 'https://www.apple-war.com/'],
    ['id' => 'universolife', 'name' => 'info.universolife.com', 'url' => 'https://info.universolife.com/'],
    ['id' => 'drtapia', 'name' => 'drtapiavargas.com', 'url' => 'https://drtapiavargas.com/'],
    ['id' => 'token-drtapia', 'name' => 'token.drtapiavargas.com', 'url' => 'https://token.drtapiavargas.com/'],
];

$nodes = [];
$onlineCount = 0;
$sslValidCount = 0;

foreach ($targets as $t) {
    $ch = curl_init($t['url']);
    $httpCode = 0;
    $sslOk = false;
    $latencyMs = 0;
    if ($ch !== false) {
        curl_setopt_array($ch, [
            CURLOPT_NOBODY => true,
            CURLOPT_RETURNTRANSFER => true,
            CURLOPT_FOLLOWLOCATION => true,
            CURLOPT_MAXREDIRS => 3,
            CURLOPT_TIMEOUT => 3,
            CURLOPT_CONNECTTIMEOUT => 2,
            CURLOPT_SSL_VERIFYPEER => true,
            CURLOPT_SSL_VERIFYHOST => 2,
        ]);
        $t0 = microtime(true);
        curl_exec($ch);
        $latencyMs = (int)round((microtime(true) - $t0) * 1000);
        $httpCode = (int)curl_getinfo($ch, CURLINFO_HTTP_CODE);
        $sslVerify = (int)curl_getinfo($ch, CURLINFO_SSL_VERIFYRESULT);
        $errno = curl_errno($ch);
        $ch = null;
        $sslOk = ($errno === 0 && $sslVerify === 0 && $httpCode > 0);
    }

    $healthy = ($httpCode >= 200 && $httpCode < 400 && $sslOk);
    if ($healthy) {
        $onlineCount++;
    }
    if ($sslOk) {
        $sslValidCount++;
    }
    $nodes[] = [
        'id' => $t['id'],
        'name' => $t['name'],
        'url' => $t['url'],
        'http_code' => $httpCode,
        'ssl_valid' => $sslOk,
        'healthy' => $healthy,
        'latency_ms' => $latencyMs,
    ];
}

$arc3Count = count(glob($dataDir . '/arc3/KUCHIUYA-NFT-*.json') ?: []);
$payload = [
    'ok' => true,
    'timestamp' => $now,
    'checked_at' => gmdate('Y-m-d\TH:i:s\Z', $now),
    'cached' => false,
    'total_domains' => count($nodes),
    'online_count' => $onlineCount,
    'ssl_valid_count' => $sslValidCount,
    'standards' => [
        'security_txt' => is_file($publicDir . '/.well-known/security.txt'),
        'accreditation_manifest' => is_file($publicDir . '/.well-known/ecosystem-accreditation.json'),
        'whitepaper_html' => is_file($publicDir . '/whitepaper.html'),
        'arc3_nfts_count' => $arc3Count,
    ],
    'nodes' => $nodes,
];

@file_put_contents($cacheFile, json_encode($payload, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES));
json_response($payload);
