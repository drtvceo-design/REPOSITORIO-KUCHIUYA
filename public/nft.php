<?php
declare(strict_types=1);

$rawId = strtoupper(trim((string)($_GET['id'] ?? '')));
$nftsPath = __DIR__ . '/data/nfts.json';
$nftsRaw = is_file($nftsPath) ? @file_get_contents($nftsPath) : false;
$nfts = $nftsRaw ? json_decode($nftsRaw, true) : [];
if (!is_array($nfts)) {
    $nfts = [];
}

$foundIdx = -1;
if (preg_match('/^KUCHIUYA-NFT-\d{3}$/', $rawId)) {
    foreach ($nfts as $i => $item) {
        if (($item['nft_id'] ?? '') === $rawId) {
            $foundIdx = $i;
            break;
        }
    }
}

function h(string $val): string
{
    return htmlspecialchars($val, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}

if ($foundIdx < 0) {
    http_response_code(404);
    header('Content-Type: text/html; charset=utf-8');
    header('X-Robots-Tag: noindex, follow');
    ?><!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Pieza NFT no encontrada · Los Kuchiuyas</title>
  <link rel="stylesheet" href="/assets/css/styles.css?v=20261216v4" />
</head>
<body>
  <main class="section">
    <div class="container">
      <div class="card-glass" style="padding:2rem;text-align:center;max-width:640px;margin:4rem auto;">
        <span class="section-kicker">LOS KUCHIUYAS · ARIPLANTEATER</span>
        <h1>Pieza NFT no encontrada (404)</h1>
        <p style="color:var(--muted);">El identificador solicitado no corresponde a ninguna de las 54 piezas verificadas de la Serie I &amp; II.</p>
        <div style="margin-top:1.5rem;">
          <a class="btn btn-gold" href="https://kuchiuyas.com/#galeria">Volver a la Galería (54)</a>
        </div>
      </div>
    </div>
  </main>
</body>
</html>
<?php
    exit;
}

$nft = $nfts[$foundIdx];
$prevNft = $nfts[($foundIdx - 1 + count($nfts)) % count($nfts)];
$nextNft = $nfts[($foundIdx + 1) % count($nfts)];

$nftId = (string)$nft['nft_id'];
$name = (string)($nft['kuchiuya_name'] ?? $nftId);
$clan = (string)($nft['race_clan'] ?? 'Ariplanteater');
$raceGroup = (string)($nft['race_group'] ?? 'Kuchiuyas');
$sinArchetype = (string)($nft['sin_archetype'] ?? '');
$sinTag = (string)($nft['sin_tag'] ?? '');
$anaSrc = (string)($nft['anagram_source'] ?? '');
$anaDst = (string)($nft['exact_anagram'] ?? '');
$anaMathOk = !empty($nft['anagram_verified_math']);
$albur = (string)($nft['albur'] ?? '');
$psychology = (string)($nft['psychology'] ?? '');
$philosophy = (string)($nft['philosophy'] ?? '');
$rarity = (string)($nft['rarity_tier'] ?? 'Estirpe ARC-3');
$imageRel = (string)($nft['image_url'] ?? '/media/nfts/KUCHIUYA-NFT-022.webp');
$videoRel = (string)($nft['video_url'] ?? '');
$voiceRel = (string)($nft['voice_url'] ?? '');

$canonicalUrl = 'https://kuchiuyas.com/nft/' . $nftId;
$imageAbs = 'https://kuchiuyas.com' . $imageRel;
$hasVideo = $videoRel !== '' && is_file(__DIR__ . $videoRel);
$hasVoice = $voiceRel !== '' && is_file(__DIR__ . $voiceRel);

$pageTitle = $name . ' (' . $nftId . ') · Los Kuchiuyas ARC-3';
$metaDescRaw = $raceGroup . ' · ' . $sinArchetype . '. Anagrama: ' . $anaSrc . ' ⇄ ' . $anaDst . '. ' . $albur;
$metaDesc = mb_substr(preg_replace('/\s+/u', ' ', trim($metaDescRaw)) ?? '', 0, 158, 'UTF-8');

$jsonLd = [
    '@context' => 'https://schema.org',
    '@graph' => [
        [
            '@type' => 'VisualArtwork',
            '@id' => $canonicalUrl . '#artwork',
            'name' => $name,
            'alternateName' => $nftId,
            'identifier' => $nftId,
            'url' => $canonicalUrl,
            'image' => $imageAbs,
            'artform' => 'Digital Collectible NFT (Algorand ARC-3 & Flow Bridge)',
            'artMedium' => 'Digital WebP · 1080p MP4 · Neuronal Audio',
            'description' => $philosophy !== '' ? $philosophy : $metaDesc,
            'creator' => [
                '@type' => 'Organization',
                'name' => 'Los Kuchiuyas · Ariplanteater',
                'url' => 'https://kuchiuyas.com/',
            ],
            'isPartOf' => [
                '@type' => 'CollectionPage',
                'name' => 'Colección Oficial Los Kuchiuyas (54 NFTs)',
                'url' => 'https://kuchiuyas.com/#galeria',
            ],
            'keywords' => implode(', ', array_filter([$nftId, $name, $raceGroup, $sinTag, 'ARC-3', 'Ariplanteater', 'Los Kuchiuyas'])),
        ],
        [
            '@type' => 'BreadcrumbList',
            'itemListElement' => [
                [
                    '@type' => 'ListItem',
                    'position' => 1,
                    'name' => 'Inicio',
                    'item' => 'https://kuchiuyas.com/',
                ],
                [
                    '@type' => 'ListItem',
                    'position' => 2,
                    'name' => 'Galería (54 NFTs)',
                    'item' => 'https://kuchiuyas.com/#galeria',
                ],
                [
                    '@type' => 'ListItem',
                    'position' => 3,
                    'name' => $nftId,
                    'item' => $canonicalUrl,
                ],
            ],
        ],
    ],
];

header('Content-Type: text/html; charset=utf-8');
header('X-Content-Type-Options: nosniff');
?><!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title><?= h($pageTitle) ?></title>
  <meta name="description" content="<?= h($metaDesc) ?>" />
  <link rel="canonical" href="<?= h($canonicalUrl) ?>" />
  <meta property="og:site_name" content="Los Kuchiuyas · Ariplanteater" />
  <meta property="og:title" content="<?= h($pageTitle) ?>" />
  <meta property="og:description" content="<?= h($metaDesc) ?>" />
  <meta property="og:type" content="article" />
  <meta property="og:url" content="<?= h($canonicalUrl) ?>" />
  <meta property="og:image" content="<?= h($imageAbs) ?>" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="<?= h($pageTitle) ?>" />
  <meta name="twitter:description" content="<?= h($metaDesc) ?>" />
  <meta name="twitter:image" content="<?= h($imageAbs) ?>" />
  <link rel="icon" href="/favicon.ico" sizes="any" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Cinzel+Decorative:wght@700;900&family=Fraunces:ital,opsz,wght@0,9..144,500;0,9..144,700;1,9..144,500&family=JetBrains+Mono:wght@400;600;700&family=Space+Grotesk:wght@400;500;600;700&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="/assets/css/styles.css?v=20261216v4" />
  <script type="application/ld+json"><?= json_encode($jsonLd, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_HEX_TAG | JSON_HEX_AMP | JSON_HEX_APOS | JSON_HEX_QUOT) ?></script>
</head>
<body>
  <div class="bg-ambient" aria-hidden="true">
    <div class="orb orb-gold"></div>
    <div class="orb orb-crimson"></div>
    <div class="orb orb-jade"></div>
    <div class="grain-overlay"></div>
  </div>

  <header class="site-header">
    <div class="container nav-inner">
      <a href="/" class="brand">
        <span class="brand-text">
          <strong>LOS KUCHIUYAS</strong>
          <small>FICHA SEO · <?= h($nftId) ?></small>
        </span>
      </a>
      <nav class="main-nav" aria-label="Navegación ficha NFT">
        <a href="/#galeria">Galería (54)</a>
        <a href="/#descubre-tu-kuchiuya">Descubre tu Kuchiuya</a>
        <a href="/whitepaper.html">White Paper v2.0</a>
        <a href="/api/supply.php">Supply API</a>
      </nav>
      <div class="nav-actions">
        <a class="btn btn-sm btn-gold" href="/#nft-<?= h($nftId) ?>">Abrir en Galería Interactivo</a>
      </div>
    </div>
  </header>

  <main class="section">
    <div class="container">
      <nav aria-label="Ruta de navegación" class="nft-breadcrumb">
        <a href="/">Inicio</a>
        <span>/</span>
        <a href="/#galeria">Galería (54)</a>
        <span>/</span>
        <strong><?= h($nftId) ?></strong>
      </nav>

      <article class="card-glass nft-ssr-card">
        <div class="nft-ssr-grid">
          <div class="nft-ssr-media">
            <img src="<?= h($imageRel) ?>" alt="<?= h($name . ' — ' . $nftId) ?>" width="720" height="720" />
            <?php if ($hasVideo): ?>
              <div class="nft-ssr-media-block">
                <h3>🎬 Escena Cinematográfica 1080p</h3>
                <video controls playsinline preload="metadata" poster="<?= h($imageRel) ?>" src="<?= h($videoRel) ?>"></video>
              </div>
            <?php endif; ?>
            <?php if ($hasVoice): ?>
              <div class="nft-ssr-media-block">
                <h3>🎙️ Voz Neuronal del Personaje</h3>
                <audio controls preload="metadata" src="<?= h($voiceRel) ?>" style="width:100%;"></audio>
              </div>
            <?php endif; ?>
          </div>

          <div class="nft-ssr-info">
            <div class="modal-badges">
              <span class="badge-nft"><?= h($nftId) ?></span>
              <span class="badge-race"><?= h($raceGroup) ?></span>
              <?php if ($sinTag !== ''): ?><span class="badge-sin"><?= h($sinTag) ?></span><?php endif; ?>
              <span class="mono-badge"><?= h($rarity) ?></span>
            </div>

            <h1 class="nft-ssr-title"><?= h($name) ?></h1>
            <p class="modal-ref"><?= h($clan) ?> · <?= h($sinArchetype) ?></p>

            <?php if ($albur !== ''): ?>
              <blockquote class="modal-albur"><?= h($albur) ?></blockquote>
            <?php endif; ?>

            <div class="modal-anagram-box">
              <div class="ana-header">
                <span>Anagrama Matemático &amp; Caricatura Amigable</span>
                <span class="ana-badge-ok"><?= $anaMathOk ? '✓ Igualdad exacta' : 'Simetría poética' ?></span>
              </div>
              <p class="nft-ssr-ana-line"><strong><?= h($anaSrc) ?></strong> ⇄ <strong><?= h($anaDst) ?></strong></p>
            </div>

            <?php if ($psychology !== ''): ?>
              <div class="lore-block">
                <h2>Psicología · Pirámide del Placer</h2>
                <p><?= h($psychology) ?></p>
              </div>
            <?php endif; ?>

            <?php if ($philosophy !== ''): ?>
              <div class="lore-block">
                <h2>Filosofía en Ariplanteater</h2>
                <p><?= h($philosophy) ?></p>
              </div>
            <?php endif; ?>

            <div class="lore-block">
              <h2>Principio Fundacional (Minipig → Kuchiuya)</h2>
              <p>«Naces minipig, cerdito adorable, y el tiempo delata lo Kuchiuya que eres y lo que dejas mostrar: tu pecado delata tu rostro y revela tu esencia. Tener un avatar Kuchiuya es una caricatura amigable sin ofensa basada en anagrama, albur fino y rasgo de personalidad.»</p>
            </div>

            <div class="nft-ssr-actions">
              <a class="btn btn-gold" href="/api/arc3.php?id=<?= h(rawurlencode($nftId)) ?>&amp;download=1">⬇ Descargar ARC-3 JSON</a>
              <a class="btn btn-jade" href="/#descubre-tu-kuchiuya">🐷 Descubre tu Kuchiuya</a>
              <a class="btn btn-outline" href="/#galeria">← Ver los 54 NFTs</a>
            </div>
          </div>
        </div>

        <div class="nft-ssr-pager">
          <a class="btn btn-sm btn-outline" href="/nft/<?= h((string)$prevNft['nft_id']) ?>">← <?= h((string)$prevNft['nft_id']) ?> · <?= h((string)$prevNft['kuchiuya_name']) ?></a>
          <a class="btn btn-sm btn-outline" href="/nft/<?= h((string)$nextNft['nft_id']) ?>"><?= h((string)$nextNft['nft_id']) ?> · <?= h((string)$nextNft['kuchiuya_name']) ?> →</a>
        </div>
      </article>
    </div>
  </main>
</body>
</html>
