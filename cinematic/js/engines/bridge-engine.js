// CITY REBORN bridge — the atlas can show an archival plate and its AI
// reconstruction next to the story places.
//
// The catalog is the published one (`city-reborn/data/catalog.json`), so the
// game never invents a restoration: if nothing is published, the panel stays
// hidden. Paths inside the catalog are repo-relative ("city-reborn/...").

export const BRIDGE_SOURCE = '../../city-reborn/data/catalog.json';
export const BRIDGE_HREF = '../city-reborn/';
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
    variants: (plate.variants || [])
      .filter(variant => variant.status === 'ready' && variant.file)
      .map(variant => ({ key: variant.key, label: variant.label, file: variant.file })),
  })).filter(plate => plate.source && plate.variants.length);
  return { plates, note: payload?.note || '', generated: payload?.generated || '' };
}

// The story is set in Warsaw, so the first Warsaw plate is the one to show;
// any other published city is still a valid fallback for the archive panel.
export function pickPlate(plates, city = 'warsaw') {
  return plates.find(plate => plate.city === city) || plates[0] || null;
}

export function variantOf(plate, key) {
  if (!plate) return null;
  return plate.variants.find(variant => variant.key === key) || plate.variants[0] || null;
}

export function plateCaption(plate) {
  if (!plate) return '';
  return [plate.cityLabel, plate.date].filter(Boolean).join(' · ');
}
