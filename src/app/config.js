/**
 * Site-level configuration. Everything Wix-specific that the UI needs beyond
 * the REST layer lives here so it can be tuned without touching view code.
 */

/** Wix metasite id — used only for owner-facing dashboard deep links. */
export const WIX_SITE_ID = "84489fa3-e628-498e-aabd-aa5b05957607";

/** Dashboard deep links surfaced in owner-facing empty states. */
export const DASHBOARD = {
  home: `https://manage.wix.com/dashboard/${WIX_SITE_ID}`,
  products: `https://manage.wix.com/dashboard/${WIX_SITE_ID}/wix-stores/products`,
  categories: `https://manage.wix.com/dashboard/${WIX_SITE_ID}/wix-stores/categories/list`,
  bookingServices: `https://manage.wix.com/dashboard/${WIX_SITE_ID}/bookings/services`,
  bookingStaff: `https://manage.wix.com/dashboard/${WIX_SITE_ID}/bookings/staff`,
  blogPosts: `https://manage.wix.com/dashboard/${WIX_SITE_ID}/blog/posts`,
  events: `https://manage.wix.com/dashboard/${WIX_SITE_ID}/events`,
};

/**
 * The public name shown in the header, hero, and document title.
 * Edit to match the business — the rest of the site adapts to whatever
 * content exists in Wix and needs no further changes.
 */
export const SITE_NAME = "Maison";

/** Short strapline under the hero headline. */
export const SITE_TAGLINE = "Everything we make, sell, write, and host — in one place.";
