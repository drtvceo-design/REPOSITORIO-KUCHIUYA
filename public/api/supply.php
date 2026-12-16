<?php
declare(strict_types=1);

require_once __DIR__ . '/db.php';

header('Access-Control-Allow-Origin: *');
header('X-Content-Type-Options: nosniff');

if ($_SERVER['REQUEST_METHOD'] !== 'GET') {
    json_response(['ok' => false, 'error' => 'Method not allowed'], 405);
}

$dataDir = dirname(__DIR__) . '/data';
$multichainPath = $dataDir . '/multichain.json';
$cachePath = $dataDir . '/chain_cache.json';
$nftsPath = $dataDir . '/nfts.json';

$multichainRaw = is_file($multichainPath) ? @file_get_contents($multichainPath) : false;
$multichain = $multichainRaw ? json_decode($multichainRaw, true) : [];
if (!is_array($multichain)) {
    $multichain = [];
}

$cacheRaw = is_file($cachePath) ? @file_get_contents($cachePath) : false;
$cache = $cacheRaw ? json_decode($cacheRaw, true) : [];
$cacheTokens = is_array($cache['tokens'] ?? null) ? $cache['tokens'] : [];

$nftsRaw = is_file($nftsPath) ? @file_get_contents($nftsPath) : false;
$nfts = $nftsRaw ? json_decode($nftsRaw, true) : [];
$nftCount = is_array($nfts) ? count($nfts) : 54;

function normalize_supply_number(string $raw): string
{
    $clean = str_replace([',', ' '], '', trim($raw));
    if (!preg_match('/^\d+(\.\d+)?$/', $clean)) {
        return '';
    }
    if (str_contains($clean, '.')) {
        $clean = rtrim(rtrim($clean, '0'), '.');
    }
    return $clean;
}

$aliasToId = [
    'panas' => 'panas-algorand',
    'panas-algorand' => 'panas-algorand',
    'kuchi' => 'kuchicoin-bsc',
    'kuchicoin-bsc' => 'kuchicoin-bsc',
    'kuchicoin' => 'kuchiuyas-coin-solana',
    'kuchiuyas-coin-solana' => 'kuchiuyas-coin-solana',
    'bivoras' => 'bivoras-molin-solana',
    'bivoras-molin-solana' => 'bivoras-molin-solana',
    'vaser' => 'vaser-solana',
    'vaser-solana' => 'vaser-solana',
    'lipo' => 'vaser-lipo-solana',
    'vaser-lipo-solana' => 'vaser-lipo-solana',
    'chave' => 'kuchicoin-solana',
    'kuchicoin-solana' => 'kuchicoin-solana',
    'gs' => 'gs-solana',
    'gs-solana' => 'gs-solana',
];

$aliasById = [
    'panas-algorand' => 'panas',
    'kuchicoin-bsc' => 'kuchi',
    'kuchiuyas-coin-solana' => 'kuchicoin',
    'bivoras-molin-solana' => 'bivoras',
    'vaser-solana' => 'vaser',
    'vaser-lipo-solana' => 'lipo',
    'kuchicoin-solana' => 'chave',
    'gs-solana' => 'gs',
];

$entriesById = [];
$tokensList = [];

foreach ($multichain as $item) {
    $id = (string)($item['id'] ?? '');
    if (!isset($aliasById[$id])) {
        continue;
    }

    $liveFormatted = (string)($cacheTokens[$id]['supply_formatted'] ?? '');
    $fallbackFormatted = (string)($item['verified_supply'] ?? '');
    $numericStr = normalize_supply_number($liveFormatted);
    $source = 'onchain_cache';
    if ($numericStr === '') {
        $numericStr = normalize_supply_number($fallbackFormatted);
        $source = 'verified_registry';
    }
    if ($numericStr === '') {
        continue;
    }

    $decimals = (int)($cacheTokens[$id]['decimals'] ?? ($item['decimals'] ?? 0));
    $entry = [
        'id' => $id,
        'alias' => $aliasById[$id],
        'chain' => (string)($item['chain'] ?? ''),
        'standard' => (string)($item['standard'] ?? ''),
        'name' => (string)($item['name'] ?? ''),
        'symbol' => (string)($item['symbol'] ?? ''),
        'address' => (string)($item['address'] ?? ''),
        'decimals' => $decimals,
        'total_supply' => $numericStr,
        'circulating_supply' => $numericStr,
        'max_supply' => $numericStr,
        'source' => $source,
        'explorer_url' => (string)($item['explorer_url'] ?? ''),
        'dex_url' => (string)($item['dex_url'] ?? ''),
    ];
    $entriesById[$id] = $entry;
    $tokensList[] = $entry;
}

$tokenParam = strtolower(trim((string)($_GET['token'] ?? '')));
$queryField = strtolower(trim((string)($_GET['q'] ?? '')));

if ($tokenParam !== '') {
    $targetId = $aliasToId[$tokenParam] ?? '';
    if ($targetId === '' || !isset($entriesById[$targetId])) {
        json_response([
            'ok' => false,
            'error' => 'Token alias no encontrado',
            'available_aliases' => array_values($aliasById),
        ], 404);
    }

    $tok = $entriesById[$targetId];
    if ($queryField !== '') {
        $fieldMap = [
            'total' => 'total_supply',
            'total_supply' => 'total_supply',
            'circulating' => 'circulating_supply',
            'circulating_supply' => 'circulating_supply',
            'max' => 'max_supply',
            'max_supply' => 'max_supply',
        ];
        if (!isset($fieldMap[$queryField])) {
            json_response([
                'ok' => false,
                'error' => 'Parámetro q inválido (use total, circulating o max)',
            ], 400);
        }
        $key = $fieldMap[$queryField];
        header('Content-Type: text/plain; charset=utf-8');
        header('Cache-Control: public, max-age=300');
        echo $tok[$key];
        exit;
    }

    json_response([
        'ok' => true,
        'updated_at' => (string)($cache['checked_at'] ?? gmdate('Y-m-d\TH:i:s\Z')),
        'token' => $tok,
    ]);
}

json_response([
    'ok' => true,
    'project' => 'Los Kuchiuyas · Ariplanteater',
    'nft_collection_count' => $nftCount,
    'updated_at' => (string)($cache['checked_at'] ?? gmdate('Y-m-d\TH:i:s\Z')),
    'plain_text_examples' => [
        'https://kuchiuyas.com/api/supply.php?token=panas&q=total',
        'https://kuchiuyas.com/api/supply.php?token=panas&q=circulating',
        'https://kuchiuyas.com/api/supply.php?token=kuchicoin-bsc&q=total',
        'https://kuchiuyas.com/api/supply.php?token=kuchicoin&q=total',
    ],
    'tokens' => $tokensList,
]);
