/* ==========================================================================
   WARSAW FIVE — portfolio runtime
   Vanilla ES module. Renders every section from assets/data/project.json and
   drives the navigation, filters and lightbox. No dependencies.
   ========================================================================== */

const IMG = 'assets/img/';
const THUMBS = 'assets/thumbs/';

/** @type {any} */
let DATA = null;
/** @type {Record<string, {thumb:string,thumb2x:string,webp:string,width:number,height:number}>} */
let MANIFEST = {};

const $ = (sel, root = document) => /** @type {HTMLElement|null} */ (root.querySelector(sel));
const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));

/* ---------- helpers ------------------------------------------------------ */

const esc = (value) =>
  String(value ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

/** Resolve an image key (e.g. "scenes/foo.png") to its derivatives. */
function art(key) {
  const clean = String(key).replace(/^assets\/img\//, '');
  const m = MANIFEST[clean];
  const base = clean.replace(/\.png$/i, '');
  const fallback = {
    src: IMG + clean,
    thumb: THUMBS + base + '.webp',
    thumb2x: THUMBS + base + '@2x.webp',
    webp: 'assets/img-webp/' + base + '.webp',
    width: 1600,
    height: 900,
  };
  return { ...fallback, ...(m || {}) };
}

/**
 * Responsive <picture> markup: WebP srcset for modern browsers, PNG as the
 * fallback, explicit width/height so nothing shifts while loading.
 *
 * @param {string} key manifest key, e.g. "scenes/scene-01-night-tram-chase.png"
 * @param {object} opts
 */
function picture(key, { alt = '', sizes = '100vw', loading = 'lazy', cls = '', priority = false } = {}) {
  const a = art(key);
  const w = a.width || 1600;
  const h = a.height || 900;
  const srcset = `${a.thumb} 720w, ${a.thumb2x} 1400w`;
  return `<picture>
      <source type="image/webp" srcset="${srcset}" sizes="${sizes}">
      <img src="${a.src}" width="${w}" height="${h}" alt="${esc(alt)}"
        loading="${priority ? 'eager' : loading}" decoding="async"
        ${cls ? `class="${cls}"` : ''} data-full="${a.webp}">
    </picture>`;
}

/**
 * Inside <picture> the layout rules must target the img, and the wrapper must
 * fill its frame.
 */
function fill(key, opts) {
  return picture(key, { ...opts, cls: ((opts && opts.cls) || '') + ' fill' });
}

/** Build one gallery entry used by the lightbox. */
function entry(key, title, caption, category) {
  const a = art(key);
  return {
    key,
    title,
    caption,
    category,
    thumb: a.thumb,
    thumb2x: a.thumb2x,
    webp: a.webp,
    src: a.src,
    width: a.width,
    height: a.height,
  };
}

/* ---------- render: overview -------------------------------------------- */

function renderOverview() {
  $$('[data-bind]').forEach((el) => {
    const key = el.dataset.bind;
    if (key && DATA.project[key]) el.textContent = DATA.project[key];
  });

  const counts = [
    ['Character designs', DATA.characters.length],
    ['Portraits', DATA.characters.length],
    ['Supporting cast', (DATA.supporting || []).length],
    ['Model sheets', DATA.characters.filter((c) => c.turnaround).length],
    ['Locations & environments', DATA.locations.length],
    ['Scene illustrations', DATA.scenes.filter((s) => !s.pending).length],
    ['Background plates', DATA.backgrounds.length],
    ['Expression studies', DATA.characters.filter((c) => c.expression).length],
    ['Props & hero objects', (DATA.props || []).length],
    ['Vehicle designs', (DATA.vehicles || []).length],
    ['Style studies', DATA.styles.length],
    ['Concept art studies', DATA.conceptArt.filter((i) => !i.pending).length],
  ];
  const list = $('#insideList');
  if (list) {
    list.innerHTML = counts
      .map(([label, n]) => `<li><span>${esc(label)}</span><b>${n}</b></li>`)
      .join('');
  }

  const total = counts.reduce((sum, [, n]) => sum + n, 0) + DATA.reference.length;
  const artCount = $('#artCount');
  if (artCount) artCount.textContent = String(total);
}

/* ---------- render: characters ------------------------------------------ */

function renderCharacters() {
  const strip = $('#characterStrip');
  const profiles = $('#profiles');
  if (!strip || !profiles || !DATA) return;

  strip.innerHTML = DATA.characters
    .map((c, i) => {
      return `<a class="strip-card reveal" href="#character-${esc(c.id)}" data-character="${esc(c.id)}"
          aria-label="${esc(c.name)} — ${esc(c.role)}">
          ${fill('characters/portraits/' + (c.slug || c.id) + '-portrait.png', {
            alt: 'Portrait of ' + c.name,
            sizes: '(max-width: 720px) 45vw, 20vw',
          })}
          <figcaption>
            <span class="strip-name">${esc(c.shortName)}</span>
            <span class="strip-role">${esc(c.role)}</span>
          </figcaption>
        </a>`;
    })
    .join('');

  profiles.innerHTML = DATA.characters
    .map((c, i) => {
      const portrait = art('characters/portraits/' + (c.slug || c.id) + '-portrait.png');
      const full = art('characters/full-body/' + (c.slug || c.id) + '-full-body.png');
      const traits = (c.traits || [])
        .map((t) => `<div><dt>${esc(t.label)}</dt><dd>${esc(t.value)}</dd></div>`)
        .join('');
      const palette = (c.palette || []).map((p) => `<i style="background:${esc(p)}" title="${esc(p)}"></i>`).join('');

      return `<article class="profile reveal" id="character-${esc(c.id)}">
        <div class="profile-media">
          <div class="profile-pair">
            <figure class="media-frame" data-art="portrait:${esc(c.id)}" tabindex="0" role="button"
              aria-label="View ${esc(c.name)} portrait full size">
              ${fill('characters/portraits/' + (c.slug || c.id) + '-portrait.png', {
                alt: 'Character portrait of ' + c.name + ', ' + c.role,
                sizes: '(max-width: 900px) 45vw, 22vw',
              })}
              <span class="media-tag">Portrait</span>
            </figure>
            <figure class="media-frame" data-art="body:${esc(c.id)}" tabindex="0" role="button"
              aria-label="View ${esc(c.name)} full-body design full size">
              ${fill('characters/full-body/' + (c.slug || c.id) + '-full-body.png', {
                alt: 'Full-body character design of ' + c.name,
                sizes: '(max-width: 900px) 45vw, 22vw',
              })}
              <span class="media-tag">Full body</span>
            </figure>
          </div>
          ${
            c.turnaround
              ? `<div class="turnaround-block">
                   <p class="turnaround-label">Model sheet · four views</p>
                   <div class="turnaround-media" data-art="turnaround:${esc(c.id)}" tabindex="0" role="button"
                     aria-label="View the ${esc(c.name)} four-view model sheet full size">
                     ${fill(c.turnaround.file, {
                       alt: c.name + ' — front, three-quarter, profile and back views',
                       sizes: '(max-width: 900px) 92vw, 40vw',
                     })}
                   </div>
                 </div>`
              : ''
          }
          ${sheetBlock(c, 'poses', 'Pose study · five figures')}
          ${sheetBlock(c, 'expressions', 'Expression study · eight faces')}
        </div>
        <div class="profile-body">
          <p class="profile-index">${String(i + 1).padStart(2, '0')} — ${esc(c.district)}</p>
          <h3 class="profile-name">${esc(c.name)}</h3>
          <p class="profile-role">${esc(c.role)} · ${esc(c.age)} years old</p>
          <p class="profile-epithet">${esc(c.epithet)}</p>
          <p class="profile-bio">${esc(c.bio)}</p>
          ${
            c.expression
              ? `<div class="expression-block">
                   <div class="expression-media" data-art="expression:${esc(c.id)}" tabindex="0" role="button"
                     aria-label="View the ${esc(c.expression.title)} expression study full size">
                     ${fill(c.expression.file, {
                       alt: c.name + ' — ' + c.expression.title + ' expression study',
                       sizes: '(max-width: 900px) 92vw, 34vw',
                     })}
                   </div>
                   <div class="expression-copy">
                     <p class="expression-label">Expression · ${esc(c.expression.title)}</p>
                     <p class="expression-note">${esc(c.expression.note)}</p>
                   </div>
                 </div>`
              : ''
          }
          <dl class="trait-grid">${traits}</dl>
          <div class="profile-foot">
            <div class="palette" aria-label="Character colour palette">${palette}</div>
            <span class="profile-tier">${esc(c.voice)}</span>
          </div>
        </div>
      </article>`;
    })
    .join('');
}

/* ---------- render: locations ------------------------------------------- */

/** One wide sheet (poses / expression grid) as a clickable block. */
function sheetBlock(c, kind, label) {
  const sheet = c.sheets && c.sheets[kind];
  if (!sheet) return '';
  return `<div class="sheet-block">
      <p class="sheet-label">${esc(label)}</p>
      <div class="sheet-media" data-art="sheet:${esc(c.id)}:${kind}" tabindex="0" role="button"
        aria-label="View the ${esc(c.name)} ${esc(kind)} sheet full size">
        ${fill(sheet.file, {
          alt: c.name + ' — ' + label.toLowerCase(),
          sizes: '(max-width: 900px) 92vw, 40vw',
        })}
      </div>
      <p class="sheet-note">${esc(sheet.note)}</p>
    </div>`;
}

function renderSupport() {
  const grid = $('#supportGrid');
  if (!grid || !DATA.supporting) return;
  grid.innerHTML = DATA.supporting
    .map((c) => `<article class="support-card reveal">
        <div class="support-media" data-art="support:${esc(c.id)}" tabindex="0" role="button"
          aria-label="View ${esc(c.name)} portrait full size">
          ${fill(c.file, {
            alt: 'Portrait of ' + c.name,
            sizes: '(max-width: 720px) 92vw, (max-width: 1080px) 46vw, 31vw',
          })}
        </div>
        <div class="support-body">
          <p class="support-index">${esc(c.district)} · ${esc(c.age)}</p>
          <h3 class="support-name">${esc(c.name)}</h3>
          <p class="support-role">${esc(c.role)}</p>
          <p class="support-logline">${esc(c.logline)}</p>
          <p class="support-bio">${esc(c.bio)}</p>
        </div>
      </article>`)
    .join('');
}

function renderLocations() {
  const grid = $('#locationGrid');
  if (!grid) return;
  grid.innerHTML = DATA.locations
    .map((l) => {
      return `<article class="location-card reveal">
        <div class="location-media" data-art="location:${esc(l.id)}" tabindex="0" role="button"
          aria-label="View ${esc(l.name)} full size">
          ${fill(l.file, {
            alt: l.name + ', ' + l.district + ', Warsaw',
            sizes: '(max-width: 720px) 92vw, (max-width: 1080px) 46vw, 32vw',
          })}
        </div>
        <div class="location-body">
          <p class="location-district">${esc(l.district)}</p>
          <h3 class="location-name">${esc(l.name)}</h3>
          <p class="location-role">${esc(l.role)}</p>
          <p class="location-text">${esc(l.text)}</p>
        </div>
      </article>`;
    })
    .join('');
}

/* ---------- render: scenes ---------------------------------------------- */

function renderScenes() {
  const list = $('#sceneList');
  if (!list) return;
  list.innerHTML = DATA.scenes
    .map((s, i) => {
      return `<article class="scene reveal">
        ${
          s.pending
            ? `<div class="scene-media is-pending" aria-label="${esc(s.title)} — illustration in production">
                 <div class="pending-slot">
                   <span class="pending-tag">In production</span>
                   <p class="pending-text">${esc(s.title)}</p>
                   <p class="pending-note">This frame is still in the paint queue.</p>
                 </div>
               </div>`
            : `<div class="scene-media" data-art="scene:${esc(s.id)}" tabindex="0" role="button"
                 aria-label="View the illustration ${esc(s.title)} full size">
                 ${fill(s.file, {
                   alt: s.title + ' — ' + s.caption,
                   sizes: '(max-width: 900px) 92vw, 55vw',
                 })}
               </div>`
        }
        <div class="scene-body">
          <span class="scene-num" aria-hidden="true">${String(i + 1).padStart(2, '0')}</span>
          <p class="scene-act">${esc(s.act)} · Scene ${i + 1}</p>
          <h3 class="scene-title">${esc(s.title)}</h3>
          <p class="scene-caption">${esc(s.caption)}</p>
        </div>
      </article>`;
    })
    .join('');
}

/* ---------- render: illustrations & concept art ------------------------- */

function renderDuo(target, items, folder, category, tag) {
  const grid = $(target);
  if (!grid) return;
  grid.innerHTML = items
    .map((item) => {
      const media = item.pending
        ? `<div class="duo-media is-pending" aria-label="${esc(item.title)} — in production">
             <div class="pending-slot">
               <span class="pending-tag">In production</span>
               <p class="pending-text">${esc(item.title)}</p>
             </div>
           </div>`
        : `<div class="duo-media" data-art="${esc(category)}:${esc(item.id)}" tabindex="0" role="button"
             aria-label="View ${esc(item.title)} full size">
             ${fill(item.file || folder + item.id + '.png', {
               alt: item.title,
               sizes: '(max-width: 720px) 92vw, 46vw',
             })}
           </div>`;
      return `<article class="duo-card reveal">
        ${media}
        <div class="duo-body">
          <p class="eyebrow" style="margin-bottom:.35rem">${esc(tag)}</p>
          <h3 class="duo-title">${esc(item.title)}</h3>
          <p class="duo-note">${esc(item.note)}</p>
        </div>
      </article>`;
    })
    .join('');
}

function renderBackgrounds() {
  const grid = $('#backgroundGrid');
  if (!grid) return;
  grid.innerHTML = DATA.backgrounds
    .map((b) => {
      return `<article class="plate-card reveal">
        <div class="plate-media" data-art="background:${esc(b.id)}" tabindex="0" role="button"
          aria-label="View ${esc(b.title)} full size">
          ${fill(b.file, {
            alt: b.title,
            sizes: '(max-width: 900px) 92vw, 48vw',
          })}
        </div>
        <div class="plate-body">
          <div class="plate-head">
            <h3 class="plate-title">${esc(b.title)}</h3>
            <span class="plate-mode">Seamless reuse</span>
          </div>
          <p class="plate-note">${esc(b.note)}</p>
        </div>
      </article>`;
    })
    .join('');
}

function renderProps() {
  const grid = $('#propGrid');
  if (!grid || !DATA.props) return;
  grid.innerHTML = DATA.props
    .map((p) => {
      const owner = p.owner ? DATA.characters.find((c) => c.id === p.owner) : null;
      return `<article class="prop-card reveal">
        <div class="prop-media" data-art="prop:${esc(p.id)}" tabindex="0" role="button"
          aria-label="View ${esc(p.title)} full size">
          ${fill(p.file, {
            alt: p.title,
            sizes: '(max-width: 720px) 92vw, (max-width: 1080px) 46vw, 31vw',
          })}
        </div>
        <div class="prop-body">
          <div class="prop-head">
            <h3 class="prop-title">${esc(p.title)}</h3>
            ${owner ? `<span class="prop-owner">${esc(owner.shortName)}</span>` : '<span class="prop-owner">Story object</span>'}
          </div>
          <p class="prop-note">${esc(p.note)}</p>
        </div>
      </article>`;
    })
    .join('');
}

function renderVehicles() {
  const grid = $('#vehicleGrid');
  if (!grid || !DATA.vehicles) return;
  grid.innerHTML = DATA.vehicles
    .map((v) => `<article class="vehicle-card reveal">
        <div class="vehicle-media" data-art="vehicle:${esc(v.id)}" tabindex="0" role="button"
          aria-label="View ${esc(v.title)} full size">
          ${fill(v.file, {
            alt: v.title + ' — ' + v.role,
            sizes: '(max-width: 720px) 92vw, (max-width: 1080px) 46vw, 46vw',
          })}
        </div>
        <div class="vehicle-body">
          <p class="eyebrow" style="margin-bottom:.3rem">${esc(v.role)}</p>
          <h3 class="vehicle-title">${esc(v.title)}</h3>
          <p class="vehicle-note">${esc(v.note)}</p>
        </div>
      </article>`)
    .join('');
}

function renderStyles() {
  const grid = $('#styleGrid');
  if (!grid) return;
  grid.innerHTML = DATA.styles
    .map((s, i) => {
      return `<figure class="style-card reveal">
        <button class="style-media" type="button" data-art="style:${esc(s.id)}"
          aria-label="Open style study ${esc(s.title)} full size">
          ${fill(s.file || 'styles/' + s.id + '.png', {
            alt: s.title + ' rendering of Śródmieście, Warsaw',
            sizes: '(max-width: 720px) 92vw, (max-width: 1080px) 46vw, 31vw',
          })}
          <span class="style-badge">${String(i + 1).padStart(2, '0')}</span>
        </button>
        <figcaption class="style-body">
          <h3 class="style-title">${esc(s.title)}</h3>
          <p class="style-note">${esc(s.note)}</p>
        </figcaption>
      </figure>`;
    })
    .join('');
}

function renderReference() {
  const block = $('#referenceBlock');
  if (!block) return;
  block.innerHTML = DATA.reference
    .map((r) => {
      return `<div class="reference-card reveal">
        <div class="reference-media" data-art="reference:${esc(r.id)}" tabindex="0" role="button"
          aria-label="View ${esc(r.title)} full size">
          ${fill(r.file || 'reference/' + r.id + '.png', {
            alt: r.title,
            sizes: '(max-width: 900px) 92vw, 55vw',
          })}
        </div>
        <div class="reference-body">
          <p class="reference-tag">${esc(r.source || 'Reference plate')}</p>
          <h3 class="reference-title">${esc(r.title)}</h3>
          <p class="reference-note">${esc(r.note)}</p>
        </div>
      </div>`;
    })
    .join('');
}

function renderProcess() {
  const layout = $('#processLayout');
  if (!layout) return;
  const items = DATA.behindTheScenes || [];
  layout.innerHTML = items
    .map((item, i) => {
      const a = item.file || `behind-the-scenes/${item.id}.png`;
      return `<article class="process-layout reveal ${i > 0 ? 'process-layout--reverse' : ''}">
        <div class="process-media" data-art="bts:${esc(item.id)}" tabindex="0" role="button"
          aria-label="View ${esc(item.title)} full size">
          ${fill(item.file || a, {
            alt: item.title,
            sizes: '(max-width: 900px) 92vw, 58vw',
          })}
        </div>
        <div class="process-body">
          <p class="eyebrow" style="margin-bottom:.4rem">Behind the scenes · ${String(i + 1).padStart(2, '0')}</p>
          <h3 class="duo-title">${esc(item.title)}</h3>
          <p class="duo-note" style="margin-top:.6rem">${esc(item.note)}</p>
          <ol class="process-steps" style="margin-top:1.25rem">
            ${item.steps.map((st) => `<li><span>${esc(st)}</span></li>`).join('')}
          </ol>
        </div>
      </article>`;
    })
    .join('');
}

/* ---------- render: gallery --------------------------------------------- */

/** Every piece in the package, in one flat list for the gallery + lightbox. */
function buildIndex() {
  const out = [];
  const push = (key, title, caption, category) => out.push(entry(key, title, caption, category));

  DATA.characters.forEach((c) => {
    push('characters/portraits/' + (c.slug || c.id) + '-portrait.png', c.name + ' — Portrait', c.role + ' · ' + c.epithet, 'Characters');
    push('characters/full-body/' + (c.slug || c.id) + '-full-body.png', c.name + ' — Full Body', 'Character design, full figure', 'Characters');
    if (c.expression) push(c.expression.file, c.name + ' — ' + c.expression.title, 'Expression study · ' + c.expression.note, 'Characters');
    if (c.turnaround) push(c.turnaround.file, c.name + ' — Model Sheet', 'Four-view turnaround: front, three-quarter, profile, back', 'Characters');
    if (c.sheets && c.sheets.poses) push(c.sheets.poses.file, c.name + ' — Pose Sheet', 'Five full-body poses · ' + c.sheets.poses.note, 'Characters');
    if (c.sheets && c.sheets.expressions) push(c.sheets.expressions.file, c.name + ' — Expression Sheet', 'Eight head studies · ' + c.sheets.expressions.note, 'Characters');
  });
  DATA.locations.forEach((l) => push(l.file, l.name, l.district + ' · ' + l.role, 'Locations'));
  DATA.scenes.filter((s) => !s.pending).forEach((s) => push(s.file, s.title, s.act + ' · ' + s.caption, 'Scenes'));
  (DATA.backgrounds || []).forEach((i) => push(i.file, i.title, i.note, 'Backgrounds'));
  (DATA.styles || []).forEach((i) => push(i.file || 'styles/' + i.id + '.png', i.title, i.note, 'Styles'));
  DATA.conceptArt
    .filter((i) => !i.pending)
    .forEach((i) => push(i.file || 'concept-art/' + i.id + '.png', i.title, i.note, 'Concept art'));
  DATA.behindTheScenes.forEach((i) => push(i.file || 'behind-the-scenes/' + i.id + '.png', i.title, i.note, 'Process'));
  DATA.reference.forEach((i) => push(i.file || 'reference/' + i.id + '.png', i.title, i.source || i.note, 'Reference'));
  (DATA.props || []).forEach((i) => push(i.file, i.title, i.note, 'Props'));
  (DATA.vehicles || []).forEach((i) => push(i.file, i.title, i.role, 'Vehicles'));
  (DATA.supporting || []).forEach((i) => push(i.file, i.name, i.role + ' · ' + i.logline, 'Cast'));
  if (DATA.poster) push(DATA.poster.file, DATA.poster.title, DATA.poster.note, 'Cover');
  push('cover/key-art-warsaw-dusk.png', 'Key Art — Warsaw at Dusk', 'Main series key art', 'Cover');
  return out;
}

/** @type {ReturnType<typeof buildIndex>} */
let INDEX = [];

function renderGallery() {
  INDEX = buildIndex();
  const grid = $('#galleryGrid');
  const bar = $('#filterBar');
  if (!grid || !bar) return;

  const cats = ['All', ...Array.from(new Set(INDEX.map((i) => i.category)))];
  bar.innerHTML = cats
    .map(
      (c) =>
        `<button class="filter-btn" type="button" data-cat="${esc(c)}" aria-pressed="${c === 'All'}">${esc(c)}</button>`
    )
    .join('');

  grid.innerHTML = INDEX.map((item, i) => {
    const alt = item.title + (item.caption ? ' — ' + item.caption : '');
    return `<button class="tile" type="button" data-index="${i}" data-cat="${esc(item.category)}"
        aria-label="Open ${esc(item.title)} full size">
        ${picture(item.key, { alt, sizes: '(max-width: 720px) 92vw, 24vw' })}
        <span class="tile-cap">${esc(item.title)}</span>
      </button>`;
  }).join('');

  bar.addEventListener('click', (e) => {
    const btn = /** @type {HTMLElement} */ (e.target).closest('.filter-btn');
    if (!btn) return;
    const cat = btn.dataset.cat;
    $$('.filter-btn', bar).forEach((b) => b.setAttribute('aria-pressed', String(b === btn)));
    let shown = 0;
    $$('.tile', grid).forEach((tile) => {
      const match = cat === 'All' || tile.dataset.cat === cat;
      tile.hidden = !match;
      if (match) shown++;
    });
    const empty = $('#galleryEmpty');
    if (empty) empty.hidden = shown > 0;
  });
}

/* ---------- lightbox ---------------------------------------------------- */

const LB = {
  open: false,
  index: 0,
  items: /** @type {any[]} */ ([]),
  lastFocus: /** @type {HTMLElement|null} */ (null),
};

function lbEls() {
  return {
    box: $('#lightbox'),
    img: /** @type {HTMLImageElement|null} */ ($('#lbImage')),
    title: $('#lbTitle'),
    caption: $('#lbCaption'),
    foot: $('#lbFoot'),
    download: /** @type {HTMLAnchorElement|null} */ ($('#lbDownload')),
  };
}

function lbShow(i) {
  const { img, title, caption, foot, download } = lbEls();
  if (!img || !LB.items.length) return;
  LB.index = (i + LB.items.length) % LB.items.length;
  const item = LB.items[LB.index];

  // A collection of one cannot be stepped: hide the arrows instead of leaving
  // two buttons that appear to do nothing.
  const many = LB.items.length > 1;
  ['#lbPrev', '#lbNext'].forEach((sel) => {
    const b = $(sel);
    if (b) b.hidden = !many;
  });

  // Preload the neighbours so the next tap switches instantly instead of
  // looking like it was ignored while the file is still arriving.
  if (many && typeof window !== 'undefined' && typeof window.Image === 'function') {
    [LB.index + 1, LB.index - 1].forEach((n) => {
      const sib = LB.items[(n + LB.items.length) % LB.items.length];
      if (sib && sib !== item) {
        const pre = new window.Image();
        pre.src = sib.src || sib.webp;
      }
    });
  }

  // Always load the full-resolution file in the viewer. The thumbs are cropped
  // derivatives (4:5 for character art), so using them here would silently cut
  // the image inside the lightbox — the one place it must never be cropped.
  img.src = item.src;
  img.removeAttribute('srcset');
  img.sizes = '100vw';
  img.width = item.width;
  img.height = item.height;
  img.alt = item.title + (item.caption ? ' — ' + item.caption : '');
  if (title) title.textContent = item.title;
  if (caption) caption.textContent = item.caption || '';
  if (foot) foot.textContent = many
    ? `${LB.index + 1} / ${LB.items.length} · ${item.category}`
    : item.category;
  const stage = img.closest('.lightbox-stage');
  if (stage) {
    stage.classList.add('is-loading');
    const clear = () => stage.classList.remove('is-loading');
    if (typeof img.decode === 'function') {
      img.decode().then(clear).catch(clear);
    } else if (img.complete) {
      clear();
    } else {
      img.addEventListener('load', clear, { once: true });
      img.addEventListener('error', clear, { once: true });
    }
  }
  if (download) {
    download.href = item.webp;
    download.download = item.webp.split('/').pop() || 'image.webp';
  }
}

function lbOpen(items, index) {
  const { box } = lbEls();
  if (!box) return;
  LB.items = items;
  LB.lastFocus = document.activeElement instanceof HTMLElement ? document.activeElement : null;
  box.hidden = false;
  document.body.classList.add('is-locked');
  lbShow(index);
  requestAnimationFrame(() => box.classList.add('is-open'));
  LB.open = true;
  $('#lbClose')?.focus();
}

function lbClose() {
  const { box } = lbEls();
  if (!box || !LB.open) return;
  LB.open = false;
  box.classList.remove('is-open');
  document.body.classList.remove('is-locked');
  const done = () => {
    box.hidden = true;
    LB.lastFocus?.focus();
  };
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduced) done();
  else setTimeout(done, 220);
}

function lbStep(dir) {
  if (LB.items.length < 2) return;
  lbShow(LB.index + dir);
}

/** Resolve a data-art token ("portrait:zosia") to { items, index, title }. */
function collectionFor(token) {
  const [kind, id] = token.split(':');
  const c = DATA.characters.find((x) => x.id === id);
  const loc = DATA.locations.find((x) => x.id === id);
  const sc = DATA.scenes.find((x) => x.id === id);
  const ca = DATA.conceptArt.find((x) => x.id === id);
  const bt = DATA.behindTheScenes.find((x) => x.id === id);
  const rf = DATA.reference.find((x) => x.id === id);

  if (kind === 'portrait' && c) {
    return {
      items: [
        entry('characters/portraits/' + (c.slug || c.id) + '-portrait.png', c.name + ' — Portrait', c.role, 'Characters'),
        entry('characters/full-body/' + (c.slug || c.id) + '-full-body.png', c.name + ' — Full Body', 'Character design, full figure', 'Characters'),
      ],
      index: 0,
    };
  }
  if (kind === 'body' && c) {
    return {
      items: [
        entry('characters/portraits/' + (c.slug || c.id) + '-portrait.png', c.name + ' — Portrait', c.role, 'Characters'),
        entry('characters/full-body/' + (c.slug || c.id) + '-full-body.png', c.name + ' — Full Body', 'Character design, full figure', 'Characters'),
      ],
      index: 1,
    };
  }
  if (kind === 'expression' && c && c.expression) {
    const items = [
      entry('characters/portraits/' + (c.slug || c.id) + '-portrait.png', c.name + ' — Portrait', c.role, 'Characters'),
      entry(c.expression.file, c.name + ' — ' + c.expression.title, 'Expression study · ' + c.expression.note, 'Characters'),
      entry('characters/full-body/' + (c.slug || c.id) + '-full-body.png', c.name + ' — Full Body', 'Character design, full figure', 'Characters'),
    ];
    return { items, index: 1 };
  }
  const pr = (DATA.props || []).find((x) => x.id === id);
  const vh = (DATA.vehicles || []).find((x) => x.id === id);
  if (kind === 'vehicle' && vh) {
    const items = DATA.vehicles.map((x) => entry(x.file, x.title, x.role + ' · ' + x.note, 'Vehicles'));
    return { items, index: DATA.vehicles.indexOf(vh) };
  }
  if (kind === 'prop' && pr) {
    const items = DATA.props.map((x) => entry(x.file, x.title, x.note, 'Props'));
    return { items, index: DATA.props.indexOf(pr) };
  }
  if (kind === 'turnaround' && c && c.turnaround) {
    const items = [
      entry('characters/portraits/' + (c.slug || c.id) + '-portrait.png', c.name + ' — Portrait', c.role, 'Characters'),
      entry('characters/full-body/' + (c.slug || c.id) + '-full-body.png', c.name + ' — Full Body', 'Character design, full figure', 'Characters'),
    ];
    if (c.expression) items.push(entry(c.expression.file, c.name + ' — ' + c.expression.title, 'Expression study', 'Characters'));
    items.push(entry(c.turnaround.file, c.name + ' — Model Sheet', 'Front, three-quarter, profile and back', 'Characters'));
    return { items, index: items.length - 1 };
  }
  const sheetMatch = token.match(/^sheet:([^:]+):(poses|expressions)$/);
  if (sheetMatch) {
    const sc2 = DATA.characters.find((x) => x.id === sheetMatch[1]);
    if (sc2 && sc2.sheets) {
      const slug = sc2.slug || sc2.id;
      const items = [
        entry('characters/portraits/' + slug + '-portrait.png', sc2.name + ' — Portrait', sc2.role, 'Characters'),
        entry('characters/full-body/' + slug + '-full-body.png', sc2.name + ' — Full Body', 'Character design, full figure', 'Characters'),
      ];
      if (sc2.expression) items.push(entry(sc2.expression.file, sc2.name + ' — ' + sc2.expression.title, 'Expression study', 'Characters'));
      if (sc2.turnaround) items.push(entry(sc2.turnaround.file, sc2.name + ' — Model Sheet', 'Front, three-quarter, profile and back', 'Characters'));
      const wanted = sc2.sheets[sheetMatch[2]];
      items.push(entry(wanted.file, sc2.name + ' — ' + wanted.title, wanted.note, 'Characters'));
      return { items, index: items.length - 1 };
    }
  }
  const sp = (DATA.supporting || []).find((x) => x.id === id);
  const bg = (DATA.backgrounds || []).find((x) => x.id === id);
  const st = (DATA.styles || []).find((x) => x.id === id);
  if (kind === 'support' && sp) {
    const items = DATA.supporting.map((x) => entry(x.file, x.name, x.role + ' · ' + x.logline, 'Cast'));
    return { items, index: DATA.supporting.indexOf(sp) };
  }
  if (kind === 'location' && loc) {
    const items = DATA.locations.map((x) => entry(x.file, x.name, x.district + ' · ' + x.role, 'Locations'));
    return { items, index: DATA.locations.indexOf(loc) };
  }
  if (kind === 'scene' && sc) {
    const items = DATA.scenes.filter((x) => !x.pending).map((x) => entry(x.file, x.title, x.act + ' · ' + x.caption, 'Scenes'));
    return { items, index: items.findIndex((_, i) => DATA.scenes.filter((x) => !x.pending)[i] === sc) };
  }
  if (kind === 'concept' && ca) {
    const items = DATA.conceptArt.filter((x) => !x.pending).map((x) => entry(x.file || 'concept-art/' + x.id + '.png', x.title, x.note, 'Concept art'));
    return { items, index: items.findIndex((_, i) => DATA.conceptArt.filter((x) => !x.pending)[i] === ca) };
  }
  if (kind === 'bts' && bt) {
    const items = DATA.behindTheScenes.map((x) => entry(x.file || 'behind-the-scenes/' + x.id + '.png', x.title, x.note, 'Process'));
    return { items, index: DATA.behindTheScenes.indexOf(bt) };
  }
  if (kind === 'background' && bg) {
    const items = DATA.backgrounds.map((x) => entry(x.file, x.title, x.note, 'Backgrounds'));
    return { items, index: DATA.backgrounds.indexOf(bg) };
  }
  if (kind === 'style' && st) {
    const items = DATA.styles.map((x) =>
      entry(x.file || 'styles/' + x.id + '.png', x.title, 'Style study · Śródmieście', 'Styles')
    );
    return { items, index: DATA.styles.findIndex((x) => x.id === id) };
  }
  if (kind === 'reference' && rf) {
    const items = DATA.reference.map((x) => entry(x.file || 'reference/' + x.id + '.png', x.title, x.source || x.note, 'Reference'));
    return { items, index: DATA.reference.indexOf(rf) };
  }
  return { items: [], index: 0 };
}

function wireLightbox() {
  document.addEventListener('click', (e) => {
    const target = /** @type {HTMLElement} */ (e.target);

    const tile = target.closest('.tile');
    if (tile) {
      e.preventDefault();
      const i = Number(tile.dataset.index);
      const visible = INDEX.filter((item) => {
        const cat = tile.getAttribute('data-cat');
        const pressed = $('.filter-btn[aria-pressed="true"]');
        const active = pressed?.dataset.cat || 'All';
        return active === 'All' || item.category === active || cat === active;
      });
      const idx = visible.findIndex((item) => item === INDEX[i]);
      lbOpen(visible.length ? visible : INDEX, idx >= 0 ? idx : 0);
      return;
    }

    const artEl = target.closest('[data-art]');
    if (artEl) {
      e.preventDefault();
      const { items, index } = collectionFor(artEl.dataset.art || '');
      if (items.length) lbOpen(items, index);
      return;
    }

    if (target.closest('#lbClose') || target.id === 'lightbox') {
      lbClose();
      return;
    }
    if (target.closest('#lbPrev')) {
      lbStep(-1);
      return;
    }
    if (target.closest('#lbNext')) {
      lbStep(1);
    }
  });

  document.addEventListener('keydown', (e) => {
    if (!LB.open) return;
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    if (e.key === 'Escape') {
      e.preventDefault();
      lbClose();
    } else if (e.key === 'ArrowLeft') {
      e.preventDefault();
      e.stopPropagation();
      lbStep(-1);
    } else if (e.key === 'ArrowRight') {
      e.preventDefault();
      e.stopPropagation();
      lbStep(1);
    } else if (e.key === 'Tab') {
      // keep the dialog's focus order inside the viewer
      const focusable = $$('#lightbox button:not([hidden]), #lightbox a[href]').filter((el) => !el.hidden);
      if (!focusable.length) return;
      const first = focusable[0];
      const last = focusable[focusable.length - 1];
      if (e.shiftKey && document.activeElement === first) {
        e.preventDefault();
        last.focus();
      } else if (!e.shiftKey && document.activeElement === last) {
        e.preventDefault();
        first.focus();
      }
    }
  });

  // Swipe on touch, so the viewer is usable where the buttons are thumb-sized
  let touchX = 0;
  let touchY = 0;
  document.addEventListener(
    'touchstart',
    (e) => {
      if (!LB.open || e.touches.length !== 1) return;
      touchX = e.touches[0].clientX;
      touchY = e.touches[0].clientY;
    },
    { passive: true }
  );
  document.addEventListener(
    'touchend',
    (e) => {
      if (!LB.open || !e.changedTouches.length) return;
      const dx = e.changedTouches[0].clientX - touchX;
      const dy = e.changedTouches[0].clientY - touchY;
      if (Math.abs(dx) > 55 && Math.abs(dx) > Math.abs(dy) * 1.6) lbStep(dx < 0 ? 1 : -1);
    },
    { passive: true }
  );

  // Keyboard activation for the figure-style triggers
  document.addEventListener('keydown', (e) => {
    if (e.key !== 'Enter' && e.key !== ' ') return;
    const el = document.activeElement;
    if (el && el.matches('[data-art]')) {
      e.preventDefault();
      const { items, index } = collectionFor(/** @type {HTMLElement} */ (el).dataset.art || '');
      if (items.length) lbOpen(items, index);
    }
  });
}

/* ---------- nav, sticky header, reveals --------------------------------- */

function wireNav() {
  const header = $('#siteHeader');
  const nav = $('#siteNav');
  const toggle = $('#navToggle');

  const onScroll = () => {
    if (header) header.classList.toggle('is-stuck', window.scrollY > 24);
  };
  onScroll();
  window.addEventListener('scroll', onScroll, { passive: true });

  toggle?.addEventListener('click', () => {
    const open = toggle.getAttribute('aria-expanded') === 'true';
    toggle.setAttribute('aria-expanded', String(!open));
    nav?.classList.toggle('is-open', !open);
  });

  nav?.addEventListener('click', (e) => {
    if (!(e.target instanceof HTMLElement) || !e.target.closest('a')) return;
    nav.classList.remove('is-open');
    toggle?.setAttribute('aria-expanded', 'false');
  });

  const posterFrame = $('#posterFrame');
  posterFrame?.addEventListener('click', (e) => {
    e.preventDefault();
    if (DATA?.poster) lbOpen([entry(DATA.poster.file, DATA.poster.title, DATA.poster.note, 'Cover')], 0);
  });

  // Character strip → profile anchors (with offset handled by CSS scroll-margin)
  $$('[data-character]').forEach((link) => {
    link.addEventListener('click', () => {
      nav?.classList.remove('is-open');
      toggle?.setAttribute('aria-expanded', 'false');
    });
  });

  // Active section in the nav
  const links = $$('#siteNav a');
  const sections = links
    .map((a) => document.querySelector(a.getAttribute('href') || ''))
    .filter(Boolean);
  if ('IntersectionObserver' in window && sections.length) {
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((en) => {
          if (!en.isIntersecting) return;
          links.forEach((a) => a.classList.toggle('is-active', a.getAttribute('href') === '#' + en.target.id));
        });
      },
      { rootMargin: '-45% 0px -50% 0px', threshold: 0 }
    );
    sections.forEach((s) => io.observe(s));
  }
}

