<?php
declare(strict_types=1);

require_once __DIR__ . '/db.php';

if ($_SERVER['REQUEST_METHOD'] !== 'GET') {
    json_response(['ok' => false, 'error' => 'Method not allowed'], 405);
}

$dataDir = dirname(__DIR__) . '/data';
$cacheFile = $dataDir . '/chain_cache.json';
$forceRefresh = isset($_GET['refresh']) && $_GET['refresh'] === '1';
$now = time();

if (is_file($cacheFile)) {
    $cachedRaw = @file_get_contents($cacheFile);
    $cachedJson = $cachedRaw ? json_decode($cachedRaw, true) : null;
    if (is_array($cachedJson) && isset($cachedJson['timestamp'])) {
        $age = $now - (int)$cachedJson['timestamp'];
        if ((!$forceRefresh && $age < 300) || ($forceRefresh && $age < 30)) {
            $cachedJson['cached'] = true;
            json_response($cachedJson);
        }
    }
}

function http_post_json(string $url, array $payload, int $timeoutSec = 6): ?array
{
    $ch = curl_init($url);
    if ($ch === false) {
        return null;
    }
    curl_setopt_array($ch, [
        CURLOPT_RETURNTRANSFER => true,
        CURLOPT_POST => true,
        CURLOPT_HTTPHEADER => ['Content-Type: application/json'],
        CURLOPT_POSTFIELDS => json_encode($payload),
        CURLOPT_TIMEOUT => $timeoutSec,
        CURLOPT_CONNECTTIMEOUT => 4,
    ]);
    $resp = curl_exec($ch);
    $code = (int)curl_getinfo($ch, CURLINFO_HTTP_CODE);
    curl_close($ch);
    if ($resp === false || $code < 200 || $code >= 300) {
        return null;
    }
    $decoded = json_decode($resp, true);
    return is_array($decoded) ? $decoded : null;
}

function http_get_json(string $url, int $timeoutSec = 5): ?array
{
    $ch = curl_init($url);
    if ($ch === false) {
        return null;
    }
    curl_setopt_array($ch, [
        CURLOPT_RETURNTRANSFER => true,
        CURLOPT_HTTPHEADER => ['Accept: application/json'],
        CURLOPT_TIMEOUT => $timeoutSec,
        CURLOPT_CONNECTTIMEOUT => 3,
    ]);
    $resp = curl_exec($ch);
    $code = (int)curl_getinfo($ch, CURLINFO_HTTP_CODE);
    curl_close($ch);
    if ($resp === false || $code < 200 || $code >= 300) {
        return null;
    }
    $decoded = json_decode($resp, true);
    return is_array($decoded) ? $decoded : null;
}

function format_supply(float $val, int $maxDec = 2): string
{
    return number_format($val, $maxDec, '.', ',');
}

$tokens = [];

// 1. Solana Mainnet SPL / Token-2022 (single getMultipleAccounts call for all 6 mints)
$solanaMints = [
    'kuchiuyas-coin-solana' => 'J36yDUPw3VNU4bpZdYaQ19bHFur3TnxbbBQqoKxu57Cd',
    'bivoras-molin-solana' => 'GbSfQRUZJAN2FLi5vMVsPn8LyeJAV7dVMrvMSiuVd8wp',
    'vaser-solana' => 'FrsW6JC2Em2iEjNyKtEmFpw5jRdjcuZ1Gbx4kAK4xX1S',
    'vaser-lipo-solana' => 'CfgECJCqVyCe6d9XouaReA7c9nJ2oNeCGCAjN6Jn1AZh',
    'kuchicoin-solana' => '3JaHy92QMnXuaQ63toKjMQVnGFP1ttpYFBi2HfDtGEDd',
    'gs-solana' => 'A1keUDicm5qfjipjjwhabK5eQtvBKkcdWGvDXMqvbZ3w',
];

$solIds = array_keys($solanaMints);
$solAddrs = array_values($solanaMints);
$solRes = http_post_json('https://api.mainnet-beta.solana.com', [
    'jsonrpc' => '2.0',
    'id' => 1,
    'method' => 'getMultipleAccounts',
    'params' => [$solAddrs, ['encoding' => 'jsonParsed']],
]);

