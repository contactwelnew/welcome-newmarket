import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { stripTypeScriptTypes } from "node:module";

const tsPath = path.resolve("supabase/functions/discovery-chat/index.ts");
let src = fs.readFileSync(tsPath, "utf8");

// Strip Deno imports and serve() entrypoint so we can unit-test the exact pure/query functions in Node.
src = src
  .replace(/import\s+\{\s*serve\s*\}\s+from\s+["'][^"']+["'];?/, "")
  .replace(/serve\s*\(\s*async\s*\([\s\S]*$/, "");

const mockRows = [
  {
    record_id: "biz-1",
    record_type: "business",
    title: "Crock A Doodle Georgina",
    business_name: "Crock A Doodle Georgina",
    summary: "Drop-in pottery painting studio offering kiln-fired ceramics, kids birthday parties, paint nights, and school groups.",
    location: "482 The Queensway S., Keswick, ON",
    community: "Keswick",
    is_out_of_area: false,
    category: "Arts & Culture",
    is_free: false,
    price_label: null,
    starts_at: null,
    expires_after: null,
    date_label: null,
    site_url: "/businesses/crock-a-doodle-georgina",
    source_url: "https://crockadoodle.com/",
    verified_at: "2026-11-25T12:00:00Z",
  },
  {
    record_id: "biz-2",
    record_type: "business",
    title: "Georgina Plumbing & Heating",
    business_name: "Georgina Plumbing & Heating",
    summary: "Licensed plumber, drain clearing, water heater installation, and emergency pipe repair.",
    location: "120 High St, Sutton, ON",
    community: "Sutton",
    is_out_of_area: false,
    category: "Home & Garden Services",
    is_free: false,
    price_label: null,
    starts_at: null,
    expires_after: null,
    date_label: null,
    site_url: "/businesses/georgina-plumbing-heating",
    source_url: "https://example.ca",
    verified_at: "2026-11-25T11:00:00Z",
  },
  {
    record_id: "biz-3",
    record_type: "business",
    title: "Simcoe Ridge Roofing",
    business_name: "Simcoe Ridge Roofing",
    summary: "Residential shingle roof repair, replacement, and eavestrough services.",
    location: "55 Dalton Rd, Sutton, ON",
    community: "Sutton",
    is_out_of_area: false,
    category: "Home & Garden Services",
    is_free: false,
    price_label: null,
    starts_at: null,
    expires_after: null,
    date_label: null,
    site_url: "/businesses/simcoe-ridge-roofing",
    source_url: "https://example.ca",
    verified_at: "2026-11-25T10:00:00Z",
  },
  {
    record_id: "biz-4",
    record_type: "business",
    title: "Lakeview Bistro",
    business_name: "Lakeview Bistro",
    summary: "Waterfront dining, brunch, dinner, and local craft beer.",
    location: "200 High St, Sutton, ON",
    community: "Sutton",
    is_out_of_area: false,
    category: "Dining & Restaurant",
    is_free: false,
    price_label: null,
    starts_at: null,
    expires_after: null,
    date_label: null,
    site_url: "/businesses/lakeview-bistro",
    source_url: "https://example.ca",
    verified_at: "2026-11-25T09:00:00Z",
  },
  {
    record_id: "evt-1",
    record_type: "event",
    title: "Keswick Community Market",
    business_name: "Georgina Farmers",
    summary: "Free outdoor artisan market with live music and kids crafts.",
    location: "The ROC, Keswick, ON",
    community: "Keswick",
    is_out_of_area: false,
    category: "community_events",
    is_free: true,
    price_label: "Free",
    starts_at: "2026-11-28",
    expires_after: "2026-11-28",
    date_label: "Sat, Nov 28",
    site_url: "/events/keswick-community-market",
    source_url: "https://example.ca",
    verified_at: "2026-11-25T08:00:00Z",
  },
  {
    record_id: "news-1",
    record_type: "news",
    title: "Town Council Approves 2027 Waterfront Trail Upgrade",
    business_name: "Town of Georgina",
    summary: "Council approved trail paving along Lake Simcoe.",
    location: "Georgina, ON",
    community: "Georgina",
    is_out_of_area: false,
    category: "municipal_news",
    is_free: false,
    price_label: null,
    starts_at: "2026-11-24",
    expires_after: null,
    date_label: "Nov 24, 2026",
    site_url: "/newsroom",
    source_url: "https://georgina.ca",
    verified_at: "2026-11-24T12:00:00Z",
  },
];

const jsCode = stripTypeScriptTypes(src, { mode: "strip" });
const factory = new Function(
  "Deno",
  "sbRestOverride",
  jsCode.replace(
    /async function sbRest\([\s\S]*?\n\}/,
    "async function sbRest(path) { return sbRestOverride(path); }"
  ) + "\nreturn { detectIntentAndFilters, fetchCandidates, scoreRecord, blobMatchesKeyword, formatChatAnswerAsHtml, deterministicAnswer };"
);

const fakeDeno = { env: { get: () => "" } };
const fakeSbRest = async (reqPath) => {
  const qs = reqPath.split("?")[1] || "";
  const sp = new URLSearchParams(qs);
  let out = [...mockRows];
  if (sp.get("is_out_of_area") === "eq.false") out = out.filter((r) => !r.is_out_of_area);
  if (sp.get("is_free") === "eq.true") out = out.filter((r) => r.is_free);
  const rt = sp.get("record_type");
  if (rt?.startsWith("eq.")) {
    const t = rt.slice(3);
    out = out.filter((r) => r.record_type === t);
  } else if (rt?.startsWith("in.(")) {
    const allowed = new Set(rt.slice(4, -1).split(","));
    out = out.filter((r) => allowed.has(r.record_type));
  }
  return out;
};

const { detectIntentAndFilters, fetchCandidates, formatChatAnswerAsHtml, deterministicAnswer } = factory(fakeDeno, fakeSbRest);

// 1. General service query without the word "business"
let f = detectIntentAndFilters("where can I paint pottery?");
let res = await fetchCandidates(f);
assert.equal(res[0]?.record_id, "biz-1", "Pottery painting query should find Crock A Doodle Georgina");

// 2. Service query with plural/stemming ("birthday parties" -> "party" / "parties")
f = detectIntentAndFilters("who does kids birthday parties in Keswick?");
res = await fetchCandidates(f);
assert.equal(res[0]?.record_id, "biz-1", "Kids birthday parties in Keswick should find Crock A Doodle Georgina");

// 3. Trade service query ("roof repair")
f = detectIntentAndFilters("looking for someone who does roof repair");
res = await fetchCandidates(f);
assert.equal(res[0]?.record_id, "biz-3", "Roof repair query should find Simcoe Ridge Roofing");

// 4. Plural trade query ("plumbers")
f = detectIntentAndFilters("any good plumbers in Sutton?");
res = await fetchCandidates(f);
assert.equal(res[0]?.record_id, "biz-2", "Plumbers in Sutton should find Georgina Plumbing & Heating");

// 5. Dining query
f = detectIntentAndFilters("where to eat in Sutton?");
res = await fetchCandidates(f);
assert.equal(res[0]?.record_id, "biz-4", "Dining in Sutton should find Lakeview Bistro");

// 6. Free event query
f = detectIntentAndFilters("free events in Keswick");
res = await fetchCandidates(f);
assert.equal(res[0]?.record_id, "evt-1", "Free events in Keswick should find Keswick Community Market");

// 7. News query
f = detectIntentAndFilters("latest Georgina news about council");
res = await fetchCandidates(f);
assert.equal(res[0]?.record_id, "news-1", "News query should find council article");

// 8. HTML link enforcement (no markdown markup allowed)
const mdSample = "[Crock A Doodle Georgina](/businesses/crock-a-doodle-georgina) and **Ram Kilns** in [Business Directory](https://welcomegeorgina.ca/directory)";
const htmlOut = formatChatAnswerAsHtml(mdSample, [mockRows[0]]);
assert.ok(htmlOut.includes('<a href="https://welcomegeorgina.ca/businesses/crock-a-doodle-georgina"'), "Must convert markdown link to HTML <a>");
assert.ok(!/\[[^\]]+\]\([^)]+\)/.test(htmlOut), "Must not contain markdown link syntax");
assert.ok(!/\*\*[^*]+\*\*/.test(htmlOut), "Must not contain markdown bold syntax");

const detOut = deterministicAnswer("businesses", [mockRows[0]], detectIntentAndFilters("pottery"), false);
assert.ok(detOut.includes('<a href="https://welcomegeorgina.ca/businesses/crock-a-doodle-georgina"'), "Deterministic answer must include HTML <a> link");
assert.ok(!/\[[^\]]+\]\([^)]+\)/.test(detOut), "Deterministic answer must not contain markdown");

console.log("ALL_DISCOVERY_CHAT_TESTS_OK (8/8 scenarios passed)");
