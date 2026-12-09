// CITY REBORN bridge — the atlas can show an archival plate and its AI
// reconstruction next to the story places.
//
// The catalog is the published one (`city-reborn/data/catalog.json`), so the
// game never invents a restoration: if nothing is published, the panel stays
// hidden. Paths inside the catalog are repo-relative ("city-reborn/...").

export const BRIDGE_SOURCE = '../../city-reborn/data/catalog.json';
export const BRIDGE_HREF = '../city-reborn/';

// The bridge panel links straight into a plate's dossier in CITY REBORN, not
// just at the archive door. The archive understands `#/plate/<id>`.
export function archiveDeepLink(plate, archiveHref = BRIDGE_HREF) {
  if (!plate?.id) return archiveHref;
  const base = archiveHref.replace(/\/?$/, '/');
  return `${base}#/plate/${encodeURIComponent(plate.id)}`;
}
export const BRIDGE_NOTE = 'Rekonstrukcje to hipotezy odbudowy, nie dokumentacja. Lokalizacja archiwum pozostaje do potwierdzenia.';

export function normalizeCatalog(payload) {
  const plates = (payload?.plates || []).map(plate => ({
    id: plate.id,
    city: plate.city,
    cityLabel: payload?.cities?.[plate.city]?.pl || plate.city,
    district: plate.district,
    districtLabel: payload?.districts?.[plate.district]?.pl || plate.district,
    districtNote: plate.districtNote || '',
    date: plate.date || '',
    title: plate.title?.pl || plate.id,
    note: plate.note?.pl || '',
    place: plate.place || '',
    source: plate.source || '',
    storyPlace: plate.storyPlace || '',      // explicit link to an atlas place, when recorded
    dossier: plate.dossier || '',
    variants: (plate.variants || [])
      .filter(variant => variant.status === 'ready' && variant.file)
      .map(variant => ({ key: variant.key, label: variant.label, file: variant.file })),
  })).filter(plate => plate.source && plate.variants.length);
  return { plates, note: payload?.note || '', generated: payload?.generated || '' };
}

// Pick the most specific plate the catalog actually has, and say why:
//   district — a plate for this exact district of the story city,
//   city     — the city archive (location still unconfirmed),
//   archive  — another published plate, shown as the general archive.
export function pickPlate(plates, { city = 'warsaw', district = '' } = {}) {
  if (!plates || !plates.length) return { plate: null, matched: 'none' };
  const districtPlate = district ? plates.find(plate => plate.city === city && plate.district === district) : null;
  if (districtPlate) return { plate: districtPlate, matched: 'district' };
  const cityPlate = plates.find(plate => plate.city === city);
  if (cityPlate) return { plate: cityPlate, matched: 'city' };
  return { plate: plates[0], matched: 'archive' };
}

export const MATCH_LABEL = {
  district: 'płyta dzielnicy',
  city: 'archiwum miasta',
  archive: 'archiwum ogólne',
  none: '',
};

export function variantOf(plate, key) {
  if (!plate) return null;
  return plate.variants.find(variant => variant.key === key) || plate.variants[0] || null;
}

export function plateCaption(plate) {
  if (!plate) return '';
  return [plate.cityLabel, plate.date].filter(Boolean).join(' · ');
}
