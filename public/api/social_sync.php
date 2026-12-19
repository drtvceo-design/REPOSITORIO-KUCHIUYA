<?php
declare(strict_types=1);

require_once __DIR__ . '/db.php';

if ($_SERVER['REQUEST_METHOD'] !== 'GET') {
    json_response(['ok' => false, 'error' => 'Method not allowed'], 405);
}

$publicDir = dirname(__DIR__);
$dataDir = $publicDir . '/data';
$cacheFile = $dataDir . '/social_sync_cache.json';
$forceRefresh = isset($_GET['refresh']) && $_GET['refresh'] === '1';
$now = time();

if (is_file($cacheFile)) {
    $raw = @file_get_contents($cacheFile);
    $cached = $raw ? json_decode($raw, true) : null;
    if (is_array($cached) && isset($cached['timestamp'])) {
        $age = $now - (int)$cached['timestamp'];
        if ((!$forceRefresh && $age < 900) || ($forceRefresh && $age < 45)) {
            $cached['cached'] = true;
            json_response($cached);
        }
    }
}

$channelId = 'UC9gM7kV8JNR4As6a_ifoY1A';
$feedUrl = 'https://www.youtube.com/feeds/videos.xml?channel_id=' . $channelId;

$ytVideos = [];
$ytError = null;

$ch = curl_init($feedUrl);
if ($ch !== false) {
    curl_setopt_array($ch, [
        CURLOPT_RETURNTRANSFER => true,
        CURLOPT_FOLLOWLOCATION => true,
        CURLOPT_MAXREDIRS => 3,
        CURLOPT_TIMEOUT => 6,
        CURLOPT_CONNECTTIMEOUT => 3,
        CURLOPT_USERAGENT => 'KuchiuyasOmnicanalSync/1.0 (+https://kuchiuyas.com)',
    ]);
    $xmlStr = curl_exec($ch);
    $httpCode = (int)curl_getinfo($ch, CURLINFO_HTTP_CODE);
    $curlErr = curl_error($ch);
    if ($httpCode >= 200 && $httpCode < 300 && is_string($xmlStr) && $xmlStr !== '') {
        libxml_use_internal_errors(true);
        $xml = @simplexml_load_string($xmlStr);
        if ($xml !== false) {
            $nsYt = 'http://www.youtube.com/xml/schemas/2015';
            $nsMedia = 'http://search.yahoo.com/mrss/';
            $count = 0;
            foreach ($xml->entry as $entry) {
                if ($count >= 12) {
                    break;
                }
                $ytChild = $entry->children($nsYt);
                $mediaChild = $entry->children($nsMedia);
                $vidId = trim((string)($ytChild->videoId ?? ''));
                if ($vidId === '') {
                    continue;
                }
                $title = trim((string)$entry->title);
                $published = trim((string)$entry->published);
                $updated = trim((string)$entry->updated);
                $linkUrl = 'https://www.youtube.com/watch?v=' . $vidId;
                if (isset($entry->link['href'])) {
                    $linkUrl = (string)$entry->link['href'];
                }
                $thumbUrl = 'https://i.ytimg.com/vi/' . $vidId . '/hqdefault.jpg';
                $views = null;
                $desc = '';
                if (isset($mediaChild->group)) {
                    $mg = $mediaChild->group;
                    if (isset($mg->description)) {
                        $desc = mb_substr(trim((string)$mg->description), 0, 180, 'UTF-8');
                    }
                    if (isset($mg->community->statistics)) {
                        $attrs = $mg->community->statistics->attributes();
                        if (isset($attrs['views'])) {
                            $views = (int)$attrs['views'];
                        }
                    }
                }
                $ytVideos[] = [
                    'video_id' => $vidId,
                    'title' => $title,
                    'url' => $linkUrl,
                    'embed_url' => 'https://www.youtube.com/embed/' . $vidId,
                    'thumbnail' => $thumbUrl,
                    'published' => $published,
                    'updated' => $updated,
                    'views' => $views,
                    'excerpt' => $desc,
                ];
                $count++;
            }
        } else {
            $ytError = 'Invalid YouTube Atom XML';
        }
        libxml_clear_errors();
    } else {
        $ytError = $curlErr !== '' ? $curlErr : ('HTTP ' . $httpCode);
    }
}

$tracksCount = count(json_decode(@file_get_contents($dataDir . '/tracks.json') ?: '[]', true) ?: []);
$videosCount = count(json_decode(@file_get_contents($dataDir . '/videos.json') ?: '[]', true) ?: []);
$podcastsCount = count(json_decode(@file_get_contents($dataDir . '/podcasts.json') ?: '[]', true) ?: []);

$payload = [
    'ok' => true,
    'timestamp' => $now,
    'checked_at' => gmdate('Y-m-d\TH:i:s\Z', $now),
    'cached' => false,
    'youtube' => [
        'name' => 'Los Kuchiuyas · Kuchi TV',
        'handle' => '@KUCHIUYA',
        'channel_id' => $channelId,
        'channel_url' => 'https://www.youtube.com/@KUCHIUYA',
        'feed_url' => $feedUrl,
        'videos_fetched' => count($ytVideos),
        'error' => $ytError,
        'videos' => $ytVideos,
    ],
    'facebook' => [
        'name' => 'Kuchi TV',
        'handle' => '@kuchiuya',
        'page_id' => '100315271460546',
        'url' => 'https://www.facebook.com/kuchiuya/',
        'followers_label' => '55.5K+',
        'messenger_url' => 'https://m.me/kuchiuya',
        'plugin_iframe' => 'https://www.facebook.com/plugins/page.php?href=https%3A%2F%2Fwww.facebook.com%2Fkuchiuya%2F&tabs=timeline&width=500&height=480&small_header=false&adapt_container_width=true&hide_cover=false&show_facepile=true',
    ],
    'web' => [
        'home' => 'https://kuchiuyas.com/',
        'kuchitv_hub' => 'https://kuchiuyas.com/kuchitv',
        'privacy' => 'https://kuchiuyas.com/privacidad.html',
        'whitepaper' => 'https://kuchiuyas.com/whitepaper.html',
        'telegram_bot' => 'https://t.me/Kuchiuya_bot',
    ],
    'feeds' => [
        'podcast_rss' => 'https://kuchiuyas.com/podcast.xml',
        'omnicanal_rss' => 'https://kuchiuyas.com/feed.xml',
        'sitemap_xml' => 'https://kuchiuyas.com/sitemap.xml',
    ],
    'catalog' => [
        'tracks_count' => $tracksCount,
        'videos_count' => $videosCount,
        'podcasts_count' => $podcastsCount,
    ],
];

if (count($ytVideos) > 0 || !is_file($cacheFile)) {
    @file_put_contents($cacheFile, json_encode($payload, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES));
}

json_response($payload);
