<?php
declare(strict_types=1);

/**
 * Generates clean, typo-free official branding assets ($0 API) for:
 *  - Facebook Kuchi TV cover (1640x624)
 *  - YouTube @KUCHIUYA banner (2560x1440 with strict 1546x423 safe zone)
 *  - Podcast official square cover (1400x1400)
 *  - OpenGraph social share card (1200x630)
 */

$root = dirname(__DIR__);
$nftsDir = $root . '/public/media/nfts';
$outDir = $root . '/public/media/branding';
if (!is_dir($outDir)) {
    mkdir($outDir, 0755, true);
}

$fontSerifBold = '/System/Library/Fonts/Supplemental/Georgia Bold.ttf';
$fontSansBold  = '/System/Library/Fonts/Supplemental/Arial Bold.ttf';
$fontSansReg   = '/System/Library/Fonts/Supplemental/Arial.ttf';
$fontCondBold  = '/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf';

foreach ([$fontSerifBold, $fontSansBold, $fontSansReg, $fontCondBold] as $f) {
    if (!is_file($f)) {
        fwrite(STDERR, "Missing font: $f\n");
        exit(1);
    }
}

function makeCanvas(int $w, int $h) {
    $im = imagecreatetruecolor($w, $h);
    imagealphablending($im, true);
    imagesavealpha($im, true);

    // Base dark obsidian #0B080D
    $bg = imagecolorallocate($im, 11, 8, 13);
    imagefilledrectangle($im, 0, 0, $w, $h, $bg);

    // Soft radial glows (gold top-right, crimson bottom-left, jade subtle)
    drawGlow($im, (int)($w * 0.80), (int)($h * 0.22), (int)($w * 0.55), 242, 184, 75, 28);
    drawGlow($im, (int)($w * 0.18), (int)($h * 0.82), (int)($w * 0.50), 175, 42, 62, 24);
    drawGlow($im, (int)($w * 0.50), (int)($h * 0.50), (int)($w * 0.45), 46, 209, 158, 10);

    return $im;
}

function drawGlow($im, int $cx, int $cy, int $radius, int $r, int $g, int $b, int $maxAlpha): void {
    $steps = 28;
    for ($i = $steps; $i >= 1; $i--) {
        $frac = $i / $steps;
        $rad = (int)($radius * $frac);
        $alphaVal = 127 - (int)round($maxAlpha * (1.0 - $frac) * (1.0 - $frac));
        $alphaVal = max(0, min(127, $alphaVal));
        $col = imagecolorallocatealpha($im, $r, $g, $b, $alphaVal);
        imagefilledellipse($im, $cx, $cy, $rad * 2, $rad * 2, $col);
    }
}

function drawFramedNft($im, string $path, int $x, int $y, int $size, int $borderPx = 4): void {
    if (!is_file($path)) {
        return;
    }
    $src = @imagecreatefromwebp($path);
    if (!$src) {
        return;
    }
    $sw = imagesx($src);
    $sh = imagesy($src);

    // Subtle outer shadow
    $shadowCol = imagecolorallocatealpha($im, 0, 0, 0, 60);
    imagefilledrectangle($im, $x + 6, $y + 8, $x + $size + 6, $y + $size + 8, $shadowCol);

    // Gold border frame
    $gold = imagecolorallocate($im, 242, 184, 75);
    $darkInner = imagecolorallocate($im, 21, 16, 25);
    imagefilledrectangle($im, $x - $borderPx, $y - $borderPx, $x + $size + $borderPx, $y + $size + $borderPx, $gold);
    imagefilledrectangle($im, $x, $y, $x + $size, $y + $size, $darkInner);

    // Center-crop square from source
    $minDim = min($sw, $sh);
    $sx = (int)(($sw - $minDim) / 2);
    $sy = (int)(($sh - $minDim) / 2);
    imagecopyresampled($im, $src, $x + 2, $y + 2, $sx, $sy, $size - 4, $size - 4, $minDim, $minDim);
}

function drawPill($im, string $text, string $font, float $fontSize, int $x, int $y, int $padX, int $padY, array $bgRgb, array $borderRgb, array $txtRgb): int {
    $bbox = imagettfbbox($fontSize, 0, $font, $text);
    $tw = $bbox[2] - $bbox[0];
    $th = $bbox[1] - $bbox[7];
    $w = (int)($tw + $padX * 2);
    $h = (int)($th + $padY * 2);

    $bg = imagecolorallocatealpha($im, $bgRgb[0], $bgRgb[1], $bgRgb[2], 18);
    $bd = imagecolorallocate($im, $borderRgb[0], $borderRgb[1], $borderRgb[2]);
    $tx = imagecolorallocate($im, $txtRgb[0], $txtRgb[1], $txtRgb[2]);

    imagefilledrectangle($im, $x, $y, $x + $w, $y + $h, $bg);
    imagerectangle($im, $x, $y, $x + $w, $y + $h, $bd);
    imagettftext($im, $fontSize, 0, $x + $padX - $bbox[0], $y + $padY - $bbox[7], $tx, $font, $text);
    return $w;
}

