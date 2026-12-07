import { describe, it, expect } from 'vitest';
import {
  communityFromAddress, resolveCommunity, normalizeAddress, mapsQuery,
  stripServiceTags, parseServiceTypes, serviceTypesFor, OUT_OF_AREA
} from '../src/utils/communities.js';
import { safeHref } from '../src/utils/links.js';

describe('communities', () => {
  it('reads the town that follows the street', () => {
    expect(communityFromAddress('20 Baldwin St, Sutton')).toBe('Sutton');
    expect(communityFromAddress('Pefferlaw Rd, Udora')).toBe('Udora');
    expect(communityFromAddress('1 Lake Dr E, Jacksons Point')).toBe("Jackson's Point");
    expect(communityFromAddress('23721 ON-48, Baldwin, ON L0E 1A0, Georgina, ON')).toBe('Baldwin');
    expect(communityFromAddress('Beaverton, ON (Out of Area)')).toBe(OUT_OF_AREA);
    expect(communityFromAddress('Main St')).toBeNull();
  });

  it('keeps the community the submitter picked', () => {
    expect(resolveCommunity('Keswick', '26 The Queensway S')).toBe('Keswick');
    expect(resolveCommunity('Out of Area', '22 Sutton Rd, Uxbridge')).toBe(OUT_OF_AREA);
    expect(resolveCommunity('All Georgina', '1 Main St, Sutton')).toBe('Sutton');
    expect(resolveCommunity('Georgina', 'Main St')).toBe('Georgina');
    expect(resolveCommunity('Jacksons Point', '')).toBe("Jackson's Point");
  });

  it('stores addresses one way', () => {
    expect(normalizeAddress('44 High St, Sutton', 'Sutton')).toBe('44 High St, Sutton, Georgina, ON');
    expect(normalizeAddress('23721 ON-48, Baldwin, ON L0E 1A0', 'Baldwin')).toBe('23721 ON-48, Baldwin, ON L0E 1A0');
    expect(normalizeAddress('123 High St, Sutton, Ontario', 'Sutton')).toBe('123 High St, Sutton, Ontario');
    expect(normalizeAddress('123 Main St, Beaverton', OUT_OF_AREA)).toBe('123 Main St, Beaverton');
    expect(mapsQuery('Beaverton, ON (Out of Area)')).toBe('Beaverton, ON');
  });

  it('handles dining service tags', () => {
    expect(stripServiceTags('[Eat-In, Take-Out] [Eat-In, Take-Out] Brunch')).toBe('Brunch');
    expect(stripServiceTags('[Dine-In Only] Brunch')).toBe('Brunch');
    expect(parseServiceTypes('[Eat-In, Take-Out] Brunch', '')).toEqual(['Eat In', 'Take Out']);
    expect(parseServiceTypes('[Delivery] Wings', 'Eat in too')).toEqual(['Delivery']);
    expect(parseServiceTypes('Patio seating', 'We deliver daily')).toEqual(['Delivery']);
    expect(parseServiceTypes('Reheating tips', '')).toEqual([]);
    expect(serviceTypesFor({ service_options: [] , title: '[Eat-In] X' })).toEqual([]);
    expect(serviceTypesFor({ service_options: ['Delivery', 'Eat In'] })).toEqual(['Eat In', 'Delivery']);
    expect(serviceTypesFor({ title: '[Take-Out] Wings' })).toEqual(['Take Out']);
  });

  it('only allows http(s) links', () => {
    expect(safeHref('https://route48.ca')).toBe('https://route48.ca');
    expect(safeHref('javascript:alert(1)')).toBe('#');
    expect(safeHref('')).toBe('#');
  });
});