$solVals = $solRes['result']['value'] ?? null;
if (is_array($solVals)) {
    foreach ($solIds as $idx => $id) {
        $info = $solVals[$idx]['data']['parsed']['info'] ?? null;
        if (is_array($info) && isset($info['supply'], $info['decimals'])) {
            $dec = (int)$info['decimals'];
            $ui = (float)$info['supply'] / pow(10, $dec);
            $tokens[$id] = [
                'live' => true,
                'supply_formatted' => format_supply($ui, 2),
                'decimals' => $dec,
            ];
        }
    }
}

// 2. BNB Smart Chain BEP-20 Kuchicoin (0x21b227d8085B4522805b6A6Dc838e1A8206bAa91)
$bscRes = http_post_json('https://bsc-dataseed.binance.org/', [
    'jsonrpc' => '2.0',
    'id' => 1,
    'method' => 'eth_call',
    'params' => [
        ['to' => '0x21b227d8085B4522805b6A6Dc838e1A8206bAa91', 'data' => '0x18160ddd'],
        'latest',
    ],
]);
if (is_array($bscRes) && isset($bscRes['result']) && is_string($bscRes['result']) && str_starts_with($bscRes['result'], '0x')) {
    $hex = ltrim(substr($bscRes['result'], 2), '0');
    if ($hex !== '') {
        $decVal = hexdec($hex) / 1e18;
        $tokens['kuchicoin-bsc'] = [
            'live' => true,
            'supply_formatted' => format_supply($decVal, 0),
            'decimals' => 18,
        ];
    }
}

// 3. Algorand MainNet Indexer (PANAS ASA 2970786979)
$algoRes = http_get_json('https://mainnet-idx.algonode.cloud/v2/assets/2970786979');
$algoParams = $algoRes['asset']['params'] ?? null;
if (is_array($algoParams) && isset($algoParams['total'])) {
    $dec = (int)($algoParams['decimals'] ?? 0);
    $ui = (float)$algoParams['total'] / pow(10, $dec);
    $tokens['panas-algorand'] = [
        'live' => true,
        'supply_formatted' => format_supply($ui, $dec > 0 ? 2 : 0),
        'decimals' => $dec,
    ];
}

// Count NFDs + ARC-3 NFTs locally
$arc3Count = count(glob($dataDir . '/arc3/KUCHIUYA-NFT-*.json') ?: []);
$tokens['kuchiuyas-nfd-algorand'] = [
    'live' => true,
    'supply_formatted' => ($arc3Count ?: 72) . ' NFTs + 4 NFDs',
    'decimals' => 0,
];

// 4. Flow MainNet (Flow EVM Chain ID 747 + Flow Cadence REST Sealed Block)
$flowEvmRes = http_post_json('https://mainnet.evm.nodes.onflow.org', [
    'jsonrpc' => '2.0',
    'id' => 1,
    'method' => 'eth_blockNumber',
    'params' => [],
]);
$flowCadenceRes = http_get_json('https://rest-mainnet.onflow.org/v1/blocks?height=sealed');

$evmBlock = null;
if (is_array($flowEvmRes) && isset($flowEvmRes['result']) && is_string($flowEvmRes['result']) && str_starts_with($flowEvmRes['result'], '0x')) {
    $evmBlock = hexdec(substr($flowEvmRes['result'], 2));
}
$cadenceHeight = $flowCadenceRes[0]['header']['height'] ?? null;

if ($evmBlock !== null || $cadenceHeight !== null) {
    $parts = [];
    if ($evmBlock !== null) {
        $parts[] = 'EVM #' . number_format((float)$evmBlock, 0, '.', ',');
    }
    if ($cadenceHeight !== null) {
        $parts[] = 'Cadence #' . number_format((float)$cadenceHeight, 0, '.', ',');
    }
    $tokens['flow-mainnet'] = [
        'live' => true,
        'chain_id' => 747,
        'evm_block' => $evmBlock,
        'cadence_height' => $cadenceHeight,
        'supply_formatted' => implode(' · ', $parts),
        'decimals' => 18,
    ];
}

$payload = [
    'ok' => true,
    'timestamp' => $now,
    'checked_at' => gmdate('Y-m-d\TH:i:s\Z', $now),
    'cached' => false,
    'live_count' => count($tokens),
    'tokens' => $tokens,
];

@file_put_contents($cacheFile, json_encode($payload, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES));
json_response($payload);