function drawText($im, string $text, string $font, float $size, int $x, int $y, array $rgb, bool $shadow = true): void {
    if ($shadow) {
        $sh = imagecolorallocatealpha($im, 0, 0, 0, 45);
        imagettftext($im, $size, 0, $x + 2, $y + 3, $sh, $font, $text);
    }
    $col = imagecolorallocate($im, $rgb[0], $rgb[1], $rgb[2]);
    imagettftext($im, $size, 0, $x, $y, $col, $font, $text);
}

function drawCenteredText($im, string $text, string $font, float $size, int $canvasW, int $y, array $rgb): void {
    $bbox = imagettfbbox($size, 0, $font, $text);
    $tw = $bbox[2] - $bbox[0];
    $x = (int)(($canvasW - $tw) / 2) - $bbox[0];
    drawText($im, $text, $font, $size, $x, $y, $rgb);
}

$gold = [242, 184, 75];
$cream = [248, 241, 228];
$muted = [196, 185, 173];
$jade = [46, 209, 158];
$darkCard = [25, 18, 30];

// ---------------------------------------------------------------------------
// 1. Facebook Cover (1640 x 624)
//    Safe central mobile+desktop area: x 220..1420, y 60..564
// ---------------------------------------------------------------------------
$fb = makeCanvas(1640, 624);
$goldLine = imagecolorallocatealpha($fb, 242, 184, 75, 55);
imagerectangle($fb, 24, 24, 1616, 600, $goldLine);

// Text block (left-center, inside safe area)
drawPill($fb, 'LOS KUCHIUYAS · ARIPLANTÉATER', $fontSansBold, 16, 180, 108, 18, 10, $darkCard, $gold, $jade);
drawText($fb, 'KUCHI TV', $fontSerifBold, 84, 176, 242, $gold);
drawText($fb, 'MÚSICA · VIDEO · PODCAST', $fontCondBold, 44, 182, 312, $cream);
drawText($fb, 'Sátira Cultural, 54 NFTs ARC-3 y Serie El Anestesiólogo', $fontSansReg, 21, 182, 366, $muted);
drawPill($fb, 'kuchiuyas.com   ·   youtube.com/@KUCHIUYA', $fontSansBold, 17, 182, 418, 20, 12, [34, 24, 42], $gold, $cream);

// 3 Official Kuchi TV / Ariplanteater portraits on right (inside safe area)
drawFramedNft($fb, $nftsDir . '/KUCHIUYA-NFT-022.webp', 950, 118, 220, 4);
drawFramedNft($fb, $nftsDir . '/KUCHIUYA-NFT-034.webp', 1205, 118, 220, 4);
drawFramedNft($fb, $nftsDir . '/KUCHIUYA-NFT-035.webp', 1078, 360, 180, 4);

imagejpeg($fb, $outDir . '/fb-kuchitv-cover-1640x624.jpg', 94);

// ---------------------------------------------------------------------------
// 2. YouTube Banner (2560 x 1440)
//    Strict center safe zone for ALL devices: x 507..2053, y 508..931 (1546x423)
// ---------------------------------------------------------------------------
$yt = makeCanvas(2560, 1440);
// Decorative ambient frames outside safe zone (for TV displays)
drawFramedNft($yt, $nftsDir . '/KUCHIUYA-NFT-000.webp', 140, 160, 260, 3);
drawFramedNft($yt, $nftsDir . '/KUCHIUYA-NFT-001.webp', 2160, 160, 260, 3);
drawFramedNft($yt, $nftsDir . '/KUCHIUYA-NFT-053.webp', 140, 1020, 260, 3);
drawFramedNft($yt, $nftsDir . '/KUCHIUYA-NFT-038.webp', 2160, 1020, 260, 3);

// Subtle dark overlay band across full horizontal width so safe zone pops
$bandCol = imagecolorallocatealpha($yt, 11, 8, 13, 25);
imagefilledrectangle($yt, 0, 495, 2560, 945, $bandCol);
$goldBannerLine = imagecolorallocatealpha($yt, 242, 184, 75, 45);
imageline($yt, 0, 495, 2560, 495, $goldBannerLine);
imageline($yt, 0, 945, 2560, 945, $goldBannerLine);

