/**
 * Central Module Registry & Starter Presets (Outline B).
 * Core Foundation (Home, Directory, Contact, Privacy, Terms, Maintenance Gate, Staff Auth)
 * is always ON. All other modules can be toggled by Admin in /staff/modules.html.
 */

export const MODULE_DEFINITIONS = [
  {
    key: 'events',
    label: 'Events & Weekend Planner',
    description: 'Community events calendar, featured events, weekend planner, and public event submissions.',
    routes: ['/events', '/calendar', '/this-weekend', '/weekend', '/featured-events', '/submit-event'],
    staffPaths: ['/staff/admin-events.html'],
    requiredKeys: [],
  },
  {
    key: 'dining',
    label: 'Dining & Menus',
    description: 'Local restaurant directory, menus, dining details, and dining special submissions.',
    routes: ['/dining', '/restaurant', '/restaurants', '/submit-dining'],
    staffPaths: ['/staff/admin-dining.html'],
    requiredKeys: [],
  },
  {
    key: 'sales',
    label: 'Local Sales & Offers',
    description: 'Local retail deals, all offers feed, and sale submissions.',
    routes: ['/sales', '/offers', '/submit-sale'],
    staffPaths: ['/staff/admin-sales.html'],
    requiredKeys: [],
  },
  {
    key: 'perks',
    label: 'Welcome Perks & Merchant Wallet',
    description: 'Newcomer Welcome Hamper, claim benefits, digital wallet, and merchant redemption.',
    routes: ['/claim-benefits', '/claim', '/hamper', '/hamper-perks', '/wallet', '/verify', '/redeem', '/redemption'],
    staffPaths: ['/hamper/admin.html'],
    requiredKeys: ['Brevo API Key (transactional emails)'],
  },
  {
    key: 'newsletter',
    label: 'Newsletter & Pressroom',
    description: 'Email newsletter signup, archive, 90-day newsroom, press releases, and corrections.',
    routes: ['/subscribe', '/newsletter', '/editions', '/news', '/newsroom', '/press', '/pressroom', '/corrections'],
    staffPaths: [
      '/staff/subscribers.html',
      '/staff/special-edition.html',
      '/staff/test.html',
      '/staff/sources.html',
      '/news/newsroom.html',
      '/staff/pressroom.html',
      '/press',
      '/staff/corrections.html',
    ],
    requiredKeys: ['Brevo API Key', 'Anthropic API Key (optional AI writer)'],
  },
  {
    key: 'ai_assistant',
    label: 'AI Assistant & Resident Discovery',
    description: 'Floating community chat assistant, resident discovery, and knowledge base.',
    routes: ['/discovery', '/explore', '/discover', '/knowledge-base'],
    staffPaths: ['/staff/ask-wg.html'],
    requiredKeys: ['Anthropic API Key'],
  },
  {
    key: 'community_maps',
    label: 'Community Maps',
    description: 'Interactive community maps (e.g., Holiday Lights, Yard Sales, Trails) with admin moderation.',
    routes: ['/christmas-lights', '/lights', '/maps'],
    staffPaths: ['/staff/maps.html'],
    requiredKeys: ['CM_HASH_SALT (Supabase Edge Secret)'],
  },
  {
    key: 'advertising',
    label: 'Self-Serve Advertising',
    description: 'Stripe ad checkout, search sponsors, gallery ads, newsletter ad inserts, and click reports.',
    routes: ['/advertise', '/sponsor-search'],
    staffPaths: [
      '/staff/search-sponsors.html',
      '/staff/spotlight.html',
      '/staff/gallery.html',
      '/staff/newsletter-ads.html',
      '/staff/clicks.html',
    ],
    requiredKeys: ['Stripe Account, Secret Key & Webhook Secret'],
  },
  {
    key: 'content_acquisition',
    label: 'Content Acquisition & Social',
    description: 'Admin Lead Hunter (Google Places), Snap & Read OCR, URL import, and Facebook auto-posting.',
    routes: [],
    staffPaths: [
      '/staff/lead-hunter.html',
      '/staff/snap-read.html',
      '/staff/facebook-blast.html',
      '/staff/audit.html',
      '/staff/blacklist.html',
      '/staff/unverified.html',
      '/staff/admin-approvals.html?view=import',
      '/staff/admin-approvals.html?view=facebook',
    ],
    requiredKeys: ['Google Places API Key', 'Gemini API Key', 'Facebook Page Token (optional)'],
  },
  {
    key: 'weather',
    label: 'Community Weather',
    description: 'Local multi-spot weather page and forecast integration.',
    routes: ['/weather'],
    staffPaths: [],
    requiredKeys: ['OpenWeatherMap API Key'],
  },
];

export const PRESETS = {
  starter: {
    label: 'Starter (Core + Directory)',
    description: 'Clean launch with Business Directory, Contact, and Maintenance Gate only.',
    enabled: [],
  },
  growth: {
    label: 'Community Growth (+ Events, Dining, Sales, Weather)',
    description: 'Adds local Events, Dining, Sales, and Weather on top of Core.',
    enabled: ['events', 'dining', 'sales', 'weather'],
  },
  full: {
    label: 'Full Platform (All 10 Modules)',
    description: 'Enables every feature including Perks, Newsletter, AI Assistant, Maps, Ads, and Lead Hunter.',
    enabled: MODULE_DEFINITIONS.map((m) => m.key),
  },
};

export const DEFAULT_MODULE_STATE = {
  maintenance_mode: true,
  events: false,
  dining: false,
  sales: false,
  perks: false,
  newsletter: false,
  ai_assistant: false,
  community_maps: false,
  advertising: false,
  content_acquisition: false,
  weather: false,
};

export function isModuleEnabled(moduleState, key) {
  if (!key) return true;
  if (!moduleState) return Boolean(DEFAULT_MODULE_STATE[key]);
  return Boolean(moduleState[key]);
}

export function getModuleForPath(pathname = '') {
  const clean = String(pathname || '').toLowerCase();
  for (const mod of MODULE_DEFINITIONS) {
    if (mod.routes.some((prefix) => clean === prefix || clean.startsWith(prefix + '/') || (prefix.endsWith('/') && clean.startsWith(prefix)))) {
      return mod.key;
    }
  }
  return null;
}

export function isPathEnabled(moduleState, pathname = '') {
  const modKey = getModuleForPath(pathname);
  if (!modKey) return true;
  return isModuleEnabled(moduleState, modKey);
}

export function getModuleForStaffHref(href = '') {
  const clean = String(href || '').toLowerCase();
  for (const mod of MODULE_DEFINITIONS) {
    if (mod.staffPaths.some((p) => clean === p || clean.startsWith(p))) {
      return mod.key;
    }
  }
  return null;
}
