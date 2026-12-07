// One list of Newmarket neighbourhoods, used by every form and filter.
// Keep in sync with WG_COMMUNITIES / wgCommunityFromAddress in
// website/staff/admin-approvals.html and the list in website/hamper/index.html
// (static pages cannot import this file).
export const NEWMARKET_COMMUNITIES = [
  'Armitage',
  'Bristol-London',
  'Copper Hills',
  'Downtown Newmarket',
  'Glenway',
  'Gorham-College Manor',
  'Huron Heights',
  'Stonehaven-Wyndham',
  'Summerhill Estates',
  'Woodland Hill'
];
export const GEORGINA_COMMUNITIES = NEWMARKET_COMMUNITIES;

// For neighbouring businesses outside Newmarket.
export const OUT_OF_AREA = 'Out of Area';

// Address words that identify a neighbourhood.
const ADDRESS_HINTS = [
  ['downtown newmarket', 'Downtown Newmarket'],
  ['main street', 'Downtown Newmarket'],
  ['main st', 'Downtown Newmarket'],
  ['fairy lake', 'Downtown Newmarket'],
  ['riverwalk', 'Downtown Newmarket'],
  ['armitage', 'Armitage'],
  ['bristol-london', 'Bristol-London'],
  ['bristol', 'Bristol-London'],
  ['copper hills', 'Copper Hills'],
  ['glenway', 'Glenway'],
  ['gorham-college manor', 'Gorham-College Manor'],
  ['college manor', 'Gorham-College Manor'],
  ['gorham', 'Gorham-College Manor'],
  ['huron heights', 'Huron Heights'],
  ['stonehaven-wyndham', 'Stonehaven-Wyndham'],
  ['stonehaven', 'Stonehaven-Wyndham'],
  ['wyndham', 'Stonehaven-Wyndham'],
  ['summerhill estates', 'Summerhill Estates'],
  ['summerhill', 'Summerhill Estates'],
  ['woodland hill', 'Woodland Hill']
];

// Neighbouring municipalities / towns outside Newmarket -> automatically Out of Area.
const NEIGHBOUR_HINTS = [
  'bradford west gwillimbury',
  'whitchurch-stouffville',
  'whitchurch stouffville',
  'east gwillimbury',
  'holland landing',
  'richmond hill',
  'mount albert',
  'queensville',
  'stouffville',
  'port perry',
  'keswick',
  'sutton',
  "jackson's point",
  'jacksons point',
  'pefferlaw',
  'georgina',
  'king city',
  'schomberg',
  'beaverton',
  'innisfil',
  'bradford',
  'uxbridge',
  'markham',
  'vaughan',
  'orillia',
  'sharon',
  'aurora',
  'barrie',
  'toronto'
];

const escapeRe = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

// The town named in an address, or null. "(Out of Area)" always wins. Otherwise
// the town mentioned LAST is used, because the town follows the street:
// "20 Baldwin St, Sutton" is in Sutton, "Pefferlaw Rd, Udora" is in Udora,
// "47 Harry Walker Pkwy, Newmarket" is Out of Area, "Newmarket Rd, Georgina" is Georgina.
export function communityFromAddress(location) {
  const loc = (location || '').toLowerCase().replace(/[‘’]/g, "'");
  if (loc.includes('out of area')) return OUT_OF_AREA;
  let best = null;
  let bestAt = -1;
  for (const [hint, name] of ADDRESS_HINTS) {
    const re = new RegExp(`\\b${escapeRe(hint)}\\b`, 'g');
    let m;
    while ((m = re.exec(loc)) !== null) {
      if (m.index > bestAt) { bestAt = m.index; best = name; }
    }
  }
  const gRe = /\bnewmarket\b/g;
  let gm;
  while ((gm = gRe.exec(loc)) !== null) {
    if (gm.index > bestAt) { bestAt = gm.index; best = null; }
  }
  for (const hint of NEIGHBOUR_HINTS) {
    const re = new RegExp(`\\b${escapeRe(hint)}\\b`, 'g');
    let m;
    while ((m = re.exec(loc)) !== null) {
      if (m.index > bestAt) { bestAt = m.index; best = OUT_OF_AREA; }
    }
  }
  return best;
}

