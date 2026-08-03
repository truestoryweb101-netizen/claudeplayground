/**
 * Runtime capability detection.
 *
 * The site is built over whatever Wix business solutions the owner actually
 * uses. Each probe is a cheap authenticated read; a 401/403/404/428 means the
 * app isn't installed on the site, so its section (and nav link) is hidden.
 * An installed-but-empty solution still shows, with an honest empty state —
 * content is never invented client-side.
 *
 * Results are cached in sessionStorage so navigation doesn't re-probe.
 */

import { countProducts } from "../rest/wix-store-catalog.js";
import { countServices } from "../rest/wix-bookings-services.js";
import { getTotalPosts } from "../rest/wix-blog.js";
import { countUpcomingEvents } from "../rest/wix-events-browse.js";

const CACHE_KEY = "wix-capabilities-v1";
const NOT_INSTALLED = new Set([401, 403, 404, 428]);

const PROBES = {
  shop: countProducts,
  book: countServices,
  journal: getTotalPosts,
  events: countUpcomingEvents,
};

let inflight = null;

async function probeOne(name, fn) {
  try {
    const count = await fn();
    return { name, installed: true, count: Number(count) || 0 };
  } catch (err) {
    if (NOT_INSTALLED.has(err?.status)) return { name, installed: false, count: 0 };
    // Network/transient failure: report installed-unknown so the section still
    // renders and its own fetch can surface the real error.
    return { name, installed: true, count: null, error: String(err?.message || err) };
  }
}

/**
 * Detect which solutions are live on the site.
 * @returns {Promise<Record<string, { installed: boolean, count: number|null }>>}
 */
export async function detectCapabilities({ fresh = false } = {}) {
  if (!fresh) {
    try {
      const cached = sessionStorage.getItem(CACHE_KEY);
      if (cached) return JSON.parse(cached);
    } catch {
      /* storage unavailable — probe every time */
    }
  }
  if (!inflight) {
    inflight = Promise.all(Object.entries(PROBES).map(([name, fn]) => probeOne(name, fn))).then((results) => {
      const caps = {};
      for (const r of results) caps[r.name] = { installed: r.installed, count: r.count };
      try {
        sessionStorage.setItem(CACHE_KEY, JSON.stringify(caps));
      } catch {
        /* ignore */
      }
      inflight = null;
      return caps;
    });
  }
  return inflight;
}
