/* ══════════════════════════════════════════════════════════════
   FLOW — CINEMATIC TRAILER SHOWCASE · engine
   Data: flow/flow.json (built by tools/build_flow_manifest.py)
   ══════════════════════════════════════════════════════════════ */
'use strict';

const $ = (s, c = document) => c.querySelector(s);
const $$ = (s, c = document) => [...c.querySelectorAll(s)];
const pad2 = n => String(n).padStart(2, '0');
const escapeHtml = s => String(s ?? '').replace(/[&<>"']/g, m => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[m]));
const fmtTime = s => {
  if (s == null || Number.isNaN(s)) return '–:––';
  const t = Math.max(0, Math.floor(s));
  return `${Math.floor(t / 60)}:${pad2(t % 60)}`;
};
const store = {
  get(k, d) { try { const v = localStorage.getItem('flow:' + k); return v === null ? d : JSON.parse(v); } catch { return d; } },
  set(k, v) { try { localStorage.setItem('flow:' + k, JSON.stringify(v)); } catch { /* private mode */ } },
};
const reduceMotion = () => document.body.classList.contains('reduce-motion') || matchMedia('(prefers-reduced-motion: reduce)').matches;

/* Media paths in flow.json are repo-root relative (e.g. "assets/…").
   The page lives exactly one level deep (/04/flow/), so prefix with ../ */
const media = rel => {
  if (!rel) return '';
  if (/^([a-z][a-z0-9+.-]*:)?\/\//i.test(rel) || rel.startsWith('data:') || rel.startsWith('#')) return rel;
  return '../' + rel;
};

/* ─────────────────────────────────────────────
   STATE
───────────────────────────────────────────── */
const state = {
  items: [],          // full catalog
  heroIds: [],        // hero rotation ids
  heroIndex: 0,
  activeCategory: 'ALL',
  layout: store.get('layout', 'grid'),
  currentList: [],    // visible items in current filter (player navigation scope)
  playerIndex: -1,
  fsIndex: 0,         // fullscreen slider layout state
  galIndex: 0,        // immersive gallery state
};

const FEATURED_EXTRA = i => i.featured; // catalog ordering helper

/* ─────────────────────────────────────────────
   THEMES
───────────────────────────────────────────── */
const THEMES = [
  { id: 'blackcinema',  name: 'Black Cinema', dots: ['#050505', '#f2efe9', '#f2efe9'] },
  { id: 'darkgold',     name: 'Dark Gold',    dots: ['#0a0a0c', '#e3b04b', '#ffd98a'] },
  { id: 'neonred',      name: 'Neon Red',     dots: ['#0c0305', '#ff3b3b', '#ff8a7a'] },
  { id: 'cyberblue',    name: 'Cyber Blue',   dots: ['#030b1c', '#35c4ff', '#8ae2ff'] },
  { id: 'purplenight',  name: 'Purple Night', dots: ['#0d0618', '#a06bff', '#cba8ff'] },
  { id: 'graphite',     name: 'Graphite',     dots: ['#141518', '#c9cdd6', '#9aa0ad'] },
  { id: 'warmfilm',     name: 'Warm Film',    dots: ['#171008', '#ff9d45', '#ffc46b'] },
  { id: 'minimalwhite', name: 'Minimal White',dots: ['#f3f1ec', '#171510', '#b08850'] },
];
function applyTheme(id) {
  document.body.dataset.theme = id;
  store.set('theme', id);
  $('#panelThemeName').textContent = (THEMES.find(t => t.id === id) || {}).name || id;
  $$('.theme-swatch').forEach(b => b.classList.toggle('active', b.dataset.theme === id));
  const meta = $('meta[name="theme-color"]');
  if (meta) {
    const probe = getComputedStyle(document.body).getPropertyValue('--bg').trim();
    if (probe) meta.setAttribute('content', probe);
  }
}

/* ─────────────────────────────────────────────
   LAYOUT DEFINITIONS
───────────────────────────────────────────── */
const LAYOUTS = [
  { id: 'grid',      name: 'Cinematic Grid',   desc: 'Big posters, classic wall',        icon: 'M4 5h7v6H4zM13 5h7v6h-7zM4 13h7v6H4zM13 13h7v6h-7z' },
  { id: 'fullslider',name: 'Fullscreen Slider',desc: 'One film, edge to edge',           icon: 'M3 6h18v12H3z M3 6l4-2M21 6l-4-2' },
  { id: 'strip',     name: 'Film Strip',       desc: 'Horizontal reel, sprockets',       icon: 'M2 8h20v8H2z M6 8v8M12 8v8M18 8v8' },
  { id: 'editorial', name: 'Editorial',        desc: 'Magazine spread — image + type',   icon: 'M4 4h10v16H4z M17 6h3M17 10h3M17 14h3' },
  { id: 'mosaic',    name: 'Mosaic',           desc: 'Irregular editorial collage',      icon: 'M4 4h7v9H4zM14 4h6v5h-6zM14 12h6v8h-6zM4 16h7v4H4z' },
  { id: 'vposters',  name: 'Vertical Posters', desc: 'Portrait one-sheet wall',          icon: 'M5 4h4v16H5zM10.5 4h4v16h-4zM16 4h4v16h-4z' },
  { id: 'hshowcase', name: 'Horizontal Showcase', desc: 'Wide cinematic stills',         icon: 'M3 7h18v4H3zM3 13h18v4H3z' },
  { id: 'gallery',   name: 'Immersive Gallery', desc: 'Depth-driven 3D carousel',        icon: 'M2 10h6v6H2zM9 7h6v12H9zM16 10h6v6h-6z' },
];
const LAYOUT_BY_ID = Object.fromEntries(LAYOUTS.map(l => [l.id, l]));
function applyLayout(id, { animate = true } = {}) {
  state.layout = id;
  store.set('layout', id);
  const name = (LAYOUT_BY_ID[id] || {}).name || id;
  $('#layoutName').textContent = name;
  $('#panelLayoutName').textContent = name;
  $$('.layout-option').forEach(b => {
    const on = b.dataset.layout === id;
    b.classList.toggle('active', on);
    b.setAttribute('aria-pressed', on ? 'true' : 'false');
  });
  const stage = $('#stage');
  if (animate && !reduceMotion()) {
    stage.classList.add('switching');
    setTimeout(() => { renderStage(); requestAnimationFrame(() => stage.classList.remove('switching')); }, 180);
  } else {
    renderStage();
  }
}

/* ─────────────────────────────────────────────
   FILTERING + CATALOG OVERLAY
───────────────────────────────────────────── */
function visibleItems() {
  let list = state.items;
  if (state.activeCategory !== 'ALL') list = list.filter(i => i.category === state.activeCategory);
  if (state.activeCategory === 'ALL') {
    // stable: featured first, then longest duration, then title
    list = [...list].sort((a, b) => (b.featured - a.featured) || ((b.duration || 0) - (a.duration || 0)) || a.title.localeCompare(b.title));
  }
  return list;
}

/* ─────────────────────────────────────────────
   RENDER: CHIPS
───────────────────────────────────────────── */
function renderChips() {
  const row = $('#chipRow');
  const counts = {};
  state.items.forEach(i => { counts[i.category] = (counts[i.category] || 0) + 1; });
  const frag = document.createDocumentFragment();
  const mkChip = (id, label, count) => {
    const b = document.createElement('button');
    b.className = 'chip' + (state.activeCategory === id ? ' active' : '') + (count === 0 ? ' soon' : '');
    b.setAttribute('aria-pressed', state.activeCategory === id ? 'true' : 'false');
    b.innerHTML = `${escapeHtml(label)}<small>${count === 0 ? 'SOON' : pad2(count)}</small>`;
    b.addEventListener('click', () => { state.activeCategory = id; renderChips(); applyLayout(state.layout, { animate: true }); updateCount(); });
    frag.appendChild(b);
  };
  mkChip('ALL', 'All', state.items.length);
  CATEGORIES_FOR_CHIPS.forEach(cat => mkChip(cat, cat, counts[cat] || 0));
  row.replaceChildren(frag);
}
function updateCount() {
  const n = visibleItems().length;
  $('#catCount').textContent = `${n} ${n === 1 ? 'FILM' : 'FILMS'}`;
}
const CATEGORIES_FOR_CHIPS = ['MAIN TRAILERS', 'CINEMATIC', 'ANIMATION', 'GAME TRAILERS', 'SHORT FILMS', 'TEASERS', 'INTRO / OUTRO', 'FLOW CLIPS', 'EXPERIMENTAL'];

/* ─────────────────────────────────────────────
   CARD BUILDERS
───────────────────────────────────────────── */
const poster = i => media(i.big || i.thumb || i.poster || '');
const fmtMeta = i => [i.duration ? fmtTime(i.duration) + ' MIN' : null, i.fps ? Math.round(i.fps) + ' FPS' : (i.w ? `${i.w}×${i.h}` : null)].filter(Boolean).join(' · ');
const featBadge = i => i.featured ? '<span class="feat">FEATURED</span>' : '';

function cardHTML(i, idx) {
  return `
  <button class="fcard" data-open="${escapeHtml(i.id)}" aria-label="Play ${escapeHtml(i.title)}">
    <div class="fcard-media">
      ${featBadge(i)}
      <img loading="lazy" src="${escapeHtml(poster(i))}" alt="${escapeHtml(i.title)} — poster">
      <span class="badge-dur">${i.duration ? fmtTime(i.duration) : '—'}</span>
      <span class="fcard-play"><svg viewBox="0 0 24 24"><path d="M8 5.5v13l11-6.5z" fill="currentColor"/></svg></span>
    </div>
    <div class="fcard-body">
      <span class="fcard-cat">${escapeHtml(i.category)}</span>
      <span class="fcard-title">${escapeHtml(i.title)}</span>
      <span class="fcard-meta"><span>${fmtMeta(i) || 'VIDEO'}</span><span>${escapeHtml(i.year || '2026')}</span></span>
    </div>
  </button>`;
}

function renderStage() {
  const stage = $('#stage');
  const list = visibleItems();
  state.currentList = list;
  updateCount();

  // Empty (e.g. GAME TRAILERS — roadmap category)
  if (list.length === 0) {
    stage.innerHTML = `
      <div class="stage-empty">
        <span class="soon-badge">SOON</span>
        <h3>GAME TRAILERS — in production</h3>
        <p>No game-trailer cuts have shipped yet. The interactive WARSAW FIVE experience will land here — until then, the cinematic reels on the other tabs are the show.</p>
      </div>`;
    return;
  }

  const builders = { grid: buildGrid, fullslider: buildFullSlider, strip: buildStrip, editorial: buildEditorial, mosaic: buildMosaic, vposters: buildVerticalPosters, hshowcase: buildHShowcase, gallery: buildGallery };
  stage.innerHTML = (builders[state.layout] || buildGrid)(list);
  wireStage(stage, list);
}

const buildGrid = list => `<div class="l-grid">${list.map(cardHTML).join('')}</div>`;

function buildFullSlider(list) {
  state.fsIndex = Math.min(state.fsIndex, list.length - 1);
  return `
  <div class="l-fullslider" role="region" aria-label="Fullscreen trailer slider">
    ${list.map((i, n) => `
      <figure class="fs-slide${n === state.fsIndex ? ' active' : ''}" data-fs-slide="${n}">
        <img src="${escapeHtml(poster(i))}" alt="${escapeHtml(i.title)}" ${n === 0 ? '' : 'loading="lazy"'}>
      </figure>`).join('')}
    <div class="fs-inner">
      <div class="fs-index"><span data-fs-counter>${pad2(state.fsIndex + 1)} / ${pad2(list.length)}</span> · ${escapeHtml(list[state.fsIndex].category)}</div>
      <h3 class="fs-title" data-fs-title>${escapeHtml(list[state.fsIndex].title)}</h3>
      <p class="fs-desc" data-fs-desc>${escapeHtml(list[state.fsIndex].desc)}</p>
      <div class="fs-actions">
        <button class="fs-btn" data-open="${escapeHtml(list[state.fsIndex].id)}">▶&nbsp;PLAY</button>
        <a class="fs-ghost" data-fs-file href="${escapeHtml(media(list[state.fsIndex].path))}" target="_blank" rel="noopener">OPEN FILE&nbsp;↗</a>
      </div>
    </div>
    <button class="fs-arrow prev" data-fs-nav="-1" aria-label="Poprzedni"><svg viewBox="0 0 24 24"><path d="M14.5 5 8 12l6.5 7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></button>
    <button class="fs-arrow next" data-fs-nav="1" aria-label="Następny"><svg viewBox="0 0 24 24"><path d="M9.5 5 16 12l-6.5 7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></button>
    <div class="fs-progress" data-fs-counter2>${pad2(state.fsIndex + 1)} / ${pad2(list.length)}</div>
  </div>`;
}

const buildStrip = list => `
  <div class="l-strip" role="list" aria-label="Film strip">
    <div class="strip-track2">
      ${list.map((i, n) => `
        <button class="strip-item" role="listitem" data-open="${escapeHtml(i.id)}" aria-label="Play ${escapeHtml(i.title)}">
          <span class="strip-num">SCENE ${pad2(n + 1)}</span>
          ${featBadge(i)}
          <img loading="lazy" src="${escapeHtml(poster(i))}" alt="${escapeHtml(i.title)}">
          <span class="strip-cap">${escapeHtml(i.title)}</span>
        </button>`).join('')}
    </div>
  </div>`;

function buildEditorial(list) {
  const [lead, ...rest] = list;
  return `
  <div class="l-editorial">
    <button class="ed-feature" data-open="${escapeHtml(lead.id)}" aria-label="Play ${escapeHtml(lead.title)}">
      ${featBadge(lead)}
      <img src="${escapeHtml(poster(lead))}" alt="${escapeHtml(lead.title)}">
      <span class="ed-inner">
        <span class="ed-kicker">COVER STORY · ${escapeHtml(lead.category)}</span>
        <span class="ed-h">${escapeHtml(lead.title)}</span>
        <span class="ed-p">${escapeHtml(lead.desc)}</span>
      </span>
    </button>
    <div class="ed-list" role="list">
      <div class="ed-list-head"><span>INDEX</span><span>${pad2(rest.length)} MORE</span></div>
      ${rest.map((i, n) => `
        <button class="ed-row" role="listitem" data-open="${escapeHtml(i.id)}">
          <span class="ed-num">${pad2(n + 2)}</span>
          <img loading="lazy" src="${escapeHtml(media(i.thumb) || poster(i))}" alt="">
          <span><span class="ed-h4">${escapeHtml(i.title)}</span><small>${escapeHtml(i.category)} · ${i.duration ? fmtTime(i.duration) : '—'}</small></span>
        </button>`).join('')}
    </div>
  </div>`;
}

function mosaicClass(n) {
  // deterministic editorial rhythm: every 7th is big, some wide, some tall
  if (n % 11 === 0) return 'big';
  if (n % 5 === 3) return 'w2';
  if (n % 7 === 5) return 'h2';
  return '';
}
const buildMosaic = list => `
  <div class="l-mosaic">
    ${list.map((i, n) => `
      <button class="mz ${mosaicClass(n)}" data-open="${escapeHtml(i.id)}" aria-label="Play ${escapeHtml(i.title)}">
        ${featBadge(i)}
        <img loading="lazy" src="${escapeHtml(poster(i))}" alt="${escapeHtml(i.title)}">
        <span class="mz-cap">${escapeHtml(i.title)}</span>
      </button>`).join('')}
  </div>`;

const buildVerticalPosters = list => `
  <div class="l-vposters">
    ${list.map((i, n) => `
      <button class="vp" data-open="${escapeHtml(i.id)}" aria-label="Play ${escapeHtml(i.title)}">
        <span class="vp-frame">
          ${featBadge(i)}
          <img loading="lazy" src="${escapeHtml(poster(i))}" alt="${escapeHtml(i.title)} — one-sheet">
          <span class="vp-num">${pad2(n + 1)}</span>
          <span class="vp-title">${escapeHtml(i.title)}</span>
        </span>
        <span class="vp-cat">${escapeHtml(i.category)} · ${i.duration ? fmtTime(i.duration) : '—'}</span>
      </button>`).join('')}
  </div>`;

const buildHShowcase = list => `
  <div class="l-hshowcase">
    ${list.map((i, n) => `
      <button class="hs" data-open="${escapeHtml(i.id)}" aria-label="Play ${escapeHtml(i.title)}">
        <img loading="lazy" src="${escapeHtml(poster(i))}" alt="${escapeHtml(i.title)}">
        <span class="hs-inner">
          <span class="hs-index">${pad2(n + 1)} · ${escapeHtml(i.category)}</span>
          <span class="hs-title">${escapeHtml(i.title)}</span>
          <span class="hs-meta"><span>${i.duration ? fmtTime(i.duration) + ' MIN' : 'VIDEO'}</span><span>2026</span></span>
        </span>
      </button>`).join('')}
  </div>`;

function buildGallery(list) {
  state.galIndex = Math.min(state.galIndex, list.length - 1);
  return `
  <div class="l-gallery" role="region" aria-label="Immersive gallery">
    <div class="gal-track" id="galTrack">
      ${list.map((i, n) => `
        <figure class="gal-item" data-gal="${n}">
          <img loading="lazy" src="${escapeHtml(poster(i))}" alt="${escapeHtml(i.title)}">
          <figcaption><span>${escapeHtml(i.title)}</span><small>${escapeHtml(i.category)}</small></figcaption>
        </figure>`).join('')}
    </div>
    <div class="gal-nav">
      <button class="gal-arrow" data-gal-nav="-1" aria-label="Poprzedni"><svg viewBox="0 0 24 24"><path d="M14.5 5 8 12l6.5 7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></button>
      <div class="gal-dots">${list.map((_, n) => `<span class="gal-dot" data-gal-dot="${n}"></span>`).join('')}</div>
      <button class="gal-arrow" data-gal-nav="1" aria-label="Następny"><svg viewBox="0 0 24 24"><path d="M9.5 5 16 12l-6.5 7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></button>
    </div>
  </div>`;
}

function layoutGallery(track, index, count) {
  $$('.gal-item', track).forEach((el, n) => {
    let off = n - index;
    // wrap both ways so the carousel never dead-ends
    if (off > count / 2) off -= count;
    if (off < -count / 2) off += count;
    const abs = Math.abs(off);
    const show = abs <= 2;
    el.style.opacity = show ? String(1 - abs * 0.38) : '0';
    el.style.pointerEvents = abs === 0 ? 'auto' : 'none';
    el.style.zIndex = String(20 - abs);
    el.style.transform = `translate(${off * 58}%, 0) translateZ(${-abs * 210}px) rotateY(${off * -18}deg) scale(${1 - abs * 0.08})`;
    el.classList.toggle('is-active', abs === 0);
    el.setAttribute('aria-hidden', abs === 0 ? 'false' : 'true');
  });
  $$('.gal-dot', track.parentElement).forEach((d, n) => d.classList.toggle('active', n === ((index % count) + count) % count));
}

function wireStage(stage, list) {
  // card / poster clicks → player
  $$('[data-open]', stage).forEach(el => el.addEventListener('click', e => { e.preventDefault(); openPlayer(el.dataset.open); }));
  // fullscreen slider
  const fs = $('.l-fullslider', stage);
  if (fs) {
    const showFs = n => {
      state.fsIndex = (n + list.length) % list.length;
      $$('.fs-slide', fs).forEach((s, k) => s.classList.toggle('active', k === state.fsIndex));
      const it = list[state.fsIndex];
      $('[data-fs-counter]', fs).textContent = `${pad2(state.fsIndex + 1)} / ${pad2(list.length)} · ${it.category}`;
      $('[data-fs-counter2]', fs).textContent = `${pad2(state.fsIndex + 1)} / ${pad2(list.length)}`;
      $('[data-fs-title]', fs).textContent = it.title;
      $('[data-fs-desc]', fs).textContent = it.desc || '';
      $('.fs-btn', fs).dataset.open = it.id;
      const fileLink = $('[data-fs-file]', fs); if (fileLink) fileLink.href = media(it.path);
    };
    $$('[data-fs-nav]', fs).forEach(b => b.addEventListener('click', () => showFs(state.fsIndex + Number(b.dataset.fsNav))));
    fs.addEventListener('keydown', e => {
      if (e.key === 'ArrowLeft') showFs(state.fsIndex - 1);
      if (e.key === 'ArrowRight') showFs(state.fsIndex + 1);
    });
  }
  // gallery
  const track = $('#galTrack');
  if (track) {
    layoutGallery(track, state.galIndex, list.length);
    const nav = d => { state.galIndex = (state.galIndex + d + list.length) % list.length; layoutGallery(track, state.galIndex, list.length); };
    $$('[data-gal-nav]', stage).forEach(b => b.addEventListener('click', () => nav(Number(b.dataset.galNav))));
    $$('.gal-item', track).forEach(el => el.addEventListener('click', () => {
      const n = Number(el.dataset.gal);
      if (n === state.galIndex) openPlayer(list[n].id);
      else { state.galIndex = n; layoutGallery(track, state.galIndex, list.length); }
    }));
    $$('.gal-dot', stage).forEach(d => d.addEventListener('click', () => { state.galIndex = Number(d.dataset.galDot); layoutGallery(track, state.galIndex, list.length); }));
  }
  // strip: wheel → horizontal scroll
  const strip = $('.l-strip', stage);
  if (strip) strip.addEventListener('wheel', e => {
    if (Math.abs(e.deltaY) > Math.abs(e.deltaX)) { e.preventDefault(); strip.scrollLeft += e.deltaY; }
  }, { passive: false });
}

/* ─────────────────────────────────────────────
   HERO
───────────────────────────────────────────── */
let heroTimer = null, heroSwapToken = 0;
const HERO_DWELL = 9000;
function heroItem() { const id = state.heroIds[state.heroIndex]; return state.items.find(i => i.id === id); }
function renderHeroChrome() {
  const it = heroItem(); if (!it) return;
  const n = state.heroIds.length;
  $('#heroIndex').textContent = pad2(state.heroIndex + 1);
  $('#heroTotal').textContent = pad2(n);
  $('#heroCategory').textContent = it.category;
  $('#heroDuration').textContent = fmtTime(it.duration);
  $('#heroTitle').textContent = it.title.replace(/\s*—.*$/, '').trim() || it.title;
  $('#heroDesc').textContent = it.desc;
  $$('#heroTicks button').forEach((t, k) => t.classList.toggle('active', k === state.heroIndex));
}
function heroNext(dir = 1, manual = false) {
  const n = state.heroIds.length; if (!n) return;
  const token = ++heroSwapToken;
  state.heroIndex = (state.heroIndex + dir + n) % n;
  const it = heroItem();
  const video = $('#heroVideo');
  const burn = $('#filmBurn');
  if (burn && !reduceMotion()) { burn.classList.remove('go'); void burn.offsetWidth; burn.classList.add('go'); }
  renderHeroChrome();
  const swap = () => {
    if (token !== heroSwapToken) return; // a newer swap superseded us
    video.src = media(it.path);
    video.poster = media(it.big || it.thumb || '');
    video.load();
    const p = video.play(); if (p && p.catch) p.catch(() => {});
    video.classList.remove('kb'); void video.offsetWidth; video.classList.add('kb');
    const leak = $('#lightLeak');
    if (leak && store.get('leak', true) && !reduceMotion()) { leak.classList.remove('go'); void leak.offsetWidth; leak.classList.add('go'); }
  };
  if (reduceMotion()) swap(); else setTimeout(swap, 260);
  if (manual) restartHeroTimer();
}
function restartHeroTimer() {
  clearInterval(heroTimer);
  if (reduceMotion() || store.get('heroAutoplay', true) === false) return;
  heroTimer = setInterval(() => heroNext(1, false), HERO_DWELL);
}
function buildHeroTicks() {
  $('#heroTicks').innerHTML = state.heroIds.map((_, n) => `<button data-hero-tick="${n}" aria-label="Materiał ${n + 1}"></button>`).join('');
  $$('#heroTicks button').forEach(b => b.addEventListener('click', () => {
    const n = Number(b.dataset.heroTick);
    if (n !== state.heroIndex) { state.heroIndex = n; heroSwapToken++; const it = heroItem(); const video = $('#heroVideo'); video.src = media(it.path); video.poster = media(it.big || it.thumb || ''); video.load(); video.play().catch(() => {}); }
    restartHeroTimer(); renderHeroChrome();
  }));
}

/* ─────────────────────────────────────────────
   PLAYER
───────────────────────────────────────────── */
const player = $('#player'), pVideo = $('#playerVideo');
let idleTimer = null, lastFocus = null;

function currentItem() { return state.currentList[state.playerIndex] || null; }
function openPlayer(id) {
  let idx = state.currentList.findIndex(i => i.id === id);
  if (idx === -1) { state.currentList = visibleItems(); idx = state.currentList.findIndex(i => i.id === id); }
  if (idx === -1) return;
  state.playerIndex = idx;
  lastFocus = document.activeElement;
  loadPlayerItem(idx, true);
  player.classList.add('open');
  player.setAttribute('aria-hidden', 'false');
  document.body.style.overflow = 'hidden';
  $('#pmToggle').focus({ preventScroll: true });
}
function closePlayer() {
  player.classList.remove('open', 'playing', 'idle');
  player.setAttribute('aria-hidden', 'true');
  pVideo.pause();
  pVideo.removeAttribute('src');
  pVideo.load();
  document.body.style.overflow = '';
  clearTimeout(idleTimer);
  if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
  if (lastFocus && lastFocus.focus) lastFocus.focus({ preventScroll: true });
}
function loadPlayerItem(idx, autoplay) {
  const it = state.currentList[idx]; if (!it) return;
  state.playerIndex = idx;
  $('#playerError').hidden = true;
  pVideo.src = media(it.path);
  pVideo.poster = media(it.big || it.thumb || '');
  pVideo.volume = Number(store.get('volume', 85)) / 100;
  pVideo.muted = store.get('muted', false);
  $('#pmVolume').value = String(Math.round(pVideo.volume * 100));
  $('#pmCategory').textContent = it.category + (it.featured ? ' · FEATURED' : '');
  $('#pmTitle').textContent = it.title;
  $('#pmCounter').textContent = `${pad2(idx + 1)} / ${pad2(state.currentList.length)}`;
  $('#pmDur').textContent = fmtTime(it.duration);
  $('#pmPlayed').style.width = '0%';
  $('#pmBuffered').style.width = '0%';
  $('#pmKnob').style.left = '0%';
  $('#pmTime').textContent = '0:00';
  $('#pmProgress').setAttribute('aria-valuenow', '0');
  const flash = $('#playerFlash');
  if (flash && !reduceMotion()) { flash.classList.remove('go'); void flash.offsetWidth; flash.classList.add('go'); }
  if (autoplay) pVideo.play().catch(() => { /* user gesture required — tap to play */ });
  armIdleTimer();
}
function stepPlayer(dir) {
  const n = state.currentList.length; if (!n) return;
  loadPlayerItem((state.playerIndex + dir + n) % n, true);
}
function togglePlay() {
  if (pVideo.paused) pVideo.play().catch(() => {}); else pVideo.pause();
}
function armIdleTimer() {
  clearTimeout(idleTimer);
  player.classList.remove('idle');
  idleTimer = setTimeout(() => { if (!pVideo.paused) player.classList.add('idle'); }, 2800);
}
function seekFromEvent(e, bar) {
  const rect = bar.getBoundingClientRect();
  const x = (e.clientX ?? (e.touches && e.touches[0].clientX) ?? 0) - rect.left;
  const ratio = Math.min(1, Math.max(0, x / rect.width));
  if (pVideo.duration && Number.isFinite(pVideo.duration)) pVideo.currentTime = ratio * pVideo.duration;
}

/* ─────────────────────────────────────────────
   TICKER — duplicate content for seamless loop
───────────────────────────────────────────── */
function setupTicker() {
  const track = $('#tickerTrack');
  track.innerHTML += track.innerHTML;
}

/* ─────────────────────────────────────────────
   PANEL + TOGGLES
───────────────────────────────────────────── */
function setPanel(open) {
  $('#settingsPanel').classList.toggle('on', open);
  $('#panelBackdrop').classList.toggle('on', open);
  $('#settingsPanel').setAttribute('aria-hidden', open ? 'false' : 'true');
  document.body.style.overflow = open ? 'hidden' : '';
  if (open) $('#settingsClose').focus({ preventScroll: true });
}
function buildLayoutOptions() {
  $('#layoutGrid').innerHTML = LAYOUTS.map(l => `
    <button class="layout-option" data-layout="${l.id}" aria-pressed="false">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round"><path d="${l.icon}"/></svg>
      <span><b>${escapeHtml(l.name)}</b><small>${escapeHtml(l.desc)}</small></span>
    </button>`).join('');
  $$('.layout-option').forEach(b => b.addEventListener('click', () => applyLayout(b.dataset.layout)));
}
function buildThemeSwatches() {
  $('#themeGrid').innerHTML = THEMES.map(t => `
    <button class="theme-swatch" data-theme="${t.id}" aria-label="Theme ${escapeHtml(t.name)}">
      <span class="theme-dots">${t.dots.map(c => `<i style="background:${c}"></i>`).join('')}</span>
      <small>${escapeHtml(t.name)}</small>
    </button>`).join('');
  $$('.theme-swatch').forEach(b => b.addEventListener('click', () => applyTheme(b.dataset.theme)));
}
function bindToggle(id, key, initial, apply) {
  const el = $(id);
  const set = v => { el.setAttribute('aria-checked', v ? 'true' : 'false'); apply(v); store.set(key, v); };
  el.addEventListener('click', () => set(el.getAttribute('aria-checked') !== 'true'));
  set(initial);
}

/* ─────────────────────────────────────────────
   BOOT
───────────────────────────────────────────── */
function inlineCatalog() {
  // The build inlines the catalogue so the page renders without a network
  // round-trip (and survives a cached/blocked flow.json).
  const el = document.getElementById('flowData');
  if (!el) return null;
  try { return JSON.parse(el.textContent); } catch { return null; }
}

function showBootNotice(text) {
  // Never replace the server-rendered cards: they are the fallback.
  let box = document.getElementById('flowNotice');
  if (!box) {
    box = document.createElement('p');
    box.id = 'flowNotice';
    box.className = 'flow-notice';
    box.setAttribute('role', 'status');
    const stage = $('#stage');
    stage.parentNode.insertBefore(box, stage);
  }
  box.textContent = text;
}

async function boot() {
  let data = inlineCatalog();
  if (!data || !Array.isArray(data.items) || !data.items.length) {
    try {
      const res = await fetch('flow.json', { cache: 'no-cache' });
      if (!res.ok) throw new Error(`flow.json ${res.status}`);
      data = await res.json();
    } catch (err) {
      showBootNotice('Interaktywny katalog nie wystartował — poniżej statyczna lista filmów. / Interactive catalogue unavailable, showing the static list.');
      console.warn('[FLOW] catalog unavailable:', err);
      return;
    }
  }
  state.items = data.items;
  state.heroIds = data.hero && data.hero.length ? data.hero : data.items.filter(i => i.featured).map(i => i.id);

  buildHeroTicks();
  buildLayoutOptions();
  buildThemeSwatches();
  applyTheme(store.get('theme', 'darkgold'));
  renderChips();
  setupTicker();
  applyLayout(state.layout, { animate: false });

  // toggles
  bindToggle('#toggleGrain', 'grain', store.get('grain', true), v => $('#grain').classList.toggle('off', !v));
  bindToggle('#toggleLeak', 'leak', store.get('leak', true), () => {});
  bindToggle('#toggleBars', 'bars', store.get('bars', false), v => $('#cinemaBars').classList.toggle('on', v));
  bindToggle('#toggleMotion', 'reduceMotion', store.get('reduceMotion', false), v => document.body.classList.toggle('reduce-motion', v));

  // hero: load first featured, then rotate
  state.heroIndex = 0;
  const first = heroItem();
  const heroVideo = $('#heroVideo');
  if (first) {
    heroVideo.src = media(first.path);
    heroVideo.poster = media(first.big || first.thumb || '');
    heroVideo.play().catch(() => {});
  }
  renderHeroChrome();
  restartHeroTimer();
  document.documentElement.dataset.flowBooted = '1';
  $('#heroNext').addEventListener('click', () => heroNext(1, true));
  $('#heroPrev').addEventListener('click', () => heroNext(-1, true));
  $('#heroPlay').addEventListener('click', () => { const it = heroItem(); if (it) openPlayer(it.id); });

  // topbar shadow on scroll
  const onScroll = () => $('#flowTop').classList.toggle('scrolled', window.scrollY > 40);
  window.addEventListener('scroll', onScroll, { passive: true }); onScroll();

  // panel open/close
  $('#settingsOpen').addEventListener('click', () => setPanel(true));
  $('#layoutOpen').addEventListener('click', () => setPanel(true));
  $('#settingsClose').addEventListener('click', () => setPanel(false));
  $('#panelBackdrop').addEventListener('click', () => setPanel(false));

  // player wiring
  $('#pmClose').addEventListener('click', closePlayer);
  $('#pmToggle').addEventListener('click', togglePlay);
  $('#pmNext').addEventListener('click', () => stepPlayer(1));
  $('#pmPrev').addEventListener('click', () => stepPlayer(-1));
  $('#pmEdgeNext').addEventListener('click', () => stepPlayer(1));
  $('#pmEdgePrev').addEventListener('click', () => stepPlayer(-1));
  pVideo.addEventListener('click', togglePlay);
  pVideo.addEventListener('play', () => { player.classList.add('playing'); armIdleTimer(); });
  pVideo.addEventListener('pause', () => { player.classList.remove('playing', 'idle'); clearTimeout(idleTimer); });
  pVideo.addEventListener('ended', () => stepPlayer(1));
  pVideo.addEventListener('error', () => {
    $('#playerError').hidden = false;
    const it = currentItem();
    if (it) $('#playerErrorLink').href = media(it.path);
  });
  pVideo.addEventListener('timeupdate', () => {
    if (!pVideo.duration || !Number.isFinite(pVideo.duration)) return;
    const r = pVideo.currentTime / pVideo.duration;
    $('#pmPlayed').style.width = `${r * 100}%`;
    $('#pmKnob').style.left = `${r * 100}%`;
    $('#pmTime').textContent = fmtTime(pVideo.currentTime);
    $('#pmProgress').setAttribute('aria-valuenow', String(Math.round(r * 100)));
  });
  pVideo.addEventListener('progress', () => {
    try {
      if (pVideo.buffered.length && pVideo.duration) {
        $('#pmBuffered').style.width = `${(pVideo.buffered.end(pVideo.buffered.length - 1) / pVideo.duration) * 100}%`;
      }
    } catch { /* seek edge cases */ }
  });
  pVideo.addEventListener('loadedmetadata', () => { $('#pmDur').textContent = fmtTime(pVideo.duration); });
  const bar = $('#pmProgress');
  let scrubbing = false;
  bar.addEventListener('pointerdown', e => { scrubbing = true; bar.setPointerCapture(e.pointerId); seekFromEvent(e, bar); });
  bar.addEventListener('pointermove', e => { if (scrubbing) seekFromEvent(e, bar); });
  bar.addEventListener('pointerup', () => { scrubbing = false; });
  bar.addEventListener('pointercancel', () => { scrubbing = false; });
  bar.addEventListener('keydown', e => {
    if (e.key === 'ArrowLeft') { e.preventDefault(); pVideo.currentTime = Math.max(0, pVideo.currentTime - 5); }
    if (e.key === 'ArrowRight') { e.preventDefault(); pVideo.currentTime = Math.min(pVideo.duration || 0, pVideo.currentTime + 5); }
  });
  $('#pmVolume').addEventListener('input', e => {
    const v = Number(e.target.value) / 100;
    pVideo.volume = v; pVideo.muted = v === 0;
    store.set('volume', e.target.value); store.set('muted', pVideo.muted);
  });
  $('#pmMute').addEventListener('click', () => { pVideo.muted = !pVideo.muted; store.set('muted', pVideo.muted); });
  $('#pmFullscreen').addEventListener('click', () => {
    if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
    else (player.requestFullscreen || pVideo.requestFullscreen).call(player.requestFullscreen ? player : pVideo).catch(() => {});
  });
  ['pointermove', 'touchstart', 'keydown'].forEach(evt => player.addEventListener(evt, armIdleTimer, { passive: true }));

  // keyboard shortcuts (player + panel)
  document.addEventListener('keydown', e => {
    const tag = (e.target.tagName || '').toLowerCase();
    const typing = tag === 'input' || tag === 'textarea' || e.target.isContentEditable;
    if (typing) return;
    const panelOpen = $('#settingsPanel').classList.contains('on');
    if (e.key === 'Escape') { if (panelOpen) setPanel(false); else if (player.classList.contains('open')) closePlayer(); return; }
    if (player.classList.contains('open')) {
      switch (e.key.toLowerCase()) {
        case ' ': e.preventDefault(); togglePlay(); break;
        case 'arrowleft': stepPlayer(-1); break;
        case 'arrowright': stepPlayer(1); break;
        case 'arrowup': e.preventDefault(); pVideo.volume = Math.min(1, pVideo.volume + 0.1); $('#pmVolume').value = String(Math.round(pVideo.volume * 100)); break;
        case 'arrowdown': e.preventDefault(); pVideo.volume = Math.max(0, pVideo.volume - 0.1); $('#pmVolume').value = String(Math.round(pVideo.volume * 100)); break;
        case 'm': pVideo.muted = !pVideo.muted; break;
        case 'f': $('#pmFullscreen').click(); break;
      }
    } else if (!panelOpen) {
      if (e.key === '1') applyLayout('grid');
      else if (e.key === '2') applyLayout('fullslider');
      else if (e.key === '8') applyLayout('gallery');
    }
  });
}

boot();
