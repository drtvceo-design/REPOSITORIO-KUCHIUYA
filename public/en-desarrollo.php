<?php
declare(strict_types=1);

function h(string $val): string
{
    return htmlspecialchars($val, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}

$modules = [
    'musica' => [
        'badge' => 'KuchiMúsica · Suno AI & Flow Music',
        'title' => 'KuchiMúsica · Estudio Sonoro en Desarrollo',
        'subtitle' => 'Discografía experimental Suno AI, pistas Flow Music (Lyria) y stems oficiales de Ariplanteater.',
        'image' => '/media/nfts/KUCHIUYA-NFT-001.webp',
        'quote' => '«Cada ritmo revela la cadencia del hocico: Fandango Porcino a 140 BPM y Somos Cerdos del Corral.»',
        'desc' => 'Estamos construyendo el portal independiente de KuchiMúsica para escuchar las más de 38 pistas y stems centralizados en la bóveda sonora. Mientras tanto, ya puedes reproducir nuestras piezas estelares aquí mismo o en la fonoteca completa de kuchiuyas.com.',
        'audio' => [
            ['label' => '🎵 Himno · Somos Cerdos, Sí, Pero No del Corral (118 BPM)', 'src' => '/media/audio/himno-somos-cerdos.mp3'],
            ['label' => '🔥 Fandango Porcino · Spanish Dance (140 BPM)', 'src' => '/media/audio/spanish-dance-kuchiuya.mp3'],
            ['label' => '🎻 El Anestesiólogo · Tema Cinematográfico Limpio (85.5 BPM)', 'src' => '/media/audio/el-anestesiologo-tema-cinematico.mp3'],
            ['label' => '🎬 El Anestesiólogo · El Colla que Doblegó al Beni (7:10)', 'src' => '/media/audio/el-anestesiologo-chelo-vargo.mp3'],
        ],
        'links' => [
            ['label' => '🎧 Ir a Fonoteca Completa en kuchiuyas.com', 'href' => 'https://kuchiuyas.com/#ocio', 'cls' => 'btn btn-gold'],
            ['label' => '🎨 Explorar Galería (54 NFTs)', 'href' => 'https://kuchiuyas.com/#galeria', 'cls' => 'btn btn-jade'],
            ['label' => '← Volver al Inicio', 'href' => 'https://kuchiuyas.com/', 'cls' => 'btn btn-outline'],
        ],
    ],
    'kuchitv' => [
        'badge' => 'Kuchi TV · Enero 2027',
        'title' => 'Kuchi TV · Canal Satírico en Desarrollo',
        'subtitle' => 'Investigación satírica, sátira picaresca no explícita y cápsulas cinematográficas 16:9 y 9:16.',
        'image' => '/media/nfts/KUCHIUYA-NFT-035.webp',
        'quote' => '«Naces minipig, cerdito adorable, y el tiempo delata lo Kuchiuya que eres y lo que dejas mostrar.»',
        'desc' => 'Preparamos el hub exclusivo de Kuchi TV junto al Dr. Agapito Vélez Ovando, el Gral. Aquiles Baeza Parada y el Dr. Aquiles Castro Vergara. Ya puedes ver los primeros estrenos en la cinemateca y en nuestros canales oficiales.',
        'audio' => [],
        'links' => [
            ['label' => '🎬 Cinemateca en kuchiuyas.com', 'href' => 'https://kuchiuyas.com/#ocio', 'cls' => 'btn btn-gold'],
            ['label' => '📘 Facebook Kuchi TV (@kuchiuya)', 'href' => 'https://www.facebook.com/kuchiuya/', 'cls' => 'btn btn-jade'],
            ['label' => '▶ YouTube @KUCHIUYA', 'href' => 'https://www.youtube.com/@KUCHIUYA', 'cls' => 'btn btn-outline'],
        ],
    ],
    'dao' => [
        'badge' => 'DAO Ariplanteater · Gobernanza',
        'title' => 'DAO Ariplanteater · Portal en Desarrollo',
        'subtitle' => 'Cámaras de votación comunitaria, tesorería transparente y trazabilidad multi-chain.',
        'image' => '/media/nfts/KUCHIUYA-NFT-038.webp',
        'quote' => '«Código abierto, contratos verificables y cero papel mojado.»',
        'desc' => 'El tablero autónomo de votaciones DAO está en fase de integración final. Ya puedes consultar el White Paper v2.0, la hoja de ruta 2025–2027 y los contratos auditados en vivo.',
        'audio' => [],
        'links' => [
            ['label' => '🏛 Gobernanza & Roadmap en kuchiuyas.com', 'href' => 'https://kuchiuyas.com/#gobernanza', 'cls' => 'btn btn-gold'],
            ['label' => '📄 Leer White Paper v2.0', 'href' => 'https://kuchiuyas.com/whitepaper.html', 'cls' => 'btn btn-jade'],
            ['label' => '← Volver al Inicio', 'href' => 'https://kuchiuyas.com/', 'cls' => 'btn btn-outline'],
        ],
    ],
    'tienda' => [
        'badge' => 'KuchiMarket · ARC-3 & Coleccionables',
        'title' => 'KuchiMarket · Marketplace en Desarrollo',
        'subtitle' => 'Intercambio directo de las 54 piezas ARC-3, tokens comunitarios y ediciones físicas coleccionables.',
        'image' => '/media/nfts/KUCHIUYA-NFT-022.webp',
        'quote' => '«Arte, humor fino y propiedad verificable en Algorand, Solana, BNB Chain y Flow EVM 747.»',
        'desc' => 'Estamos conectando la vitrina dedicada de KuchiMarket. Mientras concluye la integración, puedes inspeccionar los 54 NFTs con sus metadatos ARC-3 y visitar nuestras tiendas activas del ecosistema.',
        'audio' => [],
        'links' => [
            ['label' => '🖼️ Explorar los 54 NFTs', 'href' => 'https://kuchiuyas.com/#galeria', 'cls' => 'btn btn-gold'],
            ['label' => '🛍️ Karapanza E-Commerce', 'href' => 'https://karapanza.in/', 'cls' => 'btn btn-jade'],
            ['label' => '🦙 Shop Bolivia Chic', 'href' => 'https://shop.boliviachic.com/', 'cls' => 'btn btn-outline'],
        ],
    ],
    'juegos' => [
        'badge' => 'KuchiGames · Ingenio & Albur',
        'title' => 'KuchiGames · Arena Interactiva en Desarrollo',
        'subtitle' => 'Duelos de anagramas matemáticos, laboratorio de albur mexicano fino y ranking en vivo.',
        'image' => '/media/nfts/KUCHIUYA-NFT-005.webp',
        'quote' => '«Tener un avatar Kuchiuya es una caricatura simpática sin ofensa: anagrama exacto, albur ingenioso y esencia.»',
        'desc' => 'La arena dedicada de minijuegos KuchiGames está en construcción. Puedes jugar ahora mismo el Duelo Relámpago de 60 segundos y probar el generador Descubre tu Kuchiuya en el portal principal.',
        'audio' => [],
        'links' => [
            ['label' => '🎮 Jugar Duelo 60s', 'href' => 'https://kuchiuyas.com/#duelo', 'cls' => 'btn btn-gold'],
            ['label' => '🐷 Descubre tu Kuchiuya', 'href' => 'https://kuchiuyas.com/#descubre-tu-kuchiuya', 'cls' => 'btn btn-jade'],
            ['label' => '← Volver al Inicio', 'href' => 'https://kuchiuyas.com/', 'cls' => 'btn btn-outline'],
        ],
    ],
    'pelicula' => [
        'badge' => 'Serie-Película Piloto 55 Min · Estudio MUSA',
        'title' => 'El Anestesiólogo: El Colla que Doblegó al Beni',
        'subtitle' => 'Saga Ariplantéater en Sudachonia (1932–2020) · Música en La menor (85.5 BPM) y 9 secuencias aéreas tipo dron.',
        'image' => '/media/nfts/KUCHIUYA-NFT-033.webp',
        'quote' => '«Donde termina el juramento hipocrático empieza el instinto animal: Sucre, El Romeral, La Paz, El Chapare y el Beni.»',
        'desc' => 'Producción cinematográfica bajo las 6 Mesas de MUSA con 100% ficción Kuchiuya/Jabancho: Dr. Chelo Vargo (KUCHIUYA-NFT-033), Diego Cruz (KUCHIUYA-NFT-053) y la prole de 8 hijos en Mocoví.',
        'audio' => [
            ['label' => '🎻 Obertura · Tema Cinematográfico Limpio (85.5 BPM)', 'src' => '/media/audio/el-anestesiologo-tema-cinematico.mp3'],
            ['label' => '🎬 Relato Completo · El Colla que Doblegó al Beni', 'src' => '/media/audio/el-anestesiologo-chelo-vargo.mp3'],
        ],
        'links' => [
            ['label' => '▶ YouTube @KUCHIUYA', 'href' => 'https://www.youtube.com/@KUCHIUYA', 'cls' => 'btn btn-gold'],
            ['label' => '📄 White Paper & Roadmap', 'href' => 'https://kuchiuyas.com/whitepaper.html', 'cls' => 'btn btn-jade'],
            ['label' => '🖼️ Ver Dr. Chelo Vargo (NFT-033)', 'href' => 'https://kuchiuyas.com/nft/KUCHIUYA-NFT-033', 'cls' => 'btn btn-outline'],
        ],
    ],
];

$modKey = strtolower(trim((string)($_GET['mod'] ?? '')));
$isKnownModule = $modKey !== '' && isset($modules[$modKey]);

if ($isKnownModule) {
    http_response_code(200);
    $item = $modules[$modKey];
    $statusBadge = '🚧 PROYECTO EN DESARROLLO';
} else {
    http_response_code(404);
    $statusBadge = '🚧 RUTA EN DESARROLLO O NO ENCONTRADA (404)';
    $item = [
        'badge' => 'Los Kuchiuyas · Ariplanteater',
        'title' => 'Sección en Desarrollo o No Encontrada',
        'subtitle' => 'Esta ruta aún no ha sido publicada o está en construcción dentro del ecosistema.',
        'image' => '/media/nfts/KUCHIUYA-NFT-022.webp',
        'quote' => '«Naces minipig, cerdito adorable, y el tiempo delata lo Kuchiuya que eres y lo que dejas mostrar.»',
        'desc' => 'Usa los accesos directos inferiores para navegar por los módulos activos y los próximos lanzamientos de Los Kuchiuyas.',
        'audio' => [],
        'links' => [
            ['label' => '← Volver a kuchiuyas.com', 'href' => 'https://kuchiuyas.com/', 'cls' => 'btn btn-gold'],
            ['label' => '🖼️ Galería (54 NFTs)', 'href' => 'https://kuchiuyas.com/#galeria', 'cls' => 'btn btn-jade'],
            ['label' => '📄 White Paper v2.0', 'href' => 'https://kuchiuyas.com/whitepaper.html', 'cls' => 'btn btn-outline'],
        ],
    ];
}

header('Content-Type: text/html; charset=utf-8');
header('X-Robots-Tag: noindex, follow');
header('X-Content-Type-Options: nosniff');
?><!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title><?= h($item['title']) ?> · Los Kuchiuyas</title>
  <meta name="description" content="<?= h($item['subtitle']) ?>" />
  <meta name="robots" content="noindex, follow" />
  <meta property="og:site_name" content="Los Kuchiuyas · Ariplanteater" />
  <meta property="og:title" content="<?= h($item['title']) ?>" />
  <meta property="og:description" content="<?= h($item['subtitle']) ?>" />
  <meta property="og:image" content="<?= h('https://kuchiuyas.com' . $item['image']) ?>" />
  <link rel="icon" href="/favicon.ico" sizes="any" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Cinzel+Decorative:wght@700;900&family=Fraunces:ital,opsz,wght@0,9..144,500;0,9..144,700;1,9..144,500&family=JetBrains+Mono:wght@400;600;700&family=Space+Grotesk:wght@400;500;600;700&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="/assets/css/styles.css?v=20261216v4" />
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
      <a href="/" class="brand" aria-label="Inicio Los Kuchiuyas">
        <span class="brand-text">
          <strong>LOS KUCHIUYAS</strong>
          <small><?= h(strtoupper($item['badge'])) ?></small>
        </span>
      </a>
      <nav class="main-nav" aria-label="Rutas rápidas">
        <a href="/kuchiavatar">KuchiAvatar</a>
        <a href="/musica">KuchiMúsica</a>
        <a href="/kuchitv">Kuchi TV</a>
        <a href="/dao">DAO</a>
        <a href="/tienda">Tienda</a>
        <a href="/juegos">Juegos</a>
      </nav>
      <div class="nav-actions">
        <a class="btn btn-sm btn-outline" href="/">← Inicio</a>
      </div>
    </div>
  </header>

  <main class="section">
    <div class="container">
      <article class="card-glass nft-ssr-card" style="max-width:980px;margin:1.25rem auto;">
        <div class="nft-ssr-grid">
          <div class="nft-ssr-media">
            <img src="<?= h($item['image']) ?>" alt="<?= h($item['title']) ?>" width="520" height="520" />
          </div>

          <div class="nft-ssr-info">
            <div class="modal-badges">
              <span class="badge-nft"><?= h($statusBadge) ?></span>
              <span class="badge-race"><?= h($item['badge']) ?></span>
            </div>

            <h1 class="nft-ssr-title"><?= h($item['title']) ?></h1>
            <p class="modal-ref"><?= h($item['subtitle']) ?></p>

            <blockquote class="modal-albur"><?= h($item['quote']) ?></blockquote>

            <div class="lore-block">
              <h2>Estado del Proyecto</h2>
              <p><?= h($item['desc']) ?></p>
            </div>

            <?php if (!empty($item['audio'])): ?>
              <div class="lore-block">
                <h2>Escucha Previa Disponible Ahora</h2>
                <?php foreach ($item['audio'] as $track): ?>
                  <div class="nft-ssr-media-block" style="margin-top:0.65rem;">
                    <h3><?= h($track['label']) ?></h3>
                    <audio controls preload="metadata" src="<?= h($track['src']) ?>" style="width:100%;"></audio>
                  </div>
                <?php endforeach; ?>
              </div>
            <?php endif; ?>

            <div class="nft-ssr-actions">
              <?php foreach ($item['links'] as $lnk): ?>
                <?php $isExternal = str_starts_with($lnk['href'], 'https://') && !str_starts_with($lnk['href'], 'https://kuchiuyas.com'); ?>
                <a class="<?= h($lnk['cls']) ?>" href="<?= h($lnk['href']) ?>"<?= $isExternal ? ' target="_blank" rel="noopener noreferrer"' : '' ?>><?= h($lnk['label']) ?></a>
              <?php endforeach; ?>
            </div>
          </div>
        </div>

        <div class="nft-ssr-pager" style="justify-content:flex-start;gap:0.6rem;">
          <a class="btn btn-sm btn-outline" href="/kuchiavatar">📸 /kuchiavatar</a>
          <a class="btn btn-sm btn-outline" href="/musica">🎵 /musica</a>
          <a class="btn btn-sm btn-outline" href="/kuchitv">📺 /kuchitv</a>
          <a class="btn btn-sm btn-outline" href="/dao">🏛 /dao</a>
          <a class="btn btn-sm btn-outline" href="/tienda">🛍 /tienda</a>
          <a class="btn btn-sm btn-outline" href="/juegos">🎮 /juegos</a>
          <a class="btn btn-sm btn-gold" href="https://kuchiuyas.com/#galeria">🖼️ 54 NFTs</a>
        </div>
      </article>
    </div>
  </main>
</body>
</html>