// The community picked on the form wins; otherwise read it from the address.
// "All Newmarket" / "Newmarket" are not a neighbourhood, so the address decides.
export function resolveCommunity(stored, location) {
  const s = (stored || '').trim();
  if (s.toLowerCase() === OUT_OF_AREA.toLowerCase()) return OUT_OF_AREA;
  const match = NEWMARKET_COMMUNITIES.find(c => c.toLowerCase() === s.toLowerCase());
  if (match) return match;
  const isGeneral = !s || /^(all\s+)?newmarket$/i.test(s);
  return (!isGeneral && communityFromAddress(s)) || communityFromAddress(location) || 'Newmarket';
}

// Store addresses one way everywhere: add ", Newmarket, ON" only when the
// address names no province, postal code or Newmarket, and never for Out of Area.
export function normalizeAddress(address, community) {
  const a = (address || '').trim();
  if (!a) return a;
  if (community === OUT_OF_AREA) return a;
  const hasProvince = /[,\s]ON\b/.test(a) || /\bontario\b/i.test(a);
  const hasPostal = /\b[A-Z]\d[A-Z]\s?\d[A-Z]\d\b/i.test(a);
  if (/newmarket/i.test(a) || hasProvince || hasPostal) return a;
  return `${a}, Newmarket, ON`;
}

// Dining titles carry the service options as a tag: "[Eat-In, Take-Out] Pasta Night".
// Any bracket mentioning a service ("[Dine-In Only]", "[Pick-Up]") counts as a tag.
const SERVICE_TAG = /\[[^\]]*\b(?:eat|dine|take|pick|deliver)[^\]]*\]\s*/gi;

export function stripServiceTags(title) {
  return (title || '').replace(SERVICE_TAG, '').replace(/\s{2,}/g, ' ').trim();
}

// Words in free text (title/description) that mean a service, as whole phrases,
// so "seating" or "reheating" do not count as Eat In.
const EAT_IN = /\beat[\s-]in\b|\bdine[\s-]?in\b/;
const TAKE_OUT = /\btake[\s-]?out\b|\bpick[\s-]?up\b/;
const DELIVERY = /\bdeliver(?:y|s|ies|ing)?\b/;

// Returns ['Eat In', 'Take Out', 'Delivery'] (subset). The tag in the title is
// authoritative; without one, fall back to reading the title and description.
export function parseServiceTypes(title, summary) {
  const tags = (title || '').match(SERVICE_TAG);
  const out = [];
  const text = (tags ? tags.join(' ') : `${title || ''} ${summary || ''}`).toLowerCase();
  if (EAT_IN.test(text)) out.push('Eat In');
  if (TAKE_OUT.test(text)) out.push('Take Out');
  if (DELIVERY.test(text)) out.push('Delivery');
  return out;
}

// Text for a Google Maps search: keep addresses that already name a province,
// postal code, Georgina or an Out of Area town; otherwise add ", Georgina, ON".
export function mapsQuery(location) {
  const raw = (location || '').trim();
  const a = raw.replace(/\s*\(out of area\)\s*/i, ' ').trim();
  if (!a) return 'Newmarket, ON';
  if (/out of area/i.test(raw)) return a;
  return normalizeAddress(a, '');
}

// Dining service options a submitter can pick. None picked = none shown.
export const SERVICE_OPTIONS = ['Eat In', 'Take Out', 'Delivery'];

// Services for a listing: the stored service_options (even an empty list) win;
// older listings without that field fall back to reading their title/description.
export function serviceTypesFor(row) {
  if (row && Array.isArray(row.service_options)) {
    return SERVICE_OPTIONS.filter(s => row.service_options.includes(s));
  }
  return parseServiceTypes(row?.title, row?.summary);
}
