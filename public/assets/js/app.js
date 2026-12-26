(() => {
  'use strict';

  const state = {
    nfts: [],
    tracks: [],
    videos: [],
    podcasts: [],
    socialSync: null,
    podcastIndex: 0,
    albures: [],
    historia: [],
    filosofia: null,
    multichain: [],
    chainLive: {},
    chainFilter: 'ALL',
    governance: null,
    govTab: 'accreditations',
    ecoAudit: null,
    i18n: {},
    lang: 'es',
    sinIdx: 0,
    historiaIdx: 0,
    alburCat: 'ALL',
    alburSearch: '',
    likes: {},
    wall: [],
    leaderboard: [],
    customAvatarImg: null,
    filters: {
      search: '',
      race: 'ALL',
      sin: 'ALL',
      sort: 'num_asc',
      onlyVideo: false,
      onlyVoice: false,
    },
    heroIndex: 22,
    modalNft: null,
    audioIndex: 0,
    isPlaying: false,
    audioCtx: null,
    analyser: null,
    dataArray: null,
    game: {
      running: false,
      timeLeft: 60,
      score: 0,
      streak: 0,
      maxStreak: 0,
      timerId: null,
      currentAnswer: null,
      locked: false,
    },
  };

  const $ = (sel) => document.querySelector(sel);
  const $$ = (sel) => Array.from(document.querySelectorAll(sel));

  function escHtml(str) {
    return String(str ?? '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  function normalizeLetters(str) {
    return String(str || '')
      .toLowerCase()
      .normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '')
      .replace(/[^a-zñ]/g, '');
  }

  function checkAnagram(a, b) {
    const la = normalizeLetters(a).split('').sort().join('');
    const lb = normalizeLetters(b).split('').sort().join('');
    return {
      ok: la.length > 0 && la === lb,
      normA: normalizeLetters(a),
      normB: normalizeLetters(b),
      sortedA: la,
      sortedB: lb,
    };
  }

  async function sha256Hex(text) {
    if (window.crypto && window.crypto.subtle) {
      const enc = new TextEncoder().encode(text);
      const buf = await crypto.subtle.digest('SHA-256', enc);
      return Array.from(new Uint8Array(buf))
        .map((b) => b.toString(16).padStart(2, '0'))
        .join('');
    }
    let h = 0;
    for (let i = 0; i < text.length; i++) {
      h = (h * 31 + text.charCodeAt(i)) >>> 0;
    }
    return h.toString(16).padStart(64, 'a');
  }

  function formatTime(sec) {
    if (!Number.isFinite(sec) || sec < 0) return '0:00';
    const m = Math.floor(sec / 60);
    const s = Math.floor(sec % 60);
    return `${m}:${String(s).padStart(2, '0')}`;
  }

  async function fetchJson(url, opts) {
    const res = await fetch(url, opts);
    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.error || `HTTP ${res.status}`);
    }
    return data;
  }

  function t(key, fallback = '') {
    const dict = state.i18n?.[state.lang] || state.i18n?.es || {};
    if (Object.prototype.hasOwnProperty.call(dict, key)) return dict[key];
    const esDict = state.i18n?.es || {};
    if (Object.prototype.hasOwnProperty.call(esDict, key)) return esDict[key];
    return fallback;
  }

  function applyLanguage(lang, rerenderDynamic = true) {
    const supported = ['es', 'en', 'fr', 'pt', 'zh', 'qu'];
    const nextLang = supported.includes(lang) ? lang : 'es';
    state.lang = nextLang;
    document.documentElement.lang = nextLang;
    try {
      localStorage.setItem('kuchiuyas_lang', nextLang);
    } catch {}
    const sel = $('#langSelect');
    if (sel && sel.value !== nextLang) sel.value = nextLang;

    const title = t('page_title');
    if (title) document.title = title;

    $$('[data-i18n]').forEach((el) => {
      const val = t(el.dataset.i18n);
      if (val) el.textContent = val;
    });
    $$('[data-i18n-html]').forEach((el) => {
      const val = t(el.dataset.i18nHtml);
      if (val) el.innerHTML = val;
    });
    $$('[data-i18n-placeholder]').forEach((el) => {
      const val = t(el.dataset.i18nPlaceholder);
      if (val) el.setAttribute('placeholder', val);
    });

    if ($('#jbPlayPause')) {
      $('#jbPlayPause').textContent = state.isPlaying ? t('jb_pause', '⏸ Pausar') : t('jb_play', '▶ Reproducir');
    }

    if (rerenderDynamic) {
      if (state.nfts.length) renderGallery();
      if (state.filosofia) renderFilosofiaCodex();
      if (state.multichain.length) renderMultiChainGrid();
    }
  }

  // ===== INITIALIZATION =====
  async function init() {
    bindNavigation();
    bindFilters();
    bindModalEvents();
    bindForgeAndLab();
    bindImpactCalculator();
    bindTokenSimulator();
    bindJukebox();
    bindGame();
    initKuchiuyaCamera();
    bindAlburesCatalog();
    bindHistoriaReader();
    bindFilosofiaCodex();
    bindMultiChainDashboard();
    bindGovernanceHub();
    bindDescubreKuchiuya();

    try {
      const urlLang = new URLSearchParams(window.location.search).get('lang');
      let savedLang = 'es';
      try {
        savedLang = localStorage.getItem('kuchiuyas_lang') || 'es';
      } catch {}
      const initLang = urlLang || savedLang || 'es';

      const [nfts, tracks, videos, podcasts, socialSync, albures, historia, filosofia, multichain, governance, i18n] = await Promise.all([
        fetchJson('/data/nfts.json?v=20261215v2'),
        fetchJson('/data/tracks.json?v=20261222v1'),
        fetchJson('/data/videos.json?v=20261218v1').catch(() => []),
        fetchJson('/data/podcasts.json?v=20261218v1').catch(() => []),
        fetchJson('/api/social_sync.php').catch(() => null),
        fetchJson('/data/albures.json?v=20261214h').catch(() => []),
        fetchJson('/data/historia.json?v=20261215v2').catch(() => []),
        fetchJson('/data/filosofia.json').catch(() => null),
        fetchJson('/data/multichain.json?v=20261216v1').catch(() => []),
        fetchJson('/data/governance.json?v=20261216v3').catch(() => null),
        fetchJson('/data/i18n.json?v=20261216v2').catch(() => ({})),
      ]);
      state.nfts = nfts;
      state.tracks = tracks;
      state.videos = Array.isArray(videos) ? videos : [];
      state.podcasts = Array.isArray(podcasts) ? podcasts : [];
      state.socialSync = socialSync;
      state.albures = Array.isArray(albures) ? albures : [];
      state.historia = Array.isArray(historia) ? historia : [];
      state.filosofia = filosofia;
      state.multichain = Array.isArray(multichain) ? multichain : [];
      state.governance = governance;
      state.i18n = i18n && typeof i18n === 'object' ? i18n : {};
      if ($('#statNfts')) $('#statNfts').textContent = String(state.nfts.length);
      applyLanguage(initLang, false);

      const idx22 = state.nfts.findIndex((n) => n.nft_id === 'KUCHIUYA-NFT-022');
      state.heroIndex = idx22 >= 0 ? idx22 : 0;

      renderHeroShowcase();
      renderHistoria();
      renderFilosofiaCodex();
      renderMultiChainGrid();
      renderGovernanceHub();
      renderGallery();
      renderCinemaThumbs();
      renderTrackList();
      renderPodcastList();
      renderYoutubeSyncGrid();
      renderAlburesCatalog();
      updateSimOutput();
      drawForgeCard();
      updateAnagramLab();
      initDescubreFromUrl();

      await refreshLiveState();
      verifyChainsOnChain(false);
      runEcosystemAudit(false);
      checkUrlHash();
    } catch (err) {
      console.error('Error cargando catálogo:', err);
      $('#nftGrid').innerHTML = `<p style="color:#ff9a90">No se pudo cargar el catálogo en este momento.</p>`;
    }
  }

  async function refreshLiveState() {
    try {
      const data = await fetchJson('/api/state.php');
      if (data && data.ok) {
        state.likes = data.likes || {};
        state.wall = data.wall || [];
        state.leaderboard = data.leaderboard || [];
        updateTelemetry(data.stats || {});
        renderHeroShowcase();
        renderGallery();
        renderAlburWall();
        renderLeaderboard();
      }
    } catch (e) {
      console.warn('Estado dinámico en espera:', e.message);
    }
  }

  function updateTelemetry(stats) {
    const totalLikes =
      typeof stats.total_likes === 'number'
        ? stats.total_likes
        : Object.values(state.likes).reduce((a, b) => a + b, 0);
    $('#statNfts').textContent = stats.nfts_total ?? state.nfts.length;
    $('#statLikes').textContent = totalLikes;
    $('#statAlbures').textContent = stats.total_albures ?? state.wall.length;
    $('#statGames').textContent = stats.total_games ?? state.leaderboard.length;
  }

  function getLikes(nftId) {
    return state.likes[nftId] || 0;
  }

  // ===== NAVIGATION =====
  function bindNavigation() {
    const toggle = $('#btnMenuToggle');
    const nav = $('#mainNav');
    toggle?.addEventListener('click', () => {
      const open = nav.classList.toggle('open');
      toggle.setAttribute('aria-expanded', String(open));
    });
    nav?.querySelectorAll('a').forEach((a) => {
      a.addEventListener('click', () => nav.classList.remove('open'));
    });

    $('#btnRandomNft')?.addEventListener('click', () => {
      if (!state.nfts.length) return;
      const pick = state.nfts[Math.floor(Math.random() * state.nfts.length)];
      openNftModal(pick.nft_id);
    });

    $('#btnNavPlaySuno')?.addEventListener('click', () => {
      playTrack(state.audioIndex, true);
      document.getElementById('ocio')?.scrollIntoView({ behavior: 'smooth' });
    });

    $('#langSelect')?.addEventListener('change', (e) => {
      applyLanguage(e.target.value);
    });

    window.addEventListener('hashchange', checkUrlHash);
  }

  function checkUrlHash() {
    const h = window.location.hash || '';
    const m = h.match(/^#nft-(KUCHIUYA-NFT-\d{3})$/i);
    if (m && state.nfts.length) {
      openNftModal(m[1].toUpperCase());
    }
  }

  // ===== HERO SHOWCASE =====
  function renderHeroShowcase() {
    const nft = state.nfts[state.heroIndex];
    if (!nft) return;
    $('#heroNftId').textContent = nft.nft_id;
    $('#heroNftRace').textContent = nft.race_group;
    $('#heroNftImg').src = nft.image_url;
    $('#heroNftImg').alt = nft.kuchiuya_name;
    $('#heroNftName').textContent = nft.kuchiuya_name;
    $('#heroNftAnagram').textContent = `ANAGRAMA: ${nft.anagram_source} ⇄ ${nft.exact_anagram}`;
    $('#heroNftAlbur').textContent = nft.albur;
    $('#heroNftLikes').textContent = getLikes(nft.nft_id);
  }

  $('#btnHeroNext')?.addEventListener('click', () => {
    if (!state.nfts.length) return;
    state.heroIndex = (state.heroIndex + 1) % state.nfts.length;
    renderHeroShowcase();
  });

  $('#btnHeroInspect')?.addEventListener('click', () => {
    const nft = state.nfts[state.heroIndex];
    if (nft) openNftModal(nft.nft_id);
  });

  $('#btnHeroLike')?.addEventListener('click', () => {
    const nft = state.nfts[state.heroIndex];
    if (nft) likeNft(nft.nft_id);
  });

  // ===== GALLERY & FILTERS =====
  function bindFilters() {
    $('#searchInput')?.addEventListener('input', (e) => {
      state.filters.search = e.target.value.trim().toLowerCase();
      renderGallery();
    });

    $('#raceFilterPills')?.addEventListener('click', (e) => {
      const btn = e.target.closest('button[data-race]');
      if (!btn) return;
      setRaceFilter(btn.dataset.race);
    });

    $('#racesQuickGrid')?.addEventListener('click', (e) => {
      const btn = e.target.closest('button[data-race]');
      if (!btn) return;
      setRaceFilter(btn.dataset.race);
      document.getElementById('galeria')?.scrollIntoView({ behavior: 'smooth' });
    });

    $('#sinFilter')?.addEventListener('change', (e) => {
      state.filters.sin = e.target.value;
      renderGallery();
    });

    $('#sortSelect')?.addEventListener('change', (e) => {
      state.filters.sort = e.target.value;
      renderGallery();
    });

    $('#onlyVideoToggle')?.addEventListener('change', (e) => {
      state.filters.onlyVideo = e.target.checked;
      renderGallery();
    });

    $('#onlyVoiceToggle')?.addEventListener('change', (e) => {
      state.filters.onlyVoice = e.target.checked;
      renderGallery();
    });

    $('#btnResetFilters')?.addEventListener('click', () => {
      state.filters = {
        search: '',
        race: 'ALL',
        sin: 'ALL',
        sort: 'num_asc',
        onlyVideo: false,
        onlyVoice: false,
      };
      $('#searchInput').value = '';
      $('#sinFilter').value = 'ALL';
      $('#sortSelect').value = 'num_asc';
      $('#onlyVideoToggle').checked = false;
      $('#onlyVoiceToggle').checked = false;
      setRaceFilter('ALL');
    });
  }

  function setRaceFilter(race) {
    state.filters.race = race;
    $$('#raceFilterPills .pill').forEach((p) => {
      p.classList.toggle('active', p.dataset.race === race);
    });
    renderGallery();
  }

  function getFilteredNfts() {
    const f = state.filters;
    let list = state.nfts.filter((n) => {
      if (f.race !== 'ALL' && n.race_group !== f.race) return false;
      if (f.sin !== 'ALL' && n.sin_tag !== f.sin) return false;
      if (f.onlyVideo && !n.video_url) return false;
      if (f.onlyVoice && !n.voice_url) return false;
      if (f.search) {
        const hay = `${n.nft_id} ${n.kuchiuya_name} ${n.historical_or_canon_ref} ${n.albur} ${n.anagram_source} ${n.exact_anagram} ${n.race_clan} ${n.philosophy}`.toLowerCase();
        if (!hay.includes(f.search)) return false;
      }
      return true;
    });

    if (f.sort === 'likes_desc') {
      list = [...list].sort((a, b) => getLikes(b.nft_id) - getLikes(a.nft_id) || a.nft_number - b.nft_number);
    } else if (f.sort === 'random') {
      list = [...list].sort(() => Math.random() - 0.5);
    } else {
      list = [...list].sort((a, b) => a.nft_number - b.nft_number);
    }
    return list;
  }

  function renderGallery() {
    const grid = $('#nftGrid');
    if (!grid) return;
    const items = getFilteredNfts();
    $('#galleryCountLabel').textContent = t('gal_showing_tpl', 'Mostrando {n} de {total} NFTs')
      .replace('{n}', String(items.length))
      .replace('{total}', String(state.nfts.length));

    if (!items.length) {
      grid.innerHTML = `<div class="card-glass" style="grid-column:1/-1;text-align:center">No hay Kuchiuyas con esos filtros. Prueba otra raza o limpia la búsqueda.</div>`;
      return;
    }

    grid.innerHTML = items
      .map(
        (n) => `
      <article class="nft-card" data-id="${escHtml(n.nft_id)}">
        <div class="nft-thumb" data-open="${escHtml(n.nft_id)}">
          <img src="${escHtml(n.image_url)}" alt="${escHtml(n.kuchiuya_name)}" loading="lazy" width="360" height="360" />
          <div class="nft-thumb-badges">
            <span class="badge-nft">#${escHtml(n.num_str)}</span>
            <div class="media-flags">
              ${n.video_url ? '<span class="flag-badge" title="Video FullHD 1080p">🎬 1080p</span>' : ''}
              ${n.voice_url ? '<span class="flag-badge" title="Voz neuronal">🎙️</span>' : ''}
            </div>
          </div>
        </div>
        <div class="nft-body">
          <div class="nft-meta-top">
            <span class="badge-race">${escHtml(n.race_group)}</span>
            <span class="badge-sin">${escHtml(t('sin_' + n.sin_tag, n.sin_tag))}</span>
          </div>
          <h3 class="nft-title" data-open="${escHtml(n.nft_id)}">${escHtml(n.kuchiuya_name)}</h3>
          <div class="nft-anagram-mini" title="${escHtml(n.anagram_source)} ⇄ ${escHtml(n.exact_anagram)}">
            ⇄ ${escHtml(n.exact_anagram)}
          </div>
          <p class="nft-albur-mini">${escHtml(n.albur)}</p>
          <div class="nft-card-foot">
            <button type="button" class="btn-like" data-like="${escHtml(n.nft_id)}">
              👏 <span>${getLikes(n.nft_id)}</span>
            </button>
            <button type="button" class="btn btn-sm btn-outline" data-open="${escHtml(n.nft_id)}">
              ${escHtml(t('card_btn_arc3', 'Ficha ARC-3'))}
            </button>
          </div>
        </div>
      </article>`
      )
      .join('');
  }

  $('#nftGrid')?.addEventListener('click', (e) => {
    const likeBtn = e.target.closest('[data-like]');
    if (likeBtn) {
      likeNft(likeBtn.dataset.like);
      return;
    }
    const openEl = e.target.closest('[data-open]');
    if (openEl) {
      openNftModal(openEl.dataset.open);
    }
  });

  async function likeNft(nftId) {
    state.likes[nftId] = getLikes(nftId) + 1;
    renderGallery();
    renderHeroShowcase();
    if (state.modalNft && state.modalNft.nft_id === nftId) {
      $('#modalLikesCount').textContent = state.likes[nftId];
    }
    try {
      const res = await fetchJson('/api/interact.php', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ action: 'like_nft', nft_id: nftId }),
      });
      if (res && typeof res.likes === 'number') {
        state.likes[nftId] = res.likes;
        renderGallery();
        renderHeroShowcase();
        updateTelemetry({});
        if (state.modalNft && state.modalNft.nft_id === nftId) {
          $('#modalLikesCount').textContent = res.likes;
        }
      }
    } catch (err) {
      console.warn('Error registrando aplauso:', err.message);
    }
  }

  // ===== NFT DETAIL MODAL =====
  function bindModalEvents() {
    $('#modalCloseBtn')?.addEventListener('click', closeNftModal);
    $('#nftModal')?.addEventListener('click', (e) => {
      if (e.target === $('#nftModal')) closeNftModal();
    });
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && !$('#nftModal').classList.contains('hidden')) {
        closeNftModal();
      }
    });

    $('#mTabImg')?.addEventListener('click', () => switchModalMedia('img'));
    $('#mTabVid')?.addEventListener('click', () => switchModalMedia('vid'));

    $$('.modal-subtabs .subtab').forEach((btn) => {
      btn.addEventListener('click', () => {
        $$('.modal-subtabs .subtab').forEach((b) => b.classList.remove('active'));
        btn.classList.add('active');
        const target = btn.dataset.sub;
        $$('.subtab-panel').forEach((p) => p.classList.toggle('active', p.id === `sub-${target}`));
      });
    });

    $('#modalLikeBtn')?.addEventListener('click', () => {
      if (state.modalNft) likeNft(state.modalNft.nft_id);
    });

    $('#modalShareBtn')?.addEventListener('click', async () => {
      if (!state.modalNft) return;
      const url = `${window.location.origin}/#nft-${state.modalNft.nft_id}`;
      try {
        await navigator.clipboard.writeText(url);
        $('#modalShareBtn').textContent = '✓ OK';
        setTimeout(() => { $('#modalShareBtn').textContent = t('modal_share', '🔗 Copiar Enlace'); }, 1800);
      } catch {
        window.location.hash = `nft-${state.modalNft.nft_id}`;
      }
    });

    $('#btnCopyArc3')?.addEventListener('click', async () => {
      const txt = $('#modalArc3Json').textContent;
      if (!txt) return;
      await navigator.clipboard.writeText(txt);
      $('#btnCopyArc3').textContent = '✓ OK';
      setTimeout(() => { $('#btnCopyArc3').textContent = t('modal_copy_json', '📋 Copiar JSON'); }, 1800);
    });
  }

  function switchModalMedia(mode) {
    const img = $('#modalImg');
    const vid = $('#modalVid');
    if (mode === 'vid' && state.modalNft?.video_url) {
      $('#mTabVid').classList.add('active');
      $('#mTabImg').classList.remove('active');
      img.classList.add('hidden');
      vid.classList.remove('hidden');
      if (vid.src !== window.location.origin + state.modalNft.video_url) {
        vid.src = state.modalNft.video_url;
      }
      vid.play().catch(() => {});
    } else {
      $('#mTabImg').classList.add('active');
      $('#mTabVid').classList.remove('active');
      vid.pause();
      vid.classList.add('hidden');
      img.classList.remove('hidden');
    }
  }

  async function openNftModal(nftId) {
    const nft = state.nfts.find((n) => n.nft_id === nftId);
    if (!nft) return;
    state.modalNft = nft;

    $('#modalNftId').textContent = nft.nft_id;
    $('#modalRaceBadge').textContent = nft.race_group;
    $('#modalSinBadge').textContent = nft.sin_archetype;
    $('#modalNftTitle').textContent = nft.kuchiuya_name;
    $('#modalCanonRef').textContent = `Referencia / Linaje: ${nft.historical_or_canon_ref} · ${nft.race_clan}`;
    $('#modalAlbur').textContent = nft.albur;
    $('#modalPsychology').textContent = nft.psychology;
    $('#modalPhilosophy').textContent = nft.philosophy;
    $('#modalLikesCount').textContent = getLikes(nft.nft_id);

    $('#modalImg').src = nft.image_url;
    $('#modalImg').alt = nft.kuchiuya_name;
    $('#modalVid').pause();
    $('#modalVid').removeAttribute('src');

    if (nft.video_url) {
      $('#mTabVid').classList.remove('hidden');
    } else {
      $('#mTabVid').classList.add('hidden');
    }
    switchModalMedia('img');

    const voiceBox = $('#modalVoiceBox');
    const voiceAudio = $('#modalVoiceAudio');
    voiceAudio.pause();
    if (nft.voice_url) {
      voiceAudio.src = nft.voice_url;
      voiceBox.classList.remove('hidden');
    } else {
      voiceAudio.removeAttribute('src');
      voiceBox.classList.add('hidden');
    }

    // Visual anagram breakdown
    const anaChk = checkAnagram(nft.anagram_source, nft.exact_anagram);
    $('#modalAnaCount').textContent = `${anaChk.normA.length} letras · ${anaChk.ok ? '✓ Igualdad exacta' : 'Simetría poética'}`;
    const tilesSrc = anaChk.normA
      .split('')
      .map((c) => `<span class="letter-tile match">${escHtml(c.toUpperCase())}</span>`)
      .join('');
    const tilesDst = anaChk.normB
      .split('')
      .map((c) => `<span class="letter-tile ${anaChk.ok ? 'match' : ''}">${escHtml(c.toUpperCase())}</span>`)
      .join('');
    $('#modalAnaVisual').innerHTML = `
      <div><small>${escHtml(nft.anagram_source)}</small><div class="tiles-box">${tilesSrc}</div></div>
      <div><small>⇄ ${escHtml(nft.exact_anagram)}</small><div class="tiles-box">${tilesDst}</div></div>
    `;

    // Download & JSON ARC-3
    if ($('#modalSeoLink')) {
      $('#modalSeoLink').href = `/nft/${encodeURIComponent(nft.nft_id)}`;
    }
    $('#btnDownloadArc3').href = `/api/arc3.php?id=${encodeURIComponent(nft.nft_id)}&download=1`;
    $('#modalArc3Json').textContent = 'Cargando metadato ARC-3...';
    $('#nftModal').classList.remove('hidden');
    document.body.style.overflow = 'hidden';

    try {
      const arc3 = await fetchJson(`/api/arc3.php?id=${encodeURIComponent(nft.nft_id)}`);
      $('#modalArc3Json').textContent = JSON.stringify(arc3, null, 2);
    } catch {
      $('#modalArc3Json').textContent = JSON.stringify(nft, null, 2);
    }
  }

  function closeNftModal() {
    $('#modalVid').pause();
    $('#modalVoiceAudio').pause();
    $('#nftModal').classList.add('hidden');
    document.body.style.overflow = '';
    if (window.location.hash.startsWith('#nft-')) {
      history.replaceState(null, '', window.location.pathname + window.location.search);
    }
  }

  // ===== ALBUR LABORATORY & CARD FORGE =====
  function bindForgeAndLab() {
    $$('.lab-tab').forEach((tab) => {
      tab.addEventListener('click', () => {
        $$('.lab-tab').forEach((t) => {
          t.classList.remove('active');
          t.setAttribute('aria-selected', 'false');
        });
        tab.classList.add('active');
        tab.setAttribute('aria-selected', 'true');
        const id = tab.dataset.tab;
        $$('.lab-panel').forEach((p) => p.classList.toggle('active', p.id === `tab-${id}`));
      });
    });

    ['#fAlias', '#fName', '#fRace', '#fSin', '#fAnaSrc', '#fAnaDst', '#fAlbur'].forEach((sel) => {
      $(sel)?.addEventListener('input', drawForgeCard);
      $(sel)?.addEventListener('change', drawForgeCard);
    });

    $('#forgeForm')?.addEventListener('submit', async (e) => {
      e.preventDefault();
      const fb = $('#forgeFeedback');
      const btn = $('#btnPublishWall');
      btn.disabled = true;
      fb.textContent = 'Publicando en el Muro de Ariplanteater...';
      try {
        const payload = {
          author_alias: $('#fAlias').value.trim(),
          kuchiuya_name: $('#fName').value.trim(),
          race_group: $('#fRace').value,
          sin_tag: $('#fSin').value,
          anagram_source: $('#fAnaSrc').value.trim(),
          exact_anagram: $('#fAnaDst').value.trim(),
          albur_text: $('#fAlbur').value.trim(),
        };
        const res = await fetchJson('/api/albur_wall.php', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload),
        });
        if (res.ok && res.entry) {
          state.wall.unshift(res.entry);
          renderAlburWall();
          updateTelemetry({ total_albures: state.wall.length });
          fb.style.color = '#7ef7df';
          fb.textContent = '✓ Publicado en el Muro Comunitario.';
        }
      } catch (err) {
        fb.style.color = '#ff9a90';
        fb.textContent = err.message;
      } finally {
        btn.disabled = false;
      }
    });

    $('#btnDownloadCardPng')?.addEventListener('click', () => {
      const canvas = $('#forgeCanvas');
      const link = document.createElement('a');
      const slug = normalizeLetters($('#fName').value || 'kuchiuya') || 'kuchiuya';
      link.download = `KUCHIUYA_FORJA_${slug}.png`;
      link.href = canvas.toDataURL('image/png');
      link.click();
    });

    $('#btnDownloadCustomArc3')?.addEventListener('click', async () => {
      const arc3 = await buildCustomArc3Object();
      const blob = new Blob([JSON.stringify(arc3, null, 2)], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `KUCHIUYA_CUSTOM_ARC3.json`;
      a.click();
      URL.revokeObjectURL(url);
    });

    $('#btnRefreshWall')?.addEventListener('click', refreshLiveState);

    $('#alburWallGrid')?.addEventListener('click', async (e) => {
      const btn = e.target.closest('[data-like-albur]');
      if (!btn) return;
      const alburId = Number(btn.dataset.likeAlbur);
      try {
        const res = await fetchJson('/api/interact.php', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ action: 'like_albur', albur_id: alburId }),
        });
        if (res.ok) {
          const item = state.wall.find((w) => Number(w.id) === alburId);
          if (item) item.aplausos = res.aplausos;
          renderAlburWall();
        }
      } catch (err) {
        console.warn(err.message);
      }
    });

    $('#btnResetForgeAvatar')?.addEventListener('click', () => {
      state.customAvatarImg = null;
      $('#btnResetForgeAvatar').classList.add('hidden');
      drawForgeCard();
    });

    // Anagram Lab listeners
    $('#labAnaA')?.addEventListener('input', updateAnagramLab);
    $('#labAnaB')?.addEventListener('input', updateAnagramLab);
    $('#btnShuffleLetters')?.addEventListener('click', () => {
      const raw = $('#labAnaA').value.trim();
      const words = raw.split(/\s+/).filter(Boolean);
      const chars = normalizeLetters(raw).toUpperCase().split('');
      for (let i = chars.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [chars[i], chars[j]] = [chars[j], chars[i]];
      }
      // Split into playful chunks matching word count
      let idx = 0;
      const out = words.map((w) => {
        const len = normalizeLetters(w).length || 3;
        const slice = chars.slice(idx, idx + len).join('');
        idx += len;
        return slice;
      });
      if (idx < chars.length) out.push(chars.slice(idx).join(''));
      $('#labAnaB').value = out.filter(Boolean).join(' ');
      updateAnagramLab();
    });

    $('#btnLoadCatalogAnagram')?.addEventListener('click', () => {
      if (!state.nfts.length) return;
      const pick = state.nfts[Math.floor(Math.random() * state.nfts.length)];
      $('#labAnaA').value = pick.anagram_source;
      $('#labAnaB').value = pick.exact_anagram;
      updateAnagramLab();
    });
  }

  async function buildCustomArc3Object() {
    const alias = $('#fAlias').value.trim() || 'Anónimo';
    const name = $('#fName').value.trim() || 'Kuchiuya de Ariplanteater';
    const race = $('#fRace').value;
    const sin = $('#fSin').value;
    const src = $('#fAnaSrc').value.trim();
    const dst = $('#fAnaDst').value.trim();
    const albur = $('#fAlbur').value.trim();
    const ana = checkAnagram(src, dst);
    const base = {
      name: `${name} · Edición Forjada`,
      description: `${albur} — Forjado por ${alias} en kuchiuyas.com`,
      image: 'https://kuchiuyas.com/media/nfts/KUCHIUYA-NFT-022.webp',
      image_mimetype: 'image/webp',
      external_url: 'https://kuchiuyas.com/#laboratorio',
      properties: {
        standard: 'ARC-3',
        blockchain: 'Algorand',
        creator_alias: alias,
        race_group: race,
        sin_tag: sin,
        anagram_source: src,
        exact_anagram: dst,
        anagram_verified_math: ana.ok,
        albur_mexicano: albur,
        forged_at: new Date().toISOString(),
      },
    };
    const hash = await sha256Hex(JSON.stringify(base));
    base.properties.sha256_integrity = hash;
    return base;
  }

  function wrapCanvasText(ctx, text, x, y, maxWidth, lineHeight, maxLines = 5) {
    const words = String(text).split(/\s+/);
    let line = '';
    let lines = 0;
    for (let i = 0; i < words.length; i++) {
      const test = line ? `${line} ${words[i]}` : words[i];
      if (ctx.measureText(test).width > maxWidth && line) {
        ctx.fillText(line, x, y);
        line = words[i];
        y += lineHeight;
        lines++;
        if (lines >= maxLines - 1) {
          ctx.fillText(line + '…', x, y);
          return y + lineHeight;
        }
      } else {
        line = test;
      }
    }
    if (line) ctx.fillText(line, x, y);
    return y + lineHeight;
  }

  async function drawForgeCard() {
    const canvas = $('#forgeCanvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    const W = canvas.width;
    const H = canvas.height;

    const alias = $('#fAlias').value.trim() || 'Cronista';
    const name = $('#fName').value.trim() || 'Kuchiuya';
    const race = $('#fRace').value;
    const sin = $('#fSin').value;
    const src = $('#fAnaSrc').value.trim();
    const dst = $('#fAnaDst').value.trim();
    const albur = $('#fAlbur').value.trim();
    const ana = checkAnagram(src, dst);

    const statusEl = $('#forgeAnaStatus');
    if (src && dst) {
      statusEl.textContent = ana.ok
        ? `✓ Anagrama matemático EXACTO (${ana.normA.length} letras)`
        : `⚠ Diferencia de letras: origen (${ana.normA.length}) vs destino (${ana.normB.length})`;
      statusEl.style.color = ana.ok ? '#1ab89d' : '#ff9a90';
    } else {
      statusEl.textContent = 'Opcional: escribe origen y destino para validar anagrama.';
      statusEl.style.color = '#b6a999';
    }

    // Background obsidian gradient
    const bg = ctx.createLinearGradient(0, 0, W, H);
    bg.addColorStop(0, '#1c1420');
    bg.addColorStop(0.55, '#0e0b10');
    bg.addColorStop(1, '#1a0f12');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, W, H);

    // Gold border frame
    ctx.strokeStyle = '#e5b454';
    ctx.lineWidth = 6;
    ctx.strokeRect(24, 24, W - 48, H - 48);
    ctx.strokeStyle = 'rgba(229,180,84,0.35)';
    ctx.lineWidth = 2;
    ctx.strokeRect(38, 38, W - 76, H - 76);

    // Header tags
    ctx.fillStyle = '#e5b454';
    ctx.font = 'bold 20px "JetBrains Mono", monospace';
    ctx.fillText('LOS KUCHIUYAS · ARC-3', 62, 84);

    ctx.fillStyle = '#1ab89d';
    ctx.font = 'bold 18px "JetBrains Mono", monospace';
    ctx.textAlign = 'right';
    ctx.fillText(race.toUpperCase(), W - 62, 84);
    ctx.textAlign = 'left';

    // Emblem Circle + Stylized Kuchiuya Crest
    const cx = W / 2;
    const cy = 285;
    const radGrad = ctx.createRadialGradient(cx, cy, 20, cx, cy, 160);
    radGrad.addColorStop(0, 'rgba(229,180,84,0.34)');
    radGrad.addColorStop(0.7, 'rgba(217,56,41,0.16)');
    radGrad.addColorStop(1, 'rgba(13,11,14,0)');
    ctx.fillStyle = radGrad;
    ctx.beginPath();
    ctx.arc(cx, cy, 160, 0, Math.PI * 2);
    ctx.fill();

    if (state.customAvatarImg) {
      ctx.save();
      ctx.beginPath();
      ctx.arc(cx, cy, 114, 0, Math.PI * 2);
      ctx.closePath();
      ctx.clip();
      ctx.drawImage(state.customAvatarImg, cx - 114, cy - 114, 228, 228);
      ctx.restore();

      ctx.strokeStyle = '#e5b454';
      ctx.lineWidth = 5;
      ctx.beginPath();
      ctx.arc(cx, cy, 118, 0, Math.PI * 2);
      ctx.stroke();
    } else {
      ctx.strokeStyle = '#e5b454';
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.arc(cx, cy, 118, 0, Math.PI * 2);
      ctx.stroke();

      // Ears
      ctx.beginPath();
      ctx.moveTo(cx - 88, cy - 48);
      ctx.lineTo(cx - 108, cy - 118);
      ctx.lineTo(cx - 38, cy - 92);
      ctx.moveTo(cx + 88, cy - 48);
      ctx.lineTo(cx + 108, cy - 118);
      ctx.lineTo(cx + 38, cy - 92);
      ctx.stroke();

      // Snout
      ctx.fillStyle = 'rgba(229, 180, 84, 0.14)';
      ctx.beginPath();
      ctx.ellipse(cx, cy + 20, 66, 46, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();

      // Nostrils & Tusks
      ctx.fillStyle = '#e5b454';
      ctx.beginPath();
      ctx.ellipse(cx - 22, cy + 20, 10, 15, 0, 0, Math.PI * 2);
      ctx.ellipse(cx + 22, cy + 20, 10, 15, 0, 0, Math.PI * 2);
      ctx.fill();

      // Eyes
      ctx.fillStyle = '#f4ece1';
      ctx.beginPath();
      ctx.arc(cx - 45, cy - 38, 10, 0, Math.PI * 2);
      ctx.arc(cx + 45, cy - 38, 10, 0, Math.PI * 2);
      ctx.fill();
    }

    // Character Title
    ctx.textAlign = 'center';
    ctx.fillStyle = '#f4ece1';
    ctx.font = 'bold 34px "Fraunces", Georgia, serif';
    wrapCanvasText(ctx, name, cx, 468, W - 120, 40, 2);

    // Sin badge
    ctx.fillStyle = '#ff8e83';
    ctx.font = '600 20px "Space Grotesk", sans-serif';
    ctx.fillText(`Arquetipo: ${sin}`, cx, 550);

    // Anagram line
    if (src && dst) {
      ctx.fillStyle = ana.ok ? '#1ab89d' : '#ffd67c';
      ctx.font = 'bold 18px "JetBrains Mono", monospace';
      ctx.fillText(`${src.toUpperCase()} ⇄ ${dst.toUpperCase()}`, cx, 592);
    }

    // Albur quote box
    ctx.fillStyle = 'rgba(255,255,255,0.04)';
    ctx.fillRect(62, 620, W - 124, 195);
    ctx.strokeStyle = 'rgba(229,180,84,0.35)';
    ctx.lineWidth = 1.5;
    ctx.strokeRect(62, 620, W - 124, 195);

    ctx.fillStyle = '#f4ece1';
    ctx.font = 'italic 24px "Fraunces", Georgia, serif';
    wrapCanvasText(ctx, albur, cx, 668, W - 170, 32, 4);

    // Footer Seal
    const hash = await sha256Hex(`${alias}|${name}|${albur}`);
    $('#forgeShaPreview').textContent = `SHA-256: ${hash.slice(0, 12)}…`;

    ctx.textAlign = 'left';
    ctx.fillStyle = '#b6a999';
    ctx.font = '16px "Space Grotesk", sans-serif';
    ctx.fillText(`Forjado por: ${alias}`, 62, 868);
    ctx.fillStyle = '#1ab89d';
    ctx.font = '14px "JetBrains Mono", monospace';
    ctx.fillText(`SHA-256: ${hash.slice(0, 28)}…`, 62, 898);

    ctx.textAlign = 'right';
    ctx.fillStyle = '#e5b454';
    ctx.font = 'bold 16px "JetBrains Mono", monospace';
    ctx.fillText('kuchiuyas.com', W - 62, 898);
    ctx.textAlign = 'left';
  }

  function renderAlburWall() {
    const grid = $('#alburWallGrid');
    if (!grid) return;
    if (!state.wall.length) {
      grid.innerHTML = `<div class="wall-card">Aún no hay albures en el muro. ¡Sé el primero en forjar uno!</div>`;
      return;
    }
    grid.innerHTML = state.wall
      .map(
        (w) => `
      <article class="wall-card">
        <div class="wall-card-top">
          <span class="badge-race">${escHtml(w.race_group)}</span>
          ${Number(w.anagram_verified) === 1 ? '<span class="mono-badge">⇄ Anagrama Exacto</span>' : `<span class="badge-sin">${escHtml(w.sin_tag)}</span>`}
        </div>
        <h4>${escHtml(w.kuchiuya_name)}</h4>
        ${w.anagram_source && w.exact_anagram ? `<div class="nft-anagram-mini">${escHtml(w.anagram_source)} ⇄ ${escHtml(w.exact_anagram)}</div>` : ''}
        <p class="wall-albur">${escHtml(w.albur_text)}</p>
        <div class="wall-foot">
          <span>Por: <strong>${escHtml(w.author_alias)}</strong></span>
          <button type="button" class="btn-like" data-like-albur="${Number(w.id)}">
            👏 ${Number(w.aplausos)}
          </button>
        </div>
      </article>`
      )
      .join('');
  }

  function updateAnagramLab() {
    const a = $('#labAnaA')?.value || '';
    const b = $('#labAnaB')?.value || '';
    const res = checkAnagram(a, b);

    const countMap = (str) => {
      const m = {};
      for (const ch of str) m[ch] = (m[ch] || 0) + 1;
      return m;
    };
    const mA = countMap(res.normA);
    const mB = countMap(res.normB);

    const usedB = { ...mB };
    const tilesA = res.normA
      .split('')
      .map((ch) => {
        const match = usedB[ch] > 0;
        if (match) usedB[ch]--;
        return `<span class="letter-tile ${match ? 'match' : 'miss'}">${escHtml(ch.toUpperCase())}</span>`;
      })
      .join('');

    const usedA = { ...mA };
    const tilesB = res.normB
      .split('')
      .map((ch) => {
        const match = usedA[ch] > 0;
        if (match) usedA[ch]--;
        return `<span class="letter-tile ${match ? 'match' : 'miss'}">${escHtml(ch.toUpperCase())}</span>`;
      })
      .join('');

    $('#labTilesA').innerHTML = tilesA || '<span style="color:#b6a999">Escribe letras...</span>';
    $('#labTilesB').innerHTML = tilesB || '<span style="color:#b6a999">Escribe letras...</span>';

    const verdict = $('#labAnaVerdict');
    if (res.ok) {
      verdict.className = 'anagram-verdict ok';
      verdict.textContent = `✓ ANAGRAMA MATEMÁTICO EXACTO · ${res.normA.length} letras idénticas`;
      $('#labAnaDiff').textContent = 'Todas las letras coinciden en multiconjunto sin importar tildes o espacios.';
    } else {
      verdict.className = 'anagram-verdict bad';
      verdict.textContent = `✗ Aún no es anagrama exacto · Origen: ${res.normA.length} letras | Propuesto: ${res.normB.length} letras`;
      const missing = [];
      const extra = [];
      const allKeys = new Set([...Object.keys(mA), ...Object.keys(mB)]);
      allKeys.forEach((k) => {
        const diff = (mA[k] || 0) - (mB[k] || 0);
        if (diff > 0) missing.push(`${k.toUpperCase()}×${diff}`);
        if (diff < 0) extra.push(`${k.toUpperCase()}×${-diff}`);
      });
      $('#labAnaDiff').textContent = `Faltan en destino: [${missing.join(', ') || 'ninguna'}] · Sobran en destino: [${extra.join(', ') || 'ninguna'}]`;
    }
  }

  // ===== IMPACT ANATOCISM CALCULATOR =====
  function bindImpactCalculator() {
    ['#calcCap', '#calcRate', '#calcMonths', '#calcFee'].forEach((sel) => {
      $(sel)?.addEventListener('input', updateImpactCalc);
    });
    updateImpactCalc();
  }

  function updateImpactCalc() {
    const cap = Number($('#calcCap')?.value || 50000);
    const rateAnnual = Number($('#calcRate')?.value || 18);
    const months = Number($('#calcMonths')?.value || 36);
    const feeMonthlyPct = Number($('#calcFee')?.value || 1.5);

    $('#calcCapVal').textContent = `${cap.toLocaleString('es-BO')} Bs.`;
    $('#calcRateVal').textContent = `${rateAnnual}%`;
    $('#calcMonthsVal').textContent = `${months} meses`;
    $('#calcFeeVal').textContent = `${feeMonthlyPct.toFixed(2)}% / mes`;

    const years = months / 12;
    const simpleTotal = Math.round(cap * (1 + (rateAnnual / 100) * years));
    const effMonthly = rateAnnual / 100 / 12 + feeMonthlyPct / 100;
    const compoundTotal = Math.round(cap * Math.pow(1 + effMonthly, months));
    const diff = Math.max(0, compoundTotal - simpleTotal);

    $('#calcSimpleTotal').textContent = `${simpleTotal.toLocaleString('es-BO')} Bs.`;
    $('#calcCompoundTotal').textContent = `${compoundTotal.toLocaleString('es-BO')} Bs.`;
    $('#calcDiffVal').textContent = `+${diff.toLocaleString('es-BO')} Bs.`;

    const simplePct = Math.min(100, Math.round((simpleTotal / Math.max(compoundTotal, 1)) * 100));
    $('#calcSimpleBar').style.width = `${simplePct}%`;
    $('#calcCompoundBar').style.width = '100%';
  }

  // ===== MULTI-CHAIN DASHBOARD & LIVE VERIFIER =====
  function bindMultiChainDashboard() {
    $('#chainFilterPills')?.addEventListener('click', (e) => {
      const btn = e.target.closest('button[data-chain]');
      if (!btn) return;
      state.chainFilter = btn.dataset.chain;
      $$('#chainFilterPills .pill').forEach((p) => p.classList.toggle('active', p === btn));
      renderMultiChainGrid();
    });

    $('#btnVerifyChains')?.addEventListener('click', () => verifyChainsOnChain(true));

    $('#multichainGrid')?.addEventListener('click', async (e) => {
      const copyBtn = e.target.closest('[data-copy-addr]');
      if (copyBtn) {
        await navigator.clipboard.writeText(copyBtn.dataset.copyAddr);
        copyBtn.textContent = '✓ Copiado';
        setTimeout(() => { copyBtn.textContent = '📋 Copiar'; }, 1500);
        return;
      }
      const mmBtn = e.target.closest('[data-add-metamask]');
      if (mmBtn) {
        if (!window.ethereum) {
          mmBtn.textContent = 'MetaMask no detectado';
          setTimeout(() => { mmBtn.textContent = '🦊 Agregar a MetaMask'; }, 2200);
          return;
        }
        try {
          await window.ethereum.request({
            method: 'wallet_watchAsset',
            params: {
              type: 'ERC20',
              options: {
                address: '0x21b227d8085B4522805b6A6Dc838e1A8206bAa91',
                symbol: 'Kuchi',
                decimals: 18,
              },
            },
          });
          mmBtn.textContent = '✓ Agregado';
        } catch {
          mmBtn.textContent = 'Cancelado';
        }
        setTimeout(() => { mmBtn.textContent = '🦊 Agregar a MetaMask'; }, 2200);
        return;
      }

      const flowBtn = e.target.closest('[data-connect-flow]');
      if (flowBtn) {
        const statusEl = $('#flowWalletStatus');
        if (!window.ethereum) {
          if (statusEl) {
            statusEl.textContent = 'Instala Flow Wallet o MetaMask para conectar a Flow EVM (Chain ID 747).';
            statusEl.style.color = '#ffd67c';
          }
          return;
        }
        flowBtn.disabled = true;
        try {
          try {
            await window.ethereum.request({
              method: 'wallet_switchEthereumChain',
              params: [{ chainId: '0x2eb' }],
            });
          } catch (switchErr) {
            if (switchErr && switchErr.code === 4902) {
              await window.ethereum.request({
                method: 'wallet_addEthereumChain',
                params: [{
                  chainId: '0x2eb',
                  chainName: 'Flow EVM Mainnet',
                  nativeCurrency: { name: 'FLOW', symbol: 'FLOW', decimals: 18 },
                  rpcUrls: ['https://mainnet.evm.nodes.onflow.org'],
                  blockExplorerUrls: ['https://evm.flowscan.io'],
                }],
              });
            } else {
              throw switchErr;
            }
          }
          const accounts = await window.ethereum.request({ method: 'eth_requestAccounts' });
          const acc = accounts?.[0];
          if (acc) {
            const hexBal = await window.ethereum.request({ method: 'eth_getBalance', params: [acc, 'latest'] });
            const flowBal = (parseInt(hexBal, 16) / 1e18).toFixed(4);
            const shortAcc = `${acc.slice(0, 6)}…${acc.slice(-4)}`;
            if (statusEl) {
              statusEl.textContent = `✓ Conectado a Flow EVM (747): ${shortAcc} · ${flowBal} FLOW`;
              statusEl.style.color = '#1ab89d';
            }
            flowBtn.textContent = `✓ Flow (${shortAcc})`;
          }
        } catch (err) {
          if (statusEl) {
            statusEl.textContent = err?.message || 'Conexión a Flow EVM cancelada.';
            statusEl.style.color = '#ff9a90';
          }
        } finally {
          flowBtn.disabled = false;
        }
        return;
      }

      const simFlowBtn = e.target.closest('[data-sim-flow]');
      if (simFlowBtn) {
        if ($('#simChain')) {
          $('#simChain').value = 'flow';
          updateSimOutput();
          $('#simChain').scrollIntoView({ behavior: 'smooth', block: 'center' });
        }
      }
    });
  }

  async function verifyChainsOnChain(force) {
    const badge = $('#chainLiveStatus');
    const btn = $('#btnVerifyChains');
    if (badge) badge.textContent = 'Consultando RPCs MainNet...';
    if (btn) btn.disabled = true;
    try {
      const res = await fetchJson(`/api/chain_verify.php${force ? '?refresh=1' : ''}`);
      if (res && res.ok && res.tokens) {
        state.chainLive = res.tokens;
        renderMultiChainGrid();
        if (badge) {
          badge.textContent = `✓ ${res.live_count || Object.keys(res.tokens).length} activos verificados On-Chain`;
        }
      }
    } catch {
      if (badge) badge.textContent = 'Datos base verificados (RPC en espera)';
    } finally {
      if (btn) btn.disabled = false;
    }
  }

  function renderMultiChainGrid() {
    const grid = $('#multichainGrid');
    if (!grid) return;
    const list = state.multichain.filter((item) => state.chainFilter === 'ALL' || item.chain === state.chainFilter);
    grid.innerHTML = list
      .map((item) => {
        const live = state.chainLive[item.id];
        const supplyText = live?.supply_formatted || item.verified_supply;
        const livePill = live?.live
          ? '<span class="mono-badge" style="font-size:0.66rem;">✓ On-Chain Live</span>'
          : `<span class="badge-nft">${escHtml(item.chain_badge)}</span>`;
        return `
      <article class="chain-card">
        <div class="chain-card-head">
          <span class="chain-symbol">${escHtml(item.symbol)} · ${escHtml(item.standard)}</span>
          ${livePill}
        </div>
        <h3>${escHtml(item.name)}</h3>
        <div class="chain-address-box">
          <code title="${escHtml(item.address)}">${escHtml(item.address)}</code>
          <button type="button" class="btn btn-sm btn-outline" style="padding:0.22rem 0.55rem;font-size:0.72rem;" data-copy-addr="${escHtml(item.address)}">${escHtml(t('mc_copy', '📋 Copiar'))}</button>
        </div>
        <div class="chain-supply-row">
          <span>Supply (${escHtml(item.decimals)} dec):</span>
          <strong>${escHtml(supplyText)}</strong>
        </div>
        <p class="chain-card-desc">${escHtml(item.description)}</p>
        <div class="chain-card-actions">
          <a href="${escHtml(item.explorer_url)}" target="_blank" rel="noopener noreferrer" class="btn btn-sm btn-outline">${escHtml(t('mc_explorer', '🔍 Explorador'))}</a>
          <a href="${escHtml(item.dex_url)}" target="_blank" rel="noopener noreferrer" class="btn btn-sm btn-gold">💱 ${escHtml(item.dex_label)}</a>
          ${item.metamask_compatible ? `<button type="button" class="btn btn-sm btn-jade" data-add-metamask="1">${escHtml(t('mc_add_mm', '🦊 Agregar a MetaMask'))}</button>` : ''}
          ${item.flow_connect ? `<button type="button" class="btn btn-sm btn-jade" data-connect-flow="1">${escHtml(t('mc_connect_flow', '🌊 Conectar Flow EVM (747)'))}</button><button type="button" class="btn btn-sm btn-outline" data-sim-flow="1">${escHtml(t('mc_sim_flow', '📜 Simular Flow'))}</button>` : ''}
        </div>
        ${item.flow_connect ? '<div id="flowWalletStatus" style="font-family:var(--font-mono);font-size:0.74rem;color:var(--muted);"></div>' : ''}
      </article>`;
      })
      .join('');
  }

  // ===== GOVERNANCE, ACCREDITATIONS, ROADMAP & WHITE PAPER =====
  function bindGovernanceHub() {
    $('#govTabPills')?.addEventListener('click', (e) => {
      const btn = e.target.closest('button[data-gov-tab]');
      if (!btn) return;
      state.govTab = btn.dataset.govTab;
      $$('#govTabPills .pill').forEach((p) => {
        const active = p === btn;
        p.classList.toggle('active', active);
        p.setAttribute('aria-selected', active ? 'true' : 'false');
      });
      renderGovernanceHub();
    });

    $('#btnAuditEcosystem')?.addEventListener('click', () => runEcosystemAudit(true));
  }

  async function runEcosystemAudit(force) {
    const badge = $('#ecoAuditBadge');
    const btn = $('#btnAuditEcosystem');
    if (btn) btn.disabled = true;
    if (badge) badge.textContent = force ? 'Auditando SSL/HTTP...' : 'Verificando ecosistema...';
    try {
      const data = await fetchJson(`/api/ecosystem_audit.php${force ? '?refresh=1' : ''}`);
      if (data && data.ok) {
        state.ecoAudit = data;
        if (badge) {
          badge.textContent = `✓ ${data.online_count}/${data.total_domains} HTTPS/SSL OK`;
        }
        renderGovernanceHub();
      }
    } catch {
      if (badge) badge.textContent = 'Manifiesto local acreditado';
    } finally {
      if (btn) btn.disabled = false;
    }
  }

  function renderGovernanceHub() {
    const stage = $('#govStage');
    const g = state.governance;
    if (!stage || !g) return;

    if (state.govTab === 'accreditations') {
      const accredCards = (g.accreditations || [])
        .map(
          (a) => `
        <article class="gov-card card-glass">
          <div class="gov-card-head">
            <span class="eco-tag">${escHtml(a.category)}</span>
            <span class="status-pill status-done">${escHtml(a.status)}</span>
          </div>
          <h3>${escHtml(a.title)}</h3>
          <p>${escHtml(a.detail)}</p>
          <a href="${escHtml(a.verify_url)}" target="_blank" rel="noopener noreferrer" class="btn btn-sm btn-outline">${escHtml(a.verify_label)} →</a>
        </article>`
        )
        .join('');

      const auditNodes = state.ecoAudit?.nodes || [];
      const nodesStrip = auditNodes.length
        ? `
        <div class="eco-audit-box card-glass">
          <div class="eco-audit-head">
            <strong>Auditoría HTTPS / Certificados SSL en Vivo (${escHtml(state.ecoAudit.online_count)}/${escHtml(state.ecoAudit.total_domains)} activos)</strong>
            <small>ARC-3 verificados: ${escHtml(state.ecoAudit.standards?.arc3_nfts_count ?? 54)} · security.txt: ${state.ecoAudit.standards?.security_txt ? 'OK' : '—'}</small>
          </div>
          <div class="eco-audit-grid">
            ${auditNodes
              .map(
                (n) => `
              <a class="eco-audit-node ${n.healthy ? 'ok' : 'warn'}" href="${escHtml(n.url)}" target="_blank" rel="noopener noreferrer">
                <span>${n.healthy ? '🟢' : '🟡'} ${escHtml(n.name)}</span>
                <small>HTTP ${escHtml(n.http_code)} · ${n.ssl_valid ? 'SSL OK' : 'SSL?'} · ${escHtml(n.latency_ms)} ms</small>
              </a>`
              )
              .join('')}
          </div>
        </div>`
        : '';

      stage.innerHTML = `<div class="gov-grid">${accredCards}</div>${nodesStrip}`;
      return;
    }

    if (state.govTab === 'roadmap') {
      stage.innerHTML = `
        <div class="roadmap-timeline">
          ${(g.roadmap || [])
            .map(
              (r) => `
            <article class="roadmap-item card-glass">
              <div class="gov-card-head">
                <span class="eco-tag">${escHtml(r.phase)}</span>
                <span class="status-pill status-${escHtml(r.status_key)}">${escHtml(r.status)}</span>
              </div>
              <h3>${escHtml(r.title)}</h3>
              <p>${escHtml(r.summary)}</p>
            </article>`
            )
            .join('')}
        </div>`;
      return;
    }

    if (state.govTab === 'whitepaper') {
      stage.innerHTML = `
        <div class="wp-intro card-glass">
          <div>
            <span class="eco-tag">WHITE PAPER v${escHtml(g.version)} · ${escHtml(g.updated_at)}</span>
            <h3>${escHtml(g.whitepaper?.subtitle || '')}</h3>
            ${g.whitepaper?.founding_maxim ? `<p style="margin:0.45rem 0 0;color:var(--gold);font-style:italic;font-size:0.9rem;">«${escHtml(g.whitepaper.founding_maxim)}»</p>` : ''}
          </div>
          <a href="/whitepaper.html" target="_blank" rel="noopener noreferrer" class="btn btn-sm btn-gold">Abrir Versión Completa Imprimible (PDF) →</a>
        </div>
        <div class="gov-grid">
          ${(g.whitepaper?.chapters || [])
            .map(
              (c) => `
            <article class="gov-card card-glass">
              <span class="eco-tag">Capítulo ${escHtml(c.num)}</span>
              <h3>${escHtml(c.title)}</h3>
              <p>${escHtml(c.body)}</p>
              <a href="/whitepaper.html#${escHtml(c.id)}" target="_blank" rel="noopener noreferrer" class="btn btn-sm btn-outline">Leer en White Paper →</a>
            </article>`
            )
            .join('')}
        </div>`;
      return;
    }

    if (state.govTab === 'dao') {
      const gov = g.governance || {};
      stage.innerHTML = `
        <div class="dao-chambers">
          ${(gov.chambers || [])
            .map(
              (ch) => `
            <article class="gov-card card-glass">
              <div class="gov-card-head">
                <span class="eco-tag">${escHtml(gov.council_name)}</span>
                <span class="status-pill status-active">${escHtml(ch.weight)}</span>
              </div>
              <h3>${escHtml(ch.name)}</h3>
              <p>${escHtml(ch.scope)}</p>
            </article>`
            )
            .join('')}
        </div>
        <div class="gov-grid" style="margin-top:1rem;">
          ${(gov.kip_process || [])
            .map(
              (k) => `
            <article class="gov-card card-glass">
              <span class="eco-tag">Flujo KIP</span>
              <h3>${escHtml(k.step)}</h3>
              <p>${escHtml(k.desc)}</p>
            </article>`
            )
            .join('')}
        </div>
        <div class="card-glass veto-banner">
          <strong>🛡️ Veto de Integridad:</strong>
          <span>${escHtml(gov.integrity_veto)}</span>
        </div>`;
    }
  }

  // ===== MULTI-CHAIN TOKENIZATION SIMULATOR (ALGORAND + SOLANA + BNB SMART CHAIN) =====
  function bindTokenSimulator() {
    ['#simChain', '#simCollectionName', '#simSupply', '#simRoyalty', '#simTreasury', '#simPrice'].forEach((sel) => {
      $(sel)?.addEventListener('input', updateSimOutput);
      $(sel)?.addEventListener('change', updateSimOutput);
    });
    $('#btnCopySimArc3')?.addEventListener('click', async () => {
      await navigator.clipboard.writeText($('#simJsonPreview').textContent);
      $('#btnCopySimArc3').textContent = '✓ OK';
      setTimeout(() => { $('#btnCopySimArc3').textContent = t('sim_copy_btn', '📋 Copiar JSON'); }, 1800);
    });
  }

  async function updateSimOutput() {
    const chain = $('#simChain')?.value || 'algorand';
    const colName = $('#simCollectionName')?.value.trim() || 'Los Kuchiuyas Multi-Chain';
    const supply = Number($('#simSupply')?.value || 45);
    const royalty = Number($('#simRoyalty')?.value || 8);
    const treasury = Number($('#simTreasury')?.value || 15);
    const price = Number($('#simPrice')?.value || 25);

    const isSol = chain === 'solana';
    const isBsc = chain === 'bsc';
    const isFlow = chain === 'flow';
    const unit = isSol ? 'SOL' : isBsc ? 'BNB' : isFlow ? 'FLOW' : 'ALGO';
    const factor = isSol ? 0.015 : isBsc ? 0.004 : isFlow ? 0.06 : 1;
    const displayPrice = factor === 1 ? price : Math.max(0.05, +(price * factor).toFixed(2));
    const capVal = factor === 1 ? supply * price : +(supply * displayPrice).toFixed(2);

    $('#simSupplyVal').textContent = supply;
    $('#simRoyaltyVal').textContent = `${royalty}%`;
    $('#simTreasuryVal').textContent = `${treasury}%`;
    $('#simPriceLabel').textContent = `Precio Base por Pieza (${unit})`;
    $('#simPriceVal').textContent = `${displayPrice} ${unit}`;
    $('#simMarketCap').textContent = `${capVal.toLocaleString('es-BO')} ${unit}`;
    $('#simFeeVal').textContent = isSol ? '~0.000005 SOL' : isBsc ? '~0.0005 BNB' : isFlow ? '~0.0001 FLOW' : '0.001 ALGO';
    $('#simFinalityVal').textContent = isSol ? '~0.4 seg' : isBsc ? '~3.0 seg' : isFlow ? '~1.0 seg' : '~3.3 seg';
    $('#simOutTitle').textContent = isSol
      ? 'Manifiesto Solana SPL / Metaplex + SHA-256'
      : isBsc
        ? 'Manifiesto BNB Smart Chain BEP-20 / ERC-721 + SHA-256'
        : isFlow
          ? 'Manifiesto Flow MainNet (EVM 747 & Cadence) + SHA-256'
          : 'Manifiesto Algorand ARC-3 + SHA-256 en Vivo';

    let manifest;
    if (isSol) {
      manifest = {
        name: colName,
        symbol: 'KUCHI',
        standard: 'SPL-Token / Metaplex Token Metadata',
        blockchain: 'Solana MainNet',
        ecosystem_mints: {
          kuchiuyas_coin: 'J36yDUPw3VNU4bpZdYaQ19bHFur3TnxbbBQqoKxu57Cd',
          bivoras_molin: 'GbSfQRUZJAN2FLi5vMVsPn8LyeJAV7dVMrvMSiuVd8wp',
          VASER: 'FrsW6JC2Em2iEjNyKtEmFpw5jRdjcuZ1Gbx4kAK4xX1S',
          LIPO: 'CfgECJCqVyCe6d9XouaReA7c9nJ2oNeCGCAjN6Jn1AZh',
          chave_guera: '3JaHy92QMnXuaQ63toKjMQVnGFP1ttpYFBi2HfDtGEDd',
          GS: 'A1keUDicm5qfjipjjwhabK5eQtvBKkcdWGvDXMqvbZ3w',
        },
        supply,
        decimals: 0,
        seller_fee_basis_points: royalty * 100,
        community_treasury_pct: treasury,
        mint_price_sol: displayPrice,
        external_url: 'https://kuchiuyas.com/#tokenizacion',
      };
    } else if (isBsc) {
      manifest = {
        name: colName,
        symbol: 'Kuchi',
        standard: 'BEP-20 / ERC-721 (EVM Chain ID 56)',
        blockchain: 'BNB Smart Chain MainNet',
        kuchicoin_bep20_contract: '0x21b227d8085B4522805b6A6Dc838e1A8206bAa91',
        supply,
        royalty_bps: royalty * 100,
        community_treasury_pct: treasury,
        mint_price_bnb: displayPrice,
        dex: 'PancakeSwap V2/V3',
        external_url: 'https://kuchiuyas.com/#tokenizacion',
      };
    } else if (isFlow) {
      manifest = {
        name: colName,
        symbol: 'FLOW',
        blockchain: 'Flow MainNet',
        chain_id: 747,
        chain_hex: '0x2eb',
        evm_rpc: 'https://mainnet.evm.nodes.onflow.org',
        cadence_access_node: 'https://rest-mainnet.onflow.org',
        fcl_discovery: 'https://fcl-discovery.onflow.org/authn',
        standards: ['Flow EVM ERC-721', 'Cadence NonFungibleToken + MetadataViews.Display'],
        supply,
        royalty_pct: royalty,
        community_treasury_pct: treasury,
        mint_price_flow: displayPrice,
        external_url: 'https://kuchiuyas.com/#tokenizacion',
      };
    } else {
      manifest = {
        name: colName,
        unitName: 'KUCHI',
        total: supply,
        decimals: 0,
        standard: 'ARC-3',
        blockchain: 'Algorand MainNet',
        panas_asa: 2970786979,
        nfd_assets: ['kuchiuyas.algo (2611660553)', 'kuchicoin.algo (2609963448)', 'vaser.algo (2614605476)'],
        royalty_pct: royalty,
        community_treasury_pct: treasury,
        mint_price_algo: displayPrice,
        external_url: 'https://kuchiuyas.com/#tokenizacion',
      };
    }
    const jsonStr = JSON.stringify(manifest, null, 2);
    $('#simJsonPreview').textContent = jsonStr;
    const hash = await sha256Hex(jsonStr);
    $('#simShaHash').textContent = hash;
  }

  // ===== JUKEBOX SUNO AI & CINEMATECA =====
  function bindJukebox() {
    const audio = $('#globalAudio');
    const seek = $('#jbSeek');
    const vol = $('#jbVolume');

    $('#jbPlayPause')?.addEventListener('click', () => {
      if (state.isPlaying) {
        audio.pause();
      } else {
        playTrack(state.audioIndex, true);
      }
    });
    $('#jbPrev')?.addEventListener('click', () => {
      const idx = (state.audioIndex - 1 + state.tracks.length) % state.tracks.length;
      playTrack(idx, true);
    });
    $('#jbNext')?.addEventListener('click', () => {
      const idx = (state.audioIndex + 1) % state.tracks.length;
      playTrack(idx, true);
    });

    $('#miniToggle')?.addEventListener('click', () => {
      if (state.isPlaying) audio.pause();
      else playTrack(state.audioIndex, true);
    });
    $('#miniPrev')?.addEventListener('click', () => $('#jbPrev').click());
    $('#miniNext')?.addEventListener('click', () => $('#jbNext').click());
    $('#miniClose')?.addEventListener('click', () => {
      audio.pause();
      $('#miniPlayer').classList.add('hidden');
    });

    vol?.addEventListener('input', (e) => {
      audio.volume = Number(e.target.value);
    });
    seek?.addEventListener('input', (e) => {
      if (audio.duration) {
        audio.currentTime = (Number(e.target.value) / 100) * audio.duration;
      }
    });

    audio.addEventListener('play', () => {
      state.isPlaying = true;
      $('#jbPlayPause').textContent = t('jb_pause', '⏸ Pausar');
      $('#miniToggle').textContent = '⏸';
      $('#miniPlayer').classList.remove('hidden');
      initVisualizer();
    });

    audio.addEventListener('pause', () => {
      state.isPlaying = false;
      $('#jbPlayPause').textContent = t('jb_play', '▶ Reproducir');
      $('#miniToggle').textContent = '▶';
    });

    audio.addEventListener('ended', () => {
      $('#jbNext').click();
    });

    audio.addEventListener('timeupdate', () => {
      $('#jbTimeCur').textContent = formatTime(audio.currentTime);
      $('#jbTimeDur').textContent = formatTime(audio.duration);
      if (audio.duration) {
        seek.value = Math.round((audio.currentTime / audio.duration) * 100);
      }
    });

    $('#btnPlayTrailer')?.addEventListener('click', () => {
      const vid = $('#cinemaVideo');
      $('#cinemaTitle').textContent = 'Tráiler Oficial · Universo Los Kuchiuyas (16:9)';
      vid.src = '/media/videos/trailer-oficial-los-kuchiuyas.mp4';
      vid.poster = '/media/nfts/KUCHIUYA-NFT-022.webp';
      vid.play().catch(() => {});
      $$('.cinema-thumb-btn').forEach((b) => b.classList.remove('active'));
      $$('.cinema-feat-btn').forEach((b) =>
        b.classList.toggle('active', b.dataset.featId === 'trailer-oficial-los-kuchiuyas')
      );
    });

    drawVisualizerLoop();
  }

  function renderTrackList() {
    const ul = $('#jbTrackList');
    if (!ul) return;
    ul.innerHTML = state.tracks
      .map(
        (t, i) => `
      <li class="track-item ${i === state.audioIndex ? 'active' : ''}" data-track-idx="${i}">
        <div>
          <strong>${escHtml(t.title)}</strong>
          <small>${escHtml(t.subtitle)}</small>
        </div>
        <span class="track-dur">${escHtml(t.duration)}</span>
      </li>`
      )
      .join('');

    ul.onclick = (e) => {
      const li = e.target.closest('li[data-track-idx]');
      if (!li) return;
      playTrack(Number(li.dataset.trackIdx), true);
    };

    if (state.tracks[0]) {
      $('#jbTrackTitle').textContent = state.tracks[0].title;
      $('#jbTrackSub').textContent = state.tracks[0].subtitle;
      $('#jbTrackBpm').textContent = state.tracks[0].bpm;
      $('#jbTimeDur').textContent = state.tracks[0].duration;
    }
  }

  function playTrack(idx, autoPlay) {
    const tr = state.tracks[idx];
    if (!tr) return;
    state.audioIndex = idx;
    const audio = $('#globalAudio');
    const targetSrc = window.location.origin + tr.audio_url;
    if (audio.src !== targetSrc) {
      audio.src = tr.audio_url;
    }
    $('#jbTrackTitle').textContent = tr.title;
    $('#jbTrackSub').textContent = tr.subtitle;
    $('#jbTrackBpm').textContent = tr.bpm;
    $('#miniTitle').textContent = tr.title;
    $$('#jbTrackList .track-item').forEach((li, i) => li.classList.toggle('active', i === idx));
    if (autoPlay) {
      audio.play().catch(() => {});
    }
  }

  function initVisualizer() {
    if (state.audioCtx) {
      if (state.audioCtx.state === 'suspended') state.audioCtx.resume().catch(() => {});
      return;
    }
    try {
      const Ctx = window.AudioContext || window.webkitAudioContext;
      if (!Ctx) return;
      const ctx = new Ctx();
      const src = ctx.createMediaElementSource($('#globalAudio'));
      const analyser = ctx.createAnalyser();
      analyser.fftSize = 64;
      src.connect(analyser);
      analyser.connect(ctx.destination);
      state.audioCtx = ctx;
      state.analyser = analyser;
      state.dataArray = new Uint8Array(analyser.frequencyBinCount);
    } catch {
      // Fallback procedural animation continues smoothly
    }
  }

  function drawVisualizerLoop() {
    const canvas = $('#audioVisualizer');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    let phase = 0;

    function frame() {
      requestAnimationFrame(frame);
      const W = canvas.width;
      const H = canvas.height;
      ctx.fillStyle = '#08060a';
      ctx.fillRect(0, 0, W, H);

      const bars = 32;
      const barW = (W - 24) / bars;
      let freqs = null;
      if (state.analyser && state.isPlaying) {
        state.analyser.getByteFrequencyData(state.dataArray);
        freqs = state.dataArray;
      }

      phase += state.isPlaying ? 0.08 : 0.015;
      for (let i = 0; i < bars; i++) {
        let val;
        if (freqs && freqs[i] > 0) {
          val = freqs[i] / 255;
        } else if (state.isPlaying) {
          val = 0.28 + 0.55 * Math.abs(Math.sin(phase + i * 0.42));
        } else {
          val = 0.08 + 0.06 * Math.sin(phase + i * 0.5);
        }
        const bh = Math.max(4, val * (H - 18));
        const x = 12 + i * barW;
        const y = H - 8 - bh;
        ctx.fillStyle = i % 3 === 0 ? '#1ab89d' : i % 5 === 0 ? '#d93829' : '#e5b454';
        ctx.fillRect(x, y, Math.max(4, barW - 4), bh);
      }
    }
    frame();
  }

  function renderFeaturedVideos() {
    const feat = $('#cinemaFeatured');
    if (!feat) return;
    feat.innerHTML = state.videos
      .map(
        (v, idx) => `
      <button type="button" class="cinema-feat-btn ${idx === 0 ? 'active' : ''}" data-feat-id="${escHtml(v.id)}">
        <div class="cinema-feat-thumb">
          <img src="${escHtml(v.poster_url)}" alt="${escHtml(v.title)}" loading="lazy" />
          <span class="cinema-feat-dur">${escHtml(v.duration)}</span>
        </div>
        <div class="cinema-feat-info">
          <span class="cinema-feat-badge">${escHtml(v.badge)}</span>
          <strong>${escHtml(v.title)}</strong>
          <small>${escHtml(v.subtitle)}</small>
        </div>
      </button>`
      )
      .join('');

    feat.onclick = (e) => {
      const btn = e.target.closest('button[data-feat-id]');
      if (!btn) return;
      const item = state.videos.find((v) => v.id === btn.dataset.featId);
      if (!item) return;
      $$('.cinema-feat-btn').forEach((b) => b.classList.toggle('active', b === btn));
      $$('.cinema-thumb-btn').forEach((b) => b.classList.remove('active'));
      const vid = $('#cinemaVideo');
      $('#cinemaTitle').textContent = `${item.title} (16:9)`;
      vid.src = item.video_url;
      vid.poster = item.poster_url;
      vid.play().catch(() => {});
    };
  }

  function renderCinemaThumbs() {
    renderFeaturedVideos();
    const box = $('#cinemaThumbs');
    if (!box) return;
    const withVid = state.nfts.filter((n) => Boolean(n.video_url));
    box.innerHTML = withVid
      .map(
        (n) => `
      <button type="button" class="cinema-thumb-btn" data-vid-id="${escHtml(n.nft_id)}" title="${escHtml(n.kuchiuya_name)}">
        <img src="${escHtml(n.image_url)}" alt="${escHtml(n.kuchiuya_name)}" loading="lazy" />
        <span>#${escHtml(n.num_str)}</span>
      </button>`
      )
      .join('');

    box.onclick = (e) => {
      const btn = e.target.closest('button[data-vid-id]');
      if (!btn) return;
      const nft = state.nfts.find((n) => n.nft_id === btn.dataset.vidId);
      if (!nft || !nft.video_url) return;
      $$('.cinema-feat-btn').forEach((b) => b.classList.remove('active'));
      $$('.cinema-thumb-btn').forEach((b) => b.classList.toggle('active', b === btn));
      const vid = $('#cinemaVideo');
      $('#cinemaTitle').textContent = `${nft.kuchiuya_name} (${nft.nft_id}) · 1080p`;
      vid.src = nft.video_url;
      vid.poster = nft.image_url;
      vid.play().catch(() => {});
    };
  }

  function loadPodcastEpisode(idx, autoPlay = false) {
    const ep = state.podcasts[idx];
    const audio = $('#podcastAudio');
    if (!ep || !audio) return;
    state.podcastIndex = idx;
    if ($('#podcastTitle')) $('#podcastTitle').textContent = ep.title;
    if ($('#podcastSub')) $('#podcastSub').textContent = ep.subtitle;
    if ($('#podcastDur')) $('#podcastDur').textContent = ep.duration || '';
    if (audio.getAttribute('src') !== ep.audio_url) {
      audio.src = ep.audio_url;
    }
    $$('#podcastList .track-item').forEach((li, i) => li.classList.toggle('active', i === idx));
    if (autoPlay) audio.play().catch(() => {});
  }

  function renderPodcastList() {
    const ul = $('#podcastList');
    if (!ul) return;
    if (!state.podcasts.length) {
      ul.innerHTML = '<li class="track-item"><span>No hay episodios de podcast disponibles.</span></li>';
      return;
    }
    ul.innerHTML = state.podcasts
      .map(
        (p, idx) => `
      <li class="track-item ${idx === 0 ? 'active' : ''}" data-pod-idx="${idx}">
        <div>
          <strong>${escHtml(p.title)}</strong>
          <small style="display:block;color:var(--muted);font-size:0.75rem;">${escHtml(p.subtitle)}</small>
        </div>
        <span>🎙️ ${escHtml(p.duration)}</span>
      </li>`
      )
      .join('');
    ul.onclick = (e) => {
      const li = e.target.closest('li[data-pod-idx]');
      if (!li) return;
      loadPodcastEpisode(Number(li.dataset.podIdx), true);
    };
    loadPodcastEpisode(0, false);
  }

  function renderYoutubeSyncGrid() {
    const grid = $('#youtubeSyncGrid');
    if (!grid) return;
    const ytVideos = state.socialSync?.youtube?.videos || [];
    if (!ytVideos.length) {
      grid.innerHTML =
        '<p style="color:var(--muted);font-size:0.86rem;">Explora todos los videos oficiales directamente en <a href="https://www.youtube.com/@KUCHIUYA" target="_blank" rel="noopener noreferrer" style="color:var(--gold)">youtube.com/@KUCHIUYA</a>.</p>';
      return;
    }
    grid.innerHTML = ytVideos
      .slice(0, 4)
      .map(
        (v) => `
      <a class="yt-sync-card" href="${escHtml(v.url)}" target="_blank" rel="noopener noreferrer">
        <img src="${escHtml(v.thumbnail)}" alt="${escHtml(v.title)}" onerror="this.onerror=null;this.src='/media/branding/og-kuchiuyas-social-1200x630.jpg';" />
        <div class="yt-sync-body">
          <strong>${escHtml(v.title)}</strong>
          <small>${escHtml((v.published || '').slice(0, 10))}${v.views != null ? ' · ' + v.views + ' vistas' : ''}</small>
        </div>
      </a>`
      )
      .join('');
  }

  // ===== LEISURE GAME (DUELO 60s) =====
  function bindGame() {
    $('#btnStartGame')?.addEventListener('click', startGame);
    $('#btnReplayGame')?.addEventListener('click', startGame);
    $('#btnSaveScore')?.addEventListener('click', saveGameScore);
  }

  function startGame() {
    if (state.nfts.length < 4) return;
    clearInterval(state.game.timerId);
    state.game = {
      running: true,
      timeLeft: 60,
      score: 0,
      streak: 0,
      maxStreak: 0,
      timerId: null,
      currentAnswer: null,
      locked: false,
    };
    $('#gameIdleState').classList.add('hidden');
    $('#gameOverState').classList.add('hidden');
    $('#gameActiveState').classList.remove('hidden');
    $('#gameSaveFeedback').textContent = '';
    updateGameHud();
    nextGameQuestion();

    state.game.timerId = setInterval(() => {
      state.game.timeLeft--;
      updateGameHud();
      if (state.game.timeLeft <= 0) {
        endGame();
      }
    }, 1000);
  }

  function updateGameHud() {
    $('#gameTimer').textContent = `${state.game.timeLeft}s`;
    $('#gameScore').textContent = state.game.score;
    $('#gameStreak').textContent = `${state.game.streak}x`;
  }

  function nextGameQuestion() {
    state.game.locked = false;
    $('#gameFeedback').textContent = '';
    const pool = [...state.nfts].sort(() => Math.random() - 0.5);
    const options = pool.slice(0, 4);
    const answer = options[Math.floor(Math.random() * options.length)];
    state.game.currentAnswer = answer;

    const useAnagram = Math.random() > 0.5;
    if (useAnagram) {
      $('#gameClueType').textContent = 'PISTA DE ANAGRAMA';
      $('#gameClueText').textContent = `¿Qué Kuchiuya corresponde al anagrama «${answer.exact_anagram}» (${answer.race_group})?`;
    } else {
      $('#gameClueType').textContent = 'PISTA DE ALBUR MEXICANO';
      $('#gameClueText').textContent = answer.albur;
    }

    const grid = $('#gameOptionsGrid');
    grid.innerHTML = options
      .map(
        (opt) => `
      <button type="button" class="game-opt-btn" data-opt-id="${escHtml(opt.nft_id)}">
        <img src="${escHtml(opt.image_url)}" alt="${escHtml(opt.kuchiuya_name)}" />
        <div>
          <strong>${escHtml(opt.kuchiuya_name)}</strong>
          <small>${escHtml(opt.race_group)}</small>
        </div>
      </button>`
      )
      .join('');

    grid.onclick = (e) => {
      if (!state.game.running || state.game.locked) return;
      const btn = e.target.closest('button[data-opt-id]');
      if (!btn) return;
      state.game.locked = true;
      const chosenId = btn.dataset.optId;
      const isRight = chosenId === state.game.currentAnswer.nft_id;

      if (isRight) {
        btn.classList.add('correct');
        state.game.streak++;
        state.game.maxStreak = Math.max(state.game.maxStreak, state.game.streak);
        const gained = 100 + (state.game.streak - 1) * 25;
        state.game.score += gained;
        $('#gameFeedback').style.color = '#7ef7df';
        $('#gameFeedback').textContent = `¡Certero! +${gained} pts (Racha ${state.game.streak}x)`;
      } else {
        btn.classList.add('wrong');
        const rightBtn = grid.querySelector(`[data-opt-id="${state.game.currentAnswer.nft_id}"]`);
        if (rightBtn) rightBtn.classList.add('correct');
        state.game.streak = 0;
        $('#gameFeedback').style.color = '#ff9a90';
        $('#gameFeedback').textContent = `Era ${state.game.currentAnswer.kuchiuya_name}`;
      }
      updateGameHud();
      setTimeout(() => {
        if (state.game.running) nextGameQuestion();
      }, 950);
    };
  }

  function endGame() {
    clearInterval(state.game.timerId);
    state.game.running = false;
    $('#gameActiveState').classList.add('hidden');
    $('#gameOverState').classList.remove('hidden');
    $('#gameFinalScore').textContent = state.game.score;
    $('#gameFinalStreak').textContent = state.game.maxStreak;
  }

  async function saveGameScore() {
    const alias = $('#gamePlayerAlias').value.trim();
    const fb = $('#gameSaveFeedback');
    if (alias.length < 2) {
      fb.style.color = '#ff9a90';
      fb.textContent = 'Ingresa tu alias (mín. 2 caracteres).';
      return;
    }
    try {
      const res = await fetchJson('/api/score.php', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          player_name: alias,
          score: state.game.score,
          streak: state.game.maxStreak,
          mode: 'duelo-60s',
        }),
      });
      if (res.ok && res.leaderboard) {
        state.leaderboard = res.leaderboard;
        renderLeaderboard();
        updateTelemetry({ total_games: state.leaderboard.length });
        fb.style.color = '#7ef7df';
        fb.textContent = '✓ Puntaje registrado en el Salón de Maestros.';
      }
    } catch (err) {
      fb.style.color = '#ff9a90';
      fb.textContent = err.message;
    }
  }

  function renderLeaderboard() {
    const ol = $('#leaderboardList');
    if (!ol) return;
    if (!state.leaderboard.length) {
      ol.innerHTML = '<li>Aún no hay duelos registrados. ¡Inaugura el marcador!</li>';
      return;
    }
    ol.innerHTML = state.leaderboard
      .map(
        (r) => `
      <li>
        <div class="lb-row">
          <strong>${escHtml(r.player_name)}</strong>
          <span class="text-gold">${Number(r.score)} pts</span>
        </div>
        <small style="color:#b6a999">Racha máx: ${Number(r.streak)}x</small>
      </li>`
      )
      .join('');
  }

  // ===== MEXICAN ALBUR SEARCHER & REPERTORY =====
  function bindAlburesCatalog() {
    $('#alburSearchInput')?.addEventListener('input', (e) => {
      state.alburSearch = e.target.value.trim().toLowerCase();
      renderAlburesCatalog();
    });

    $('#alburCatPills')?.addEventListener('click', (e) => {
      const btn = e.target.closest('button[data-cat]');
      if (!btn) return;
      state.alburCat = btn.dataset.cat;
      $$('#alburCatPills .pill').forEach((p) => p.classList.toggle('active', p === btn));
      renderAlburesCatalog();
    });

    $('#btnRandomAlbur')?.addEventListener('click', () => {
      if (!state.albures.length) return;
      const pick = state.albures[Math.floor(Math.random() * state.albures.length)];
      $('#alburSearchInput').value = '';
      state.alburSearch = '';
      state.alburCat = 'ALL';
      $$('#alburCatPills .pill').forEach((p) => p.classList.toggle('active', p.dataset.cat === 'ALL'));
      renderAlburesCatalog([pick]);
    });

    $('#alburesCatalogGrid')?.addEventListener('click', async (e) => {
      const toggleBtn = e.target.closest('[data-toggle-contra]');
      if (toggleBtn) {
        const box = toggleBtn.closest('.albur-rep-card')?.querySelector('.albur-rep-contra');
        if (box) {
          const hidden = box.classList.toggle('hidden');
          toggleBtn.textContent = hidden ? '👀 Ver Contralbur' : '🙈 Ocultar Réplica';
        }
        return;
      }

      const useBtn = e.target.closest('[data-use-albur]');
      if (useBtn) {
        const item = state.albures.find((a) => a.id === useBtn.dataset.useAlbur);
        if (!item) return;
        $('#fAlbur').value = item.frase;
        drawForgeCard();
        // Switch back to Forge tab
        $$('.lab-tab').forEach((t) => {
          const active = t.dataset.tab === 'forge';
          t.classList.toggle('active', active);
          t.setAttribute('aria-selected', String(active));
        });
        $$('.lab-panel').forEach((p) => p.classList.toggle('active', p.id === 'tab-forge'));
        document.getElementById('laboratorio')?.scrollIntoView({ behavior: 'smooth' });
        return;
      }

      const copyBtn = e.target.closest('[data-copy-albur]');
      if (copyBtn) {
        const item = state.albures.find((a) => a.id === copyBtn.dataset.copyAlbur);
        if (!item) return;
        await navigator.clipboard.writeText(`${item.frase}\nRéplica: ${item.contraalbur}`);
        copyBtn.textContent = '✓ Copiado';
        setTimeout(() => { copyBtn.textContent = '📋 Copiar'; }, 1500);
      }
    });
  }

  function renderAlburesCatalog(overrideList = null) {
    const grid = $('#alburesCatalogGrid');
    if (!grid) return;
    const norm = (s) =>
      String(s || '')
        .toLowerCase()
        .normalize('NFD')
        .replace(/[\u0300-\u036f]/g, '');
    const q = norm(state.alburSearch);
    let list = overrideList || state.albures.filter((a) => {
      if (state.alburCat !== 'ALL' && a.category !== state.alburCat) return false;
      if (q) {
        const hay = norm(`${a.category} ${a.frase} ${a.contraalbur} ${a.clave}`);
        if (!hay.includes(q)) return false;
      }
      return true;
    });

    if (!list.length) {
      grid.innerHTML = `<div style="grid-column:1/-1;color:#b6a999">No se encontraron albures con esa palabra. Prueba con "pájaro", "Kerry", "Melón", "telas", "pueblos", "chile" o "Tepito".</div>`;
      return;
    }

    grid.innerHTML = list
      .map(
        (a) => `
      <article class="albur-rep-card">
        <div class="wall-card-top">
          <span class="badge-race">${escHtml(a.category)}</span>
          <span class="badge-nft">${escHtml(a.id)}</span>
        </div>
        <p class="albur-rep-frase">${escHtml(a.frase)}</p>
        <p class="albur-rep-clave">${escHtml(a.clave)}</p>
        <div class="albur-rep-contra hidden">
          <strong>Contralbur fino:</strong> ${escHtml(a.contraalbur)}
        </div>
        <div class="albur-rep-actions">
          <button type="button" class="btn btn-sm btn-jade" data-toggle-contra="${escHtml(a.id)}">👀 Ver Contralbur</button>
          <button type="button" class="btn btn-sm btn-gold" data-use-albur="${escHtml(a.id)}">⚒️ Usar en Forja</button>
          <button type="button" class="btn btn-sm btn-outline" data-copy-albur="${escHtml(a.id)}">📋 Copiar</button>
        </div>
      </article>`
      )
      .join('');
  }

  // ===== KUCHIUYIZATE CAMERA & AR AVATAR STUDIO =====
  function initKuchiuyaCamera() {
    const canvas = $('#camCanvas');
    const video = $('#camVideo');
    if (!canvas || !video) return;
    const ctx = canvas.getContext('2d');

    const camState = {
      stream: null,
      facingMode: 'user',
      uploadedImg: null,
      demoImg: null,
      maskX: 360,
      maskY: 360,
      dragging: false,
      dragDX: 0,
      dragDY: 0,
      faceDetector: 'FaceDetector' in window ? new window.FaceDetector({ fastMode: true, maxDetectedFaces: 1 }) : null,
      lastDetectMs: 0,
      capturedDataUrl: null,
    };

    const demo = new Image();
    demo.src = '/media/nfts/KUCHIUYA-NFT-022.webp';
    demo.onload = () => { camState.demoImg = demo; };

    const RACE_PALETTES = {
      Kuchiuya: { skin: '#f0a79b', snout: '#e87e75', inner: '#b34648', tusk: '#fff7e6', accent: '#e5b454' },
      Jabancho: { skin: '#8d5b4c', snout: '#6d4137', inner: '#42221c', tusk: '#f7ead2', accent: '#d93829' },
      Tujskarij: { skin: '#73574b', snout: '#594037', inner: '#2e1d19', tusk: '#141216', accent: '#1ab89d' },
      'Por-Suinus': { skin: '#f2b8a2', snout: '#e08d79', inner: '#9b4a42', tusk: '#fffaf0', accent: '#e5b454' },
      Pukakuchi: { skin: '#c94c42', snout: '#a6332a', inner: '#5e1714', tusk: '#ffeccc', accent: '#ffd67c' },
      Ciber: { skin: '#2a9d8f', snout: '#1ab89d', inner: '#0f4c46', tusk: '#8dfce8', accent: '#e5b454' },
    };

    async function startCamera() {
      stopCameraStream();
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        $('#camStatusPill').textContent = 'Tu navegador no expone cámara aquí — usa "Subir Foto Propia"';
        return;
      }
      try {
        const stream = await navigator.mediaDevices.getUserMedia({
          video: { facingMode: camState.facingMode, width: { ideal: 720 }, height: { ideal: 720 } },
          audio: false,
        });
        camState.stream = stream;
        camState.uploadedImg = null;
        video.srcObject = stream;
        await video.play();
        $('#btnCamFlip').classList.remove('hidden');
        $('#btnCamStop').classList.remove('hidden');
        $('#camStatusPill').textContent = 'Cámara activa · Encuadra tu rostro o arrastra la máscara';
      } catch (err) {
        $('#camStatusPill').textContent = 'Permiso de cámara no concedido — puedes subir una foto o probar el modo demo';
        console.warn('Camera access error:', err);
      }
    }

    function stopCameraStream() {
      if (camState.stream) {
        camState.stream.getTracks().forEach((t) => t.stop());
        camState.stream = null;
      }
      video.srcObject = null;
      $('#btnCamFlip')?.classList.add('hidden');
      $('#btnCamStop')?.classList.add('hidden');
    }

    $('#btnCamStart')?.addEventListener('click', startCamera);
    $('#btnCamFlip')?.addEventListener('click', () => {
      camState.facingMode = camState.facingMode === 'user' ? 'environment' : 'user';
      startCamera();
    });
    $('#btnCamStop')?.addEventListener('click', () => {
      stopCameraStream();
      $('#camStatusPill').textContent = 'Cámara detenida · Modo Demo / Foto Propia';
    });

    $('#camUploadInput')?.addEventListener('change', (e) => {
      const file = e.target.files?.[0];
      if (!file) return;
      stopCameraStream();
      const reader = new FileReader();
      reader.onload = () => {
        const img = new Image();
        img.onload = () => {
          camState.uploadedImg = img;
          camState.maskX = 360;
          camState.maskY = 360;
          $('#camStatusPill').textContent = 'Foto cargada · Arrastra la máscara y ajusta sliders';
        };
        img.src = reader.result;
      };
      reader.readAsDataURL(file);
    });

    // Pointer dragging on canvas to adjust mask center
    canvas.addEventListener('pointerdown', (e) => {
      const rect = canvas.getBoundingClientRect();
      const px = ((e.clientX - rect.left) / rect.width) * canvas.width;
      const py = ((e.clientY - rect.top) / rect.height) * canvas.height;
      camState.dragging = true;
      camState.dragDX = camState.maskX - px;
      camState.dragDY = camState.maskY - py;
    });
    window.addEventListener('pointermove', (e) => {
      if (!camState.dragging) return;
      const rect = canvas.getBoundingClientRect();
      const px = ((e.clientX - rect.left) / rect.width) * canvas.width;
      const py = ((e.clientY - rect.top) / rect.height) * canvas.height;
      camState.maskX = Math.max(120, Math.min(600, px + camState.dragDX));
      camState.maskY = Math.max(140, Math.min(580, py + camState.dragDY));
    });
    window.addEventListener('pointerup', () => { camState.dragging = false; });

    $('#btnCamCapture')?.addEventListener('click', () => {
      const dataUrl = canvas.toDataURL('image/png');
      camState.capturedDataUrl = dataUrl;
      $('#capturedAvatarImg').src = dataUrl;
      $('#capturedBadge').textContent = '✓ Avatar Capturado (720×720)';
      $('#capturedBadge').style.color = '#1ab89d';
    });

    $('#btnDownloadAvatar')?.addEventListener('click', () => {
      const url = camState.capturedDataUrl || canvas.toDataURL('image/png');
      const a = document.createElement('a');
      a.download = `MI_AVATAR_KUCHIUYA_${Date.now()}.png`;
      a.href = url;
      a.click();
    });

    $('#btnSendAvatarToForge')?.addEventListener('click', () => {
      const url = camState.capturedDataUrl || canvas.toDataURL('image/png');
      const img = new Image();
      img.onload = () => {
        state.customAvatarImg = img;
        $('#btnResetForgeAvatar')?.classList.remove('hidden');
        drawForgeCard();
        document.getElementById('laboratorio')?.scrollIntoView({ behavior: 'smooth' });
      };
      img.src = url;
    });

    function drawCoverSource(src, w, h, mirror) {
      const sw = src.videoWidth || src.naturalWidth || w;
      const sh = src.videoHeight || src.naturalHeight || h;
      if (!sw || !sh) return;
      const scale = Math.max(w / sw, h / sh);
      const dw = sw * scale;
      const dh = sh * scale;
      const dx = (w - dw) / 2;
      const dy = (h - dh) / 2;
      ctx.save();
      if (mirror) {
        ctx.translate(w, 0);
        ctx.scale(-1, 1);
      }
      ctx.drawImage(src, dx, dy, dw, dh);
      ctx.restore();
    }

    async function maybeDetectFace(now) {
      if (!camState.faceDetector || !camState.stream || video.readyState < 2) return;
      if (now - camState.lastDetectMs < 180) return;
      camState.lastDetectMs = now;
      try {
        const faces = await camState.faceDetector.detect(video);
        if (faces && faces.length > 0) {
          const bb = faces[0].boundingBox;
          const mirror = $('#camMirror').checked;
          const vw = video.videoWidth || 720;
          const vh = video.videoHeight || 720;
          const cxRatio = (bb.x + bb.width / 2) / vw;
          const cyRatio = (bb.y + bb.height / 2) / vh;
          const tx = (mirror ? 1 - cxRatio : cxRatio) * canvas.width;
          const ty = cyRatio * canvas.height;
          camState.maskX += (tx - camState.maskX) * 0.35;
          camState.maskY += (ty - camState.maskY) * 0.35;
        }
      } catch {
        // Ignore detector errors
      }
    }

    function renderLoop(now) {
      requestAnimationFrame(renderLoop);
      const W = canvas.width;
      const H = canvas.height;

      const scale = Number($('#camScale')?.value || 1);
      const offsetY = Number($('#camOffsetY')?.value || 0);
      const tint = Number($('#camTint')?.value || 35);
      const race = $('#camRace')?.value || 'Kuchiuya';
      const filterMode = $('#camFilter')?.value || 'natural';
      const mirror = $('#camMirror')?.checked ?? true;

      $('#camScaleVal').textContent = `${scale.toFixed(2)}×`;
      $('#camYVal').textContent = `${offsetY} px`;
      $('#camTintVal').textContent = `${tint}%`;

      const filterMap = {
        natural: 'none',
        barroco: 'contrast(1.18) saturate(1.25) sepia(0.22)',
        bullion: 'contrast(1.25) sepia(0.55) brightness(1.05)',
        neon: 'contrast(1.3) saturate(1.85) hue-rotate(-14deg)',
        comic: 'contrast(1.45) saturate(1.4)',
      };

      ctx.clearRect(0, 0, W, H);
      ctx.save();
      ctx.filter = filterMap[filterMode] || 'none';

      if (camState.stream && video.readyState >= 2) {
        drawCoverSource(video, W, H, mirror);
        maybeDetectFace(now);
      } else if (camState.uploadedImg) {
        drawCoverSource(camState.uploadedImg, W, H, false);
      } else if (camState.demoImg) {
        ctx.globalAlpha = 0.35;
        drawCoverSource(camState.demoImg, W, H, false);
        ctx.globalAlpha = 1;
        // Guide silhouette
        ctx.strokeStyle = 'rgba(229, 180, 84, 0.32)';
        ctx.lineWidth = 3;
        ctx.setLineDash([10, 8]);
        ctx.beginPath();
        ctx.ellipse(W / 2, H / 2 - 10, 145, 185, 0, 0, Math.PI * 2);
        ctx.stroke();
        ctx.setLineDash([]);
      } else {
        ctx.fillStyle = '#120d15';
        ctx.fillRect(0, 0, W, H);
      }
      ctx.restore();

      const pal = RACE_PALETTES[race] || RACE_PALETTES.Kuchiuya;

      // Porcine skin warmth overlay
      if (tint > 0) {
        ctx.save();
        ctx.globalAlpha = tint / 220;
        ctx.fillStyle = pal.skin;
        ctx.fillRect(0, 0, W, H);
        ctx.restore();
      }

      // Draw AR Kuchiuya Mask centered at (maskX, maskY + offsetY)
      const cx = camState.maskX;
      const cy = camState.maskY + offsetY;
      ctx.save();
      ctx.translate(cx, cy);
      ctx.scale(scale, scale);

      // Pig/Boar Ears
      const drawEar = (dir) => {
        ctx.save();
        ctx.translate(dir * 125, -125);
        ctx.rotate(dir * 0.25);
        ctx.fillStyle = pal.skin;
        ctx.strokeStyle = '#1d1216';
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.moveTo(-dir * 45, 45);
        ctx.quadraticCurveTo(dir * 18, -72, dir * 56, -42);
        ctx.quadraticCurveTo(dir * 65, 22, -dir * 5, 58);
        ctx.closePath();
        ctx.fill();
        ctx.stroke();

        ctx.fillStyle = pal.inner;
        ctx.beginPath();
        ctx.ellipse(dir * 16, -2, 18, 28, dir * 0.2, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
      };
      drawEar(-1);
      drawEar(1);

      // Accessories: Crown or Sombrero above head
      if ($('#accCrown')?.checked) {
        ctx.save();
        ctx.translate(0, -185);
        ctx.fillStyle = '#e5b454';
        ctx.strokeStyle = '#2d1c05';
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.moveTo(-80, 35);
        ctx.lineTo(-92, -35);
        ctx.lineTo(-42, 0);
        ctx.lineTo(0, -54);
        ctx.lineTo(42, 0);
        ctx.lineTo(92, -35);
        ctx.lineTo(80, 35);
        ctx.closePath();
        ctx.fill();
        ctx.stroke();
        ctx.restore();
      }

      if ($('#accHat')?.checked) {
        ctx.save();
        ctx.translate(0, -165);
        ctx.fillStyle = '#231715';
        ctx.strokeStyle = '#e5b454';
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.ellipse(0, 22, 165, 26, 0, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
        ctx.beginPath();
        ctx.roundRect(-78, -58, 156, 78, 26);
        ctx.fill();
        ctx.stroke();
        ctx.fillStyle = '#d93829';
        ctx.fillRect(-78, -2, 156, 16);
        ctx.restore();
      }

      // Glasses or Monocle
      if ($('#accGlasses')?.checked) {
        ctx.save();
        ctx.translate(0, -48);
        ctx.fillStyle = 'rgba(26, 184, 157, 0.28)';
        ctx.strokeStyle = '#1ab89d';
        ctx.lineWidth = 5;
        ctx.beginPath();
        ctx.roundRect(-105, -24, 88, 46, 12);
        ctx.roundRect(17, -24, 88, 46, 12);
        ctx.fill();
        ctx.stroke();
        ctx.beginPath();
        ctx.moveTo(-17, -4);
        ctx.lineTo(17, -4);
        ctx.stroke();
        ctx.restore();
      } else if ($('#accMonocle')?.checked) {
        ctx.save();
        ctx.translate(60, -48);
        ctx.strokeStyle = '#ffd67c';
        ctx.lineWidth = 5;
        ctx.fillStyle = 'rgba(255, 214, 124, 0.14)';
        ctx.beginPath();
        ctx.arc(0, 0, 38, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
        ctx.beginPath();
        ctx.moveTo(35, 18);
        ctx.quadraticCurveTo(45, 75, 28, 125);
        ctx.stroke();
        ctx.restore();
      }

      // Snout (3D shaded oval)
      const snoutGrad = ctx.createRadialGradient(-18, 22, 10, 0, 38, 92);
      snoutGrad.addColorStop(0, pal.skin);
      snoutGrad.addColorStop(0.65, pal.snout);
      snoutGrad.addColorStop(1, pal.inner);
      ctx.fillStyle = snoutGrad;
      ctx.strokeStyle = '#241418';
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.ellipse(0, 40, 82, 56, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();

      // Nostrils
      ctx.fillStyle = '#1e0e12';
      ctx.beginPath();
      ctx.ellipse(-26, 38, 13, 20, -0.18, 0, Math.PI * 2);
      ctx.ellipse(26, 38, 13, 20, 0.18, 0, Math.PI * 2);
      ctx.fill();

      // Tusks
      if ($('#accTusks')?.checked) {
        const drawTusk = (dir) => {
          ctx.fillStyle = pal.tusk;
          ctx.strokeStyle = '#1a120b';
          ctx.lineWidth = 3;
          ctx.beginPath();
          ctx.moveTo(dir * 52, 72);
          ctx.quadraticCurveTo(dir * 98, 52, dir * 88, -6);
          ctx.quadraticCurveTo(dir * 70, 36, dir * 40, 56);
          ctx.closePath();
          ctx.fill();
          ctx.stroke();
        };
        drawTusk(-1);
        drawTusk(1);
      }

      ctx.restore();

      // Bullion Frame & Watermark
      ctx.strokeStyle = pal.accent;
      ctx.lineWidth = 10;
      ctx.strokeRect(5, 5, W - 10, H - 10);

      ctx.fillStyle = 'rgba(13, 11, 14, 0.78)';
      ctx.fillRect(18, 18, 310, 36);
      ctx.fillStyle = '#e5b454';
      ctx.font = 'bold 16px "JetBrains Mono", monospace';
      ctx.fillText(`AVATAR ${race.toUpperCase()} · KUCHIUYAS`, 30, 42);
    }

    requestAnimationFrame(renderLoop);
  }

  // ===== HISTORIA & CHRONICLES READER =====
  function bindHistoriaReader() {
    $('#historiaNav')?.addEventListener('click', (e) => {
      const btn = e.target.closest('button[data-cap-idx]');
      if (!btn) return;
      state.historiaIdx = Number(btn.dataset.capIdx);
      renderHistoria();
    });

    $('#agesTimeline')?.addEventListener('click', (e) => {
      const btn = e.target.closest('button[data-cap-idx]');
      if (!btn) return;
      state.historiaIdx = Number(btn.dataset.capIdx);
      renderHistoria();
    });

    $('#btnHistPrev')?.addEventListener('click', () => {
      if (!state.historia.length) return;
      state.historiaIdx = (state.historiaIdx - 1 + state.historia.length) % state.historia.length;
      renderHistoria();
    });

    $('#btnHistNext')?.addEventListener('click', () => {
      if (!state.historia.length) return;
      state.historiaIdx = (state.historiaIdx + 1) % state.historia.length;
      renderHistoria();
    });

    $('#btnHistOpenNft')?.addEventListener('click', () => {
      const cap = state.historia[state.historiaIdx];
      if (cap?.nft_id) openNftModal(cap.nft_id);
    });
  }

  function renderHistoria() {
    if (!state.historia.length) return;
    const nav = $('#historiaNav');
    const idx = Math.max(0, Math.min(state.historiaIdx, state.historia.length - 1));
    const cap = state.historia[idx];

    if (nav) {
      nav.innerHTML = state.historia
        .map(
          (c, i) => `
        <button type="button" class="hist-nav-btn ${i === idx ? 'active' : ''}" data-cap-idx="${i}">
          <small>${escHtml(c.id)} · ${escHtml(c.era)}</small>
          <strong>${escHtml(c.title)}</strong>
        </button>`
        )
        .join('');
    }

    $$('#agesTimeline .age-step').forEach((btn, i) => {
      const activeAge = (idx <= 1 && i === 0) || (idx >= 2 && idx <= 3 && i === 1) || (idx >= 4 && i === 2);
      btn.classList.toggle('active', activeAge);
    });

    $('#histImg').src = cap.image_url;
    $('#histImg').alt = cap.title;
    $('#histEra').textContent = cap.era;
    $('#histTitle').textContent = cap.title;
    $('#histAuthor').textContent = cap.author;
    $('#histQuote').textContent = cap.quote;
    $('#histBody').innerHTML = (cap.paragraphs || []).map((p) => `<p>${escHtml(p)}</p>`).join('');
    $('#histHighlights').innerHTML = (cap.highlights || []).map((h) => `<li>${escHtml(h)}</li>`).join('');
    const link = $('#btnHistChronicle');
    if (link) {
      link.href = cap.chronicle_url || 'https://porno.kuchiuyas.com/';
    }
  }

  // ===== SEVEN DEADLY SINS & PHILOSOPHY CODEX =====
  function bindFilosofiaCodex() {
    $('#sinsTabs')?.addEventListener('click', (e) => {
      const btn = e.target.closest('button[data-sin-idx]');
      if (!btn) return;
      state.sinIdx = Number(btn.dataset.sinIdx);
      renderFilosofiaCodex();
    });

    $('#btnCodexFilterGallery')?.addEventListener('click', () => {
      const sin = state.filosofia?.pecados?.[state.sinIdx];
      if (!sin) return;
      state.filters.sin = sin.sin_tag;
      if ($('#sinFilter')) $('#sinFilter').value = sin.sin_tag;
      renderGallery();
      document.getElementById('galeria')?.scrollIntoView({ behavior: 'smooth' });
    });
  }

  function renderFilosofiaCodex() {
    const f = state.filosofia;
    if (!f || !Array.isArray(f.pecados) || !f.pecados.length) return;
    const idx = Math.max(0, Math.min(state.sinIdx, f.pecados.length - 1));
    const cur = f.pecados[idx];

    const tabs = $('#sinsTabs');
    if (tabs) {
      tabs.innerHTML = f.pecados
        .map(
          (p, i) => `
        <button type="button" class="sin-tab-btn ${i === idx ? 'active' : ''}" data-sin-idx="${i}">
          ${escHtml(t('sin_' + p.sin_tag, p.sin_tag))}
        </button>`
        )
        .join('');
    }

    $('#codexSinBadge').textContent = t('sin_' + cur.sin_tag, cur.sin_tag);
    $('#codexFloorBadge').textContent = cur.brain_floor;
    $('#codexTitle').textContent = cur.title;
    $('#codexVirtue').textContent = cur.virtue;
    $('#codexMetamorphosis').textContent = cur.metamorphosis;
    $('#codexPhilosophy').textContent = cur.philosophy;
    $('#codexAlbur').textContent = cur.albur_moral;

    const pyr = $('#pyramidLevels');
    if (pyr && Array.isArray(f.piramide_placer)) {
      pyr.innerHTML = f.piramide_placer
        .map(
          (lv) => `
        <div class="pyramid-card">
          <small>${escHtml(lv.level)}</small>
          <strong>${escHtml(lv.name)}</strong>
          <p>${escHtml(lv.summary)}</p>
        </div>`
        )
        .join('');
    }
  }

  // ===== DESCUBRE TU KUCHIUYA (VIRAL GENERATOR) =====
  function hashTextDeterministic(str) {
    let h = 2166136261;
    for (let i = 0; i < str.length; i++) {
      h ^= str.charCodeAt(i);
      h = Math.imul(h, 16777619);
    }
    return h >>> 0;
  }

  function generateExactNameAnagram(name) {
    const clean = normalizeLetters(name).toUpperCase();
    if (!clean) return 'KUCHIUYA';
    const chars = clean.split('');
    let seed = hashTextDeterministic(clean) || 1337;
    for (let i = chars.length - 1; i > 0; i--) {
      seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
      const j = seed % (i + 1);
      [chars[i], chars[j]] = [chars[j], chars[i]];
    }
    const rawWords = String(name || '').trim().split(/\s+/).filter(Boolean);
    const lengths = rawWords.map((w) => normalizeLetters(w).length).filter((n) => n > 0);
    if (lengths.length > 1) {
      let pos = 0;
      const parts = lengths.map((len) => {
        const s = chars.slice(pos, pos + len).join('');
        pos += len;
        return s;
      });
      if (pos < chars.length) parts.push(chars.slice(pos).join(''));
      const candidate = parts.filter(Boolean).join(' ');
      if (candidate !== clean && checkAnagram(name, candidate).ok) return candidate;
    }
    if (chars.length >= 6) {
      const mid = Math.ceil(chars.length / 2);
      const split = `${chars.slice(0, mid).join('')} ${chars.slice(mid).join('')}`;
      if (checkAnagram(name, split).ok) return split;
    }
    return chars.join('');
  }

  function buildDescubreShareUrl(name, vibe) {
    const u = new URL('https://kuchiuyas.com/');
    u.searchParams.set('descubre', name);
    if (vibe && vibe !== 'auto') u.searchParams.set('vibe', vibe);
    u.hash = 'descubre-tu-kuchiuya';
    return u.toString();
  }

  function bindDescubreKuchiuya() {
    $('#descubreForm')?.addEventListener('submit', (e) => {
      e.preventDefault();
      const name = $('#discName')?.value.trim() || 'Cronista de Sucre';
      const vibe = $('#discVibe')?.value || 'auto';
      renderDescubreResult(name, vibe);
    });

    $('#btnDescubreRandom')?.addEventListener('click', () => {
      const samples = [
        'Sofía Morales',
        'Carlos Mendoza',
        'Valentina Rojas',
        'Gabriel Paredes',
        'Lucía Fernández',
        'Diego Quiroga',
      ];
      const pick = samples[Math.floor(Math.random() * samples.length)];
      const vibes = ['auto', 'Soberbia', 'Lujuria', 'Gula', 'Ira', 'Avaricia', 'Envidia', 'Pereza'];
      const vPick = vibes[Math.floor(Math.random() * vibes.length)];
      if ($('#discName')) $('#discName').value = pick;
      if ($('#discVibe')) $('#discVibe').value = vPick;
      renderDescubreResult(pick, vPick);
    });

    $('#btnDiscCopyLink')?.addEventListener('click', async () => {
      const st = state.descubreCurrent;
      if (!st) return;
      try {
        await navigator.clipboard.writeText(st.shareUrl);
        if ($('#discShareStatus')) {
          $('#discShareStatus').style.color = '#7ef7df';
          $('#discShareStatus').textContent = '✓ Enlace viral copiado para pegar en Facebook o WhatsApp.';
        }
      } catch {
        if ($('#discShareStatus')) {
          $('#discShareStatus').style.color = '#ffd67c';
          $('#discShareStatus').textContent = st.shareUrl;
        }
      }
    });

    $('#btnDiscToForge')?.addEventListener('click', () => {
      const st = state.descubreCurrent;
      if (!st) return;
      if ($('#fAlias')) $('#fAlias').value = st.inputName.slice(0, 36);
      if ($('#fName')) $('#fName').value = st.title.slice(0, 60);
      if ($('#fRace')) {
        const matchOpt = Array.from($('#fRace').options).find((o) =>
          o.value.toLowerCase().includes(st.nft.race_group.toLowerCase().slice(0, 5))
        );
        if (matchOpt) $('#fRace').value = matchOpt.value;
      }
      if ($('#fSin')) {
        const matchSin = Array.from($('#fSin').options).find((o) =>
          o.value.toLowerCase().includes(st.sinLabel.toLowerCase())
        );
        if (matchSin) $('#fSin').value = matchSin.value;
      }
      if ($('#fAnaSrc')) $('#fAnaSrc').value = st.inputName.toUpperCase().slice(0, 60);
      if ($('#fAnaDst')) $('#fAnaDst').value = st.anagram.slice(0, 60);
      if ($('#fAlbur')) $('#fAlbur').value = st.albur.slice(0, 220);
      drawForgeCard();
      document.getElementById('laboratorio')?.scrollIntoView({ behavior: 'smooth' });
    });

    $('#btnDiscDownloadPng')?.addEventListener('click', () => {
      drawDescubrePngCard();
    });
  }

  function initDescubreFromUrl() {
    const params = new URLSearchParams(window.location.search);
    const qName = (params.get('descubre') || '').trim();
    const qVibe = (params.get('vibe') || 'auto').trim();
    if (qName) {
      if ($('#discName')) $('#discName').value = qName.slice(0, 48);
      if ($('#discVibe') && Array.from($('#discVibe').options).some((o) => o.value === qVibe)) {
        $('#discVibe').value = qVibe;
      }
      renderDescubreResult(qName, qVibe);
      return;
    }
    const defaultName = $('#discName')?.value.trim() || 'Cronista de Sucre';
    renderDescubreResult(defaultName, $('#discVibe')?.value || 'auto');
  }

  function renderDescubreResult(rawName, vibe) {
    if (!state.nfts.length) return;
    const inputName = String(rawName || 'Cronista de Sucre').trim().slice(0, 48) || 'Cronista de Sucre';
    const normalizedVibe = vibe && vibe !== 'auto' ? vibe : '';
    const pool = normalizedVibe
      ? state.nfts.filter((n) => String(n.sin_tag || '').toLowerCase() === normalizedVibe.toLowerCase())
      : state.nfts;
    const candidates = pool.length ? pool : state.nfts;
    const h = hashTextDeterministic(`${inputName.toLowerCase()}|${normalizedVibe}`);
    const nft = candidates[h % candidates.length];

    const sinLabel = normalizedVibe || nft.sin_tag || 'Soberbia';
    const anagram = generateExactNameAnagram(inputName);
    const anaOk = checkAnagram(inputName, anagram).ok;
    const alburPool = state.albures.length ? state.albures : [];
    const customAlbur =
      alburPool.length > 0
        ? (alburPool[h % alburPool.length].phrase || nft.albur)
        : nft.albur;
    const albur = nft.albur || customAlbur;
    const title = `${inputName} · Linaje ${nft.race_group}`;
    const philosophy = `«Naces minipig, cerdito adorable, y el tiempo delata lo Kuchiuya que eres y lo que dejas mostrar.» Tu esencia refleja a ${nft.kuchiuya_name} (${nft.nft_id}) en ${nft.race_clan}: caricatura amigable sin ofensa basada en tu anagrama y rasgo ${sinLabel}.`;
    const shareUrl = buildDescubreShareUrl(inputName, normalizedVibe || 'auto');

    state.descubreCurrent = {
      inputName,
      vibe: normalizedVibe || 'auto',
      sinLabel,
      nft,
      anagram,
      anaOk,
      albur,
      title,
      philosophy,
      shareUrl,
    };

    if ($('#discImg')) {
      $('#discImg').src = nft.image_url;
      $('#discImg').alt = `${title} (${nft.nft_id})`;
    }
    if ($('#discNftBadge')) $('#discNftBadge').textContent = nft.nft_id;
    if ($('#discRace')) $('#discRace').textContent = nft.race_group;
    if ($('#discSin')) $('#discSin').textContent = sinLabel;
    if ($('#discSeoLink')) $('#discSeoLink').href = `/nft/${encodeURIComponent(nft.nft_id)}`;
    if ($('#discTitle')) $('#discTitle').textContent = title;
    if ($('#discAnagram')) {
      $('#discAnagram').textContent = `ANAGRAMA ${anaOk ? 'EXACTO ✓' : ''}: ${inputName.toUpperCase()} ⇄ ${anagram}`;
    }
    if ($('#discAlbur')) $('#discAlbur').textContent = albur;
    if ($('#discPhilosophy')) $('#discPhilosophy').textContent = philosophy;

    const shareMsg = `🐷 Descubrí mi Kuchiuya en Ariplanteater: ${title} (${nft.nft_id}) · Anagrama exacto: ${inputName.toUpperCase()} ⇄ ${anagram} · ${albur} — Descubre el tuyo aquí: ${shareUrl}`;
    if ($('#btnDiscWhatsApp')) {
      $('#btnDiscWhatsApp').href = `https://wa.me/?text=${encodeURIComponent(shareMsg)}`;
    }
    if ($('#btnDiscFacebook')) {
      $('#btnDiscFacebook').href = `https://www.facebook.com/sharer/sharer.php?u=${encodeURIComponent(shareUrl)}&quote=${encodeURIComponent(shareMsg)}`;
    }
  }

  function drawDescubrePngCard() {
    const st = state.descubreCurrent;
    if (!st) return;
    const canvas = document.createElement('canvas');
    canvas.width = 1080;
    canvas.height = 1350;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const bg = ctx.createLinearGradient(0, 0, 1080, 1350);
    bg.addColorStop(0, '#120e16');
    bg.addColorStop(0.55, '#1d1622');
    bg.addColorStop(1, '#0d0b0e');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, 1080, 1350);

    ctx.strokeStyle = '#e5b454';
    ctx.lineWidth = 4;
    ctx.strokeRect(36, 36, 1008, 1278);

    ctx.fillStyle = '#e5b454';
    ctx.font = 'bold 26px "Space Grotesk", sans-serif';
    ctx.fillText(`LOS KUCHIUYAS · ARIPLANTEATER · ${st.nft.nft_id}`, 76, 98);

    ctx.fillStyle = '#f4ece1';
    ctx.font = 'bold 42px Georgia, serif';
    wrapCanvasText(ctx, st.title, 76, 160, 928, 50, 2);

    const finishRender = () => {
      ctx.fillStyle = '#1ab89d';
      ctx.font = 'bold 26px "JetBrains Mono", monospace';
      wrapCanvasText(ctx, `ANAGRAMA: ${st.inputName.toUpperCase()} ⇄ ${st.anagram}`, 76, 855, 928, 36, 2);

      ctx.fillStyle = '#ffd67c';
      ctx.font = 'italic 30px Georgia, serif';
      wrapCanvasText(ctx, st.albur, 76, 955, 928, 42, 4);

      ctx.fillStyle = '#b6a999';
      ctx.font = '24px "Space Grotesk", sans-serif';
      wrapCanvasText(ctx, st.philosophy, 76, 1135, 928, 34, 3);

      ctx.fillStyle = '#e5b454';
      ctx.font = 'bold 22px "JetBrains Mono", monospace';
      ctx.fillText('kuchiuyas.com/#descubre-tu-kuchiuya · @kuchiuya', 76, 1278);

      const slug = normalizeLetters(st.inputName) || 'kuchiuya';
      const link = document.createElement('a');
      link.download = `mi-kuchiuya-${slug}.png`;
      link.href = canvas.toDataURL('image/png');
      link.click();
    };

    const img = new Image();
    img.crossOrigin = 'anonymous';
    img.onload = () => {
      ctx.save();
      ctx.beginPath();
      ctx.roundRect(250, 225, 580, 580, 24);
      ctx.clip();
      ctx.drawImage(img, 250, 225, 580, 580);
      ctx.restore();
      ctx.strokeStyle = '#e5b454';
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.roundRect(250, 225, 580, 580, 24);
      ctx.stroke();
      finishRender();
    };
    img.onerror = finishRender;
    img.src = st.nft.image_url;
  }

  document.addEventListener('DOMContentLoaded', init);
})();
