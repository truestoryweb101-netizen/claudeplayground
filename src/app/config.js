/**
 * Site-level configuration for 675 — Six Seventy Five (Boavista, Porto).
 * Everything Wix-specific that the UI needs beyond the REST layer lives here.
 */

/** Wix metasite id — used only for owner-facing dashboard deep links. */
export const WIX_SITE_ID = "84489fa3-e628-498e-aabd-aa5b05957607";

/** Dashboard deep links surfaced in owner-facing empty states. */
export const DASHBOARD = {
  home: `https://manage.wix.com/dashboard/${WIX_SITE_ID}`,
  cms: `https://manage.wix.com/dashboard/${WIX_SITE_ID}/wix-cms`,
  products: `https://manage.wix.com/dashboard/${WIX_SITE_ID}/wix-stores/products`,
  bookingServices: `https://manage.wix.com/dashboard/${WIX_SITE_ID}/bookings/services`,
  blogPosts: `https://manage.wix.com/dashboard/${WIX_SITE_ID}/blog/posts`,
  events: `https://manage.wix.com/dashboard/${WIX_SITE_ID}/events`,
};

/* ------------------------------------------------------------------ brand */

export const SITE_NAME = "675";
export const SITE_WORDMARK = "Six Seventy Five";
export const SITE_LOCATION = "Boavista, Porto";
export const SITE_TAGLINE =
  "Six apartments in the heart of Boavista — a quiet base for living Porto like a local.";

/* ------------------------------------------------------------- CMS wiring */

/**
 * The Wix CMS collections this site reads. Create them in the dashboard
 * (CMS → Create Collection) with these exact IDs, set the collection's
 * "Show content" permission to Everyone, and the site picks them up live.
 *
 * Rooms fields (all optional except title):
 *   title (Text), description (Text), image (Image), sleeps (Number),
 *   size (Text, e.g. "45 m²"), amenities (Tags), order (Number)
 *
 * Facilities fields:
 *   title (Text), description (Text), order (Number)
 */
export const ROOMS_COLLECTION = "Rooms";
export const FACILITIES_COLLECTION = "Facilities";

/* ---------------------------------------------------------------- contact */

/**
 * Booking / enquiry destinations. Leave empty to hide the buttons.
 * BOOKING_URL can point at your booking engine or a Booking.com listing;
 * CONTACT_EMAIL renders as an "Enquire" mail link on room pages.
 */
export const BOOKING_URL = "";
export const CONTACT_EMAIL = "";