// Safe Zone Content (x: 560..2000, y: 540..900)
drawPill($yt, 'LOS KUCHIUYAS · ARIPLANTÉATER', $fontSansBold, 15, 560, 548, 18, 9, $darkCard, $gold, $jade);
drawText($yt, 'KUCHI TV · @KUCHIUYA', $fontSerifBold, 44, 558, 650, $gold);
drawText($yt, 'MÚSICA · VIDEO · PODCAST · SÁTIRA & WEB3', $fontCondBold, 34, 562, 712, $cream);
drawText($yt, '54 NFTs ARC-3 · El Anestesiólogo · Economía Libertaria', $fontSansReg, 19, 562, 764, $muted);
drawPill($yt, 'kuchiuyas.com   ·   facebook.com/kuchiuya', $fontSansBold, 15, 562, 808, 18, 10, [34, 24, 42], $gold, $cream);

// 3 Crisp Portraits inside Safe Zone Right (x: 1500..2000, y: 585..855)
drawFramedNft($yt, $nftsDir . '/KUCHIUYA-NFT-022.webp', 1500, 588, 152, 3);
drawFramedNft($yt, $nftsDir . '/KUCHIUYA-NFT-033.webp', 1672, 588, 152, 3);
drawFramedNft($yt, $nftsDir . '/KUCHIUYA-NFT-038.webp', 1844, 588, 152, 3);
drawText($yt, 'LINAJE MESTIZO · DR. CHELO VARGO · SATOSHI PORKAMOTO', $fontSansBold, 11, 1504, 868, $gold, false);

imagejpeg($yt, $outDir . '/yt-kuchiuya-banner-2560x1440.jpg', 94);

// ---------------------------------------------------------------------------
// 3. Podcast Official Square Cover (1400 x 1400)
// ---------------------------------------------------------------------------
$pod = makeCanvas(1400, 1400);
$goldBorder = imagecolorallocate($pod, 242, 184, 75);
imagerectangle($pod, 36, 36, 1364, 1364, $goldBorder);
imagerectangle($pod, 46, 46, 1354, 1354, imagecolorallocatealpha($pod, 242, 184, 75, 70));

drawPill($pod, 'PODCAST OFICIAL · KUCHI TV', $fontSansBold, 24, 456, 92, 28, 14, $darkCard, $gold, $jade);
drawFramedNft($pod, $nftsDir . '/KUCHIUYA-NFT-022.webp', 360, 200, 680, 6);
drawCenteredText($pod, 'LOS KUCHIUYAS', $fontSerifBold, 78, 1400, 1020, $gold);
drawCenteredText($pod, 'MUSA · ARIPLANTÉATER · EL ANESTESIÓLOGO', $fontCondBold, 44, 1400, 1105, $cream);
drawCenteredText($pod, 'Crónicas, Música y Visión Cinematográfica de Sudachonia', $fontSansReg, 25, 1400, 1170, $muted);
drawPill($pod, 'kuchiuyas.com/podcast.xml', $fontSansBold, 22, 476, 1230, 28, 14, [34, 24, 42], $gold, $cream);

imagejpeg($pod, $outDir . '/podcast-kuchiuyas-cover-1400x1400.jpg', 94);

// ---------------------------------------------------------------------------
// 4. OpenGraph Social Share Card (1200 x 630)
// ---------------------------------------------------------------------------
$og = makeCanvas(1200, 630);
imagerectangle($og, 20, 20, 1180, 610, imagecolorallocatealpha($og, 242, 184, 75, 50));

drawPill($og, 'LOS KUCHIUYAS · ARIPLANTÉATER', $fontSansBold, 15, 68, 86, 16, 9, $darkCard, $gold, $jade);
drawText($og, 'KUCHI TV', $fontSerifBold, 66, 66, 200, $gold);
drawText($og, '54 NFTs ARC-3 · MÚSICA · VIDEO · PODCAST', $fontCondBold, 34, 70, 260, $cream);
drawText($og, 'Sátira picaresca, 7 Pecados, Suno AI Jukebox,', $fontSansReg, 18, 70, 326, $muted);
drawText($og, 'Cinemateca 1080p y Serie El Anestesiólogo.', $fontSansReg, 18, 70, 358, $muted);
drawPill($og, 'kuchiuyas.com/kuchitv   ·   @KUCHIUYA', $fontSansBold, 16, 70, 426, 20, 12, [34, 24, 42], $gold, $cream);
drawText($og, '«Naces minipig, el tiempo delata lo Kuchiuya que eres.»', $fontSansReg, 16, 70, 526, $gold);

drawFramedNft($og, $nftsDir . '/KUCHIUYA-NFT-022.webp', 760, 88, 350, 5);
drawFramedNft($og, $nftsDir . '/KUCHIUYA-NFT-033.webp', 760, 466, 100, 3);
drawFramedNft($og, $nftsDir . '/KUCHIUYA-NFT-038.webp', 885, 466, 100, 3);
drawFramedNft($og, $nftsDir . '/KUCHIUYA-NFT-034.webp', 1010, 466, 100, 3);

imagejpeg($og, $outDir . '/og-kuchiuyas-social-1200x630.jpg', 94);

echo "Generated 4 branding assets in $outDir\n";
