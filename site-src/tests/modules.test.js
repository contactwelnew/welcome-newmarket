import { describe, expect, it } from 'vitest';
import {
  DEFAULT_MODULE_STATE,
  MODULE_DEFINITIONS,
  PRESETS,
  isModuleEnabled,
  isPathEnabled,
} from '../src/config/modules';
import { staffMenuFor } from '../src/utils/staffMenu';

describe('Modularization & Maintenance Gate', () => {
  it('starts in Maintenance Mode with all optional modules OFF (Starter default)', () => {
    expect(DEFAULT_MODULE_STATE.maintenance_mode).toBe(true);
    for (const mod of MODULE_DEFINITIONS) {
      expect(isModuleEnabled(DEFAULT_MODULE_STATE, mod.key)).toBe(false);
    }
  });

  it('keeps Core Foundation routes enabled when optional modules are OFF', () => {
    for (const corePath of ['/', '/directory', '/businesses/test-shop', '/contact', '/privacy', '/terms', '/login']) {
      expect(isPathEnabled(DEFAULT_MODULE_STATE, corePath)).toBe(true);
    }
  });

  it('blocks disabled module routes and enables them when toggled ON', () => {
    expect(isPathEnabled(DEFAULT_MODULE_STATE, '/events')).toBe(false);
    expect(isPathEnabled(DEFAULT_MODULE_STATE, '/dining')).toBe(false);
    expect(isPathEnabled(DEFAULT_MODULE_STATE, '/sales')).toBe(false);
    expect(isPathEnabled(DEFAULT_MODULE_STATE, '/hamper')).toBe(false);
    expect(isPathEnabled(DEFAULT_MODULE_STATE, '/subscribe')).toBe(false);
    expect(isPathEnabled(DEFAULT_MODULE_STATE, '/advertise')).toBe(false);
    expect(isPathEnabled(DEFAULT_MODULE_STATE, '/weather')).toBe(false);
    expect(isPathEnabled(DEFAULT_MODULE_STATE, '/christmas-lights')).toBe(false);

    const growthState = { ...DEFAULT_MODULE_STATE };
    for (const k of PRESETS.growth.enabled) growthState[k] = true;
    expect(isPathEnabled(growthState, '/events')).toBe(true);
    expect(isPathEnabled(growthState, '/dining')).toBe(true);
    expect(isPathEnabled(growthState, '/sales')).toBe(true);
    expect(isPathEnabled(growthState, '/weather')).toBe(true);
    expect(isPathEnabled(growthState, '/advertise')).toBe(false);
  });

  it('filters staff menu items by active modules while keeping Site Modules & Core admin tools', () => {
    const starterMenu = staffMenuFor('super_admin', DEFAULT_MODULE_STATE);
    const hrefs = starterMenu.flatMap((g) => g.items.map((i) => i.href));
    expect(hrefs).toContain('/staff/modules.html');
    expect(hrefs).toContain('/staff/businesses.html');
    expect(hrefs).toContain('/staff/admin-approvals.html');
    expect(hrefs).not.toContain('/staff/lead-hunter.html');
    expect(hrefs).not.toContain('/staff/search-sponsors.html');
    expect(hrefs).not.toContain('/hamper/admin.html');
  });
});
