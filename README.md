# Wix Business Frontend

A dependency-free, client-only website for your Wix-managed business. The browser talks
directly to the Wix REST API using your site's public headless client ID — no SDK, no
backend, no build step. All content (products, services, posts, events) is served **live
from your Wix account**: whatever you add or change in the Wix dashboard appears here
instantly, with no code changes.

## How it works

- `src/rest/wix-client.js` mints an anonymous **visitor token** from the public
  `WIX_CLIENT_ID` (already set to `e1dbba84-2128-49da-8a7c-851fa72fffca` — it's a
  visitor-facing credential, not a secret) and persists the refresh token so the same
  visitor identity (and cart) survives reloads.
- On first load the app probes which Wix business apps are installed on your site and
  **adapts**: only the sections your site actually supports appear in the navigation.
  - **Shop** — Wix Stores: product grid, categories, product options/modifiers, stock
    states, cart drawer, Wix-hosted checkout.
  - **Book** — Wix Bookings: services, a two-week slot picker (appointments and
    classes), booking form, Wix-hosted payment.
  - **Events** — Wix Events: listings, event pages, RSVP forms, ticket reservation and
    the Wix-hosted ticket form.
  - **Journal** — Wix Blog: post feed, categories, full rich-content post pages.
- Installed-but-empty apps show an honest empty state with a deep link to the right
  dashboard page. Nothing is ever mocked or invented.

## Run it

Any static file server works (the site is plain HTML + ES modules):

```bash
npm run dev            # serves on http://localhost:3000
# or: python3 -m http.server 3000
```

Then open http://localhost:3000.

## Customize

- **Business name & tagline** — edit `SITE_NAME` / `SITE_TAGLINE` in
  `src/app/config.js`. Everything else adapts automatically.
- **Look & feel** — design tokens (colors, fonts, spacing) live at the top of
  `styles.css`.
- **Wix wiring** — the REST layer in `src/rest/` is copied as-is from Wix's official
  headless scaffolds. Wire new UI to its exported functions rather than editing their
  internals.

## Finish the setup in Wix

Content and commerce are managed in your Wix dashboard:

- Dashboard home: https://manage.wix.com/dashboard/84489fa3-e628-498e-aabd-aa5b05957607
- Store products: https://manage.wix.com/dashboard/84489fa3-e628-498e-aabd-aa5b05957607/wix-stores/products
- Booking services: https://manage.wix.com/dashboard/84489fa3-e628-498e-aabd-aa5b05957607/bookings/services
  (add **Staff** with working hours so time slots open up)
- Blog posts: https://manage.wix.com/dashboard/84489fa3-e628-498e-aabd-aa5b05957607/blog/posts
- Events: https://manage.wix.com/dashboard/84489fa3-e628-498e-aabd-aa5b05957607/events

For purchases and paid bookings/tickets to complete, connect a payment method in the
dashboard, and once the site is deployed, allow-list its domain on the headless OAuth
client (Settings → Headless) so Wix-hosted checkout can return to it.