function wireReveals() {
  const els = $$('.reveal');
  if (!('IntersectionObserver' in window)) {
    els.forEach((el) => el.classList.add('is-visible'));
    return;
  }
  const io = new IntersectionObserver(
    (entries) => {
      entries.forEach((en) => {
        if (en.isIntersecting) {
          en.target.classList.add('is-visible');
          io.unobserve(en.target);
        }
      });
    },
    { rootMargin: '0px 0px -8% 0px', threshold: 0.05 }
  );
  els.forEach((el) => io.observe(el));
}

/* ---------- boot -------------------------------------------------------- */

async function boot() {
  const year = new Date().getFullYear();
  const y1 = $('#year');
  const y2 = $('#year2');
  if (y1) y1.textContent = String(year);
  if (y2) y2.textContent = String(year);

  try {
    const [dataRes, manifestRes] = await Promise.all([
      fetch('assets/data/project.json', { cache: 'no-cache' }),
      fetch('assets/js/image-manifest.json', { cache: 'no-cache' }),
    ]);
    if (!dataRes.ok) throw new Error('project.json ' + dataRes.status);
    DATA = await dataRes.json();
    MANIFEST = manifestRes.ok ? await manifestRes.json() : {};
  } catch (err) {
    console.error('[warsaw-five] failed to load data', err);
    const main = $('#main');
    if (main) {
      const note = document.createElement('p');
      note.className = 'wrap';
      note.style.color = 'var(--ink-mute)';
      note.textContent = 'Project data could not be loaded. If you opened this file directly, serve it over HTTP instead.';
      main.prepend(note);
    }
    return;
  }

  renderOverview();
  renderCharacters();
  renderSupport();
  renderLocations();
  renderScenes();
  renderBackgrounds();
  renderProps();
  renderVehicles();
  renderStyles();
  renderDuo('#conceptGrid', DATA.conceptArt, '', 'concept', 'Concept');
  renderReference();
  renderProcess();
  renderGallery();

  wireNav();
  wireLightbox();
  wireReveals();
  document.body.dataset.ready = 'true';
}

boot();
