/* ==========================================================================
   WARSAW FIVE — appearance switcher (page layouts & color palettes)
   Classic script shared by index.html and catalog.html.
   Applies <html data-theme="…"> / <html data-layout="…"> from localStorage
   (wf-theme / wf-layout), renders a floating dock (bottom-right) with two
   groups × 8 choices, persists the selection and syncs the <meta theme-color>.
   Bilingual (EN / PL); follows the document language at render time.
   ========================================================================== */
(function () {
  'use strict';

  var THEMES = [
    { id: 'noir',       en: 'Cinematic Noir',    pl: 'Kinowy Noir',      bg: '#0a0c0f', ac: '#e5a340' },
    { id: 'paper',      en: 'Paper Editorial',   pl: 'Papier redakcyjny', bg: '#f3eee3', ac: '#a85e14' },
    { id: 'sepia',      en: 'Sepia Archive',     pl: 'Sepia archiwalna', bg: '#171008', ac: '#d98841' },
    { id: 'midnight',   en: 'Midnight Petrol',   pl: 'Północny petrol',   bg: '#060f16', ac: '#45c0b4' },
    { id: 'propaganda', en: 'Propaganda Oxblood',pl: 'Propaganda bordo', bg: '#160a09', ac: '#d8432a' },
    { id: 'forest',     en: 'Forest Brass',      pl: 'Leśny mosiądz',    bg: '#0b1310', ac: '#c29a3b' },
    { id: 'synth',      en: 'Neon Dusk',         pl: 'Neonowy zmierzch', bg: '#100722', ac: '#ff5fa8' },
    { id: 'mono',       en: 'Mono Slate',        pl: 'Monochrom',        bg: '#0f1011', ac: '#e8e8e6' }
  ];

  var S = '<svg viewBox="0 0 24 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">';
  var E = '</svg>';
  var LAYOUTS = [
    { id: 'classic',   en: 'Classic',        pl: 'Klasyczny',        glyph: S + '<rect x="1" y="1" width="22" height="5" rx="1"/><rect x="1" y="8.5" width="9" height="6.5"/><rect x="12" y="8.5" width="11" height="6.5"/>' + E },
    { id: 'editorial', en: 'Editorial',      pl: 'Edytorski',        glyph: S + '<path d="M2 3h9M2 6.5h20M2 10h20M2 13.5h13"/>' + E },
    { id: 'compact',   en: 'Compact',        pl: 'Kompaktowy',       glyph: S + '<path d="M2 2.5h20M2 5.5h20M2 8.5h20M2 11.5h20M2 14.5h20"/>' + E },
    { id: 'wide',      en: 'Gallery Wide',   pl: 'Szeroka galeria',  glyph: S + '<rect x="0.5" y="2.5" width="23" height="11"/>' + E },
    { id: 'brutal',    en: 'Brutalist',      pl: 'Brutalistyczny',   glyph: S + '<rect x="1" y="1" width="22" height="14" stroke-width="2.4"/><path d="M5 12L12 4"/>' + E },
    { id: 'soft',      en: 'Soft Round',     pl: 'Miękki',           glyph: S + '<rect x="1" y="1" width="22" height="14" rx="6"/><path d="M6 8h12M6 11h8"/>' + E },
    { id: 'app',       en: 'Screening Room', pl: 'Sala projekcyjna', glyph: S + '<rect x="1" y="1" width="22" height="14" rx="2"/><path d="M8.5 1v14"/><path d="M3.6 5h2M3.6 8h2"/>' + E },
    { id: 'poster',    en: 'Poster',         pl: 'Plakatowy',        glyph: S + '<rect x="4.5" y="1" width="15" height="14"/><path d="M9.8 12.2L12 4.5l2.2 7.7M10.5 9.8h3"/>' + E }
  ];

  var I18N = {
    en: {
      fab: 'Toggle appearance settings (layout & color)',
      title: 'Appearance',
      hint: 'Esc',
      layout: 'Page layout',
      color: 'Color palette'
    },
    pl: {
      fab: 'Przełącz ustawienia wyglądu (układ i kolorystyka)',
      title: 'Wygląd',
      hint: 'Esc',
      layout: 'Układ strony',
      color: 'Kolorystyka'
    }
  };

  function lang() {
    return (document.documentElement.lang || 'en').toLowerCase().indexOf('pl') === 0 ? 'pl' : 'en';
  }
  function t() {
    return I18N[lang()];
  }
  function store(k) {
    try { return window.localStorage.getItem(k); } catch (e) { return null; }
  }
  function save(k, v) {
    try { window.localStorage.setItem(k, v); } catch (e) { /* private mode */ }
  }
  function norm(value, list, fallback) {
    for (var i = 0; i < list.length; i++) if (list[i].id === value) return value;
    return fallback;
  }
  function name(entry) {
    return lang() === 'pl' ? entry.pl : entry.en;
  }

  var root = document.documentElement;
  var state = {
    theme: norm(store('wf-theme'), THEMES, 'noir'),
    layout: norm(store('wf-layout'), LAYOUTS, 'classic')
  };

  function syncMetaThemeColor() {
    try {
      var meta = document.querySelector('meta[name="theme-color"]');
      if (!meta) return;
      var bg = window.getComputedStyle(root).getPropertyValue('--bg').trim();
      if (bg) meta.setAttribute('content', bg);
    } catch (e) { /* jsdom & co — non-fatal */ }
  }

  function syncPressed() {
    var chips = document.querySelectorAll('.wf-chip');
    for (var i = 0; i < chips.length; i++) {
      var chip = chips[i];
      var on = chip.getAttribute('data-id') === (chip.getAttribute('data-kind') === 'theme' ? state.theme : state.layout);
      chip.setAttribute('aria-pressed', on ? 'true' : 'false');
    }
  }

  function apply(commit) {
    root.setAttribute('data-theme', state.theme);
    root.setAttribute('data-layout', state.layout);
    if (commit) {
      save('wf-theme', state.theme);
      save('wf-layout', state.layout);
    }
    syncPressed();
    syncMetaThemeColor();
  }

  function chipButton(kind, entry) {
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'wf-chip';
    b.setAttribute('data-kind', kind);
    b.setAttribute('data-id', entry.id);
    b.setAttribute('aria-pressed', 'false');
    if (kind === 'theme') {
      b.innerHTML = '<span class="wf-swatch" style="--sw-bg:' + entry.bg + ';--sw-ac:' + entry.ac + '"></span>' +
        '<span class="wf-chip__name"></span>';
    } else {
      b.innerHTML = '<span class="wf-glyph">' + entry.glyph + '</span>' +
        '<span class="wf-chip__name"></span>';
    }
    b.addEventListener('click', function () {
      if (kind === 'theme') state.theme = entry.id; else state.layout = entry.id;
      apply(true);
    });
    return b;
  }

  /* --- build dock -------------------------------------------------------- */
  var wrap = document.createElement('div');
  wrap.className = 'wf-switch';
  wrap.innerHTML =
    '<button type="button" class="wf-switch__fab" aria-expanded="false" aria-controls="wfPanel">' +
      '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true">' +
        '<circle cx="12" cy="12" r="8.4"/>' +
        '<path d="M12 3.6a8.4 8.4 0 0 1 0 16.8Z" fill="currentColor" stroke="none"/>' +
      '</svg>' +
    '</button>' +
    '<div class="wf-panel" id="wfPanel" role="dialog" aria-modal="false" data-open="false">' +
      '<div class="wf-panel__head"><p class="wf-panel__title"></p><span class="wf-panel__hint"></span></div>' +
      '<div class="wf-group"><p class="wf-group__label" data-group="layout"></p><div class="wf-grid" data-grid="layout"></div></div>' +
      '<div class="wf-group"><p class="wf-group__label" data-group="color"></p><div class="wf-grid" data-grid="theme"></div></div>' +
    '</div>';

  var fab = wrap.querySelector('.wf-switch__fab');
  var panel = wrap.querySelector('.wf-panel');
  var gridLayout = wrap.querySelector('[data-grid="layout"]');
  var gridTheme = wrap.querySelector('[data-grid="theme"]');
  var i;
  for (i = 0; i < LAYOUTS.length; i++) gridLayout.appendChild(chipButton('layout', LAYOUTS[i]));
  for (i = 0; i < THEMES.length; i++) gridTheme.appendChild(chipButton('theme', THEMES[i]));

  function updateLabels() {
    var d = t();
    fab.setAttribute('aria-label', d.fab);
    wrap.querySelector('.wf-panel__title').textContent = d.title;
    wrap.querySelector('.wf-panel__hint').textContent = d.hint;
    wrap.querySelector('[data-group="layout"]').textContent = d.layout;
    wrap.querySelector('[data-group="color"]').textContent = d.color;
    var chips = wrap.querySelectorAll('.wf-chip');
    for (var j = 0; j < chips.length; j++) {
      var chip = chips[j];
      var kind = chip.getAttribute('data-kind');
      var list = kind === 'theme' ? THEMES : LAYOUTS;
      for (var k = 0; k < list.length; k++) {
        if (list[k].id === chip.getAttribute('data-id')) {
          chip.querySelector('.wf-chip__name').textContent = name(list[k]);
          chip.setAttribute('aria-label', name(list[k]));
          break;
        }
      }
    }
  }

  function setOpen(open, returnFocus) {
    panel.setAttribute('data-open', open ? 'true' : 'false');
    fab.setAttribute('aria-expanded', open ? 'true' : 'false');
    if (open) {
      var first = panel.querySelector('.wf-chip[aria-pressed="true"]') || panel.querySelector('.wf-chip');
      if (first) first.focus();
    } else if (returnFocus !== false) {
      fab.focus();
    }
  }

  fab.addEventListener('click', function () {
    setOpen(panel.getAttribute('data-open') !== 'true');
  });

  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && panel.getAttribute('data-open') === 'true') setOpen(false);
  });

  document.addEventListener('click', function (e) {
    if (panel.getAttribute('data-open') === 'true' && !wrap.contains(e.target)) setOpen(false, false);
  });

  /* Re-label when the site's PL/EN toggle flips <html lang> */
  document.addEventListener('click', function (e) {
    var btn = e.target && e.target.closest ? e.target.closest('.lang-btn') : null;
    if (btn) window.setTimeout(updateLabels, 60);
  }, true);

  document.body.appendChild(wrap);
  updateLabels();
  apply(false);
})();
