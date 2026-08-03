# 675 — Six Seventy Five · Boavista, Porto

The website for **675**, a six-apartment guesthouse in Boavista, Porto. A dependency-free,
client-only site (plain HTML + ES modules, no build step): the browser talks directly to
the Wix REST API using the site's public headless client ID, so everything you edit in
the Wix dashboard appears here live — no code changes, no redeploys for content.

## Site structure

- **Home** — the 675 hero, the apartments strip, a Porto teaser, plus previews of any
  other Wix content (events, journal, shop, experiences).
- **Stay** — the six apartments and house facilities, read live from Wix CMS (see below).
- **Porto** — an editorial guide to Boavista and the city, plus your own blog stories
  when the Wix Blog is installed.
- **Adaptive sections** — Experiences (Wix Bookings), Events, Journal (Blog), and Shop
  (Wix Stores) appear in the navigation only when the matching Wix app is installed on
  the site.

## Set up your content in Wix (one-time)

Everything below happens in the [Wix dashboard](https://manage.wix.com/dashboard/84489fa3-e628-498e-aabd-aa5b05957607).

### 1. The apartments (required)

In [CMS](https://manage.wix.com/dashboard/84489fa3-e628-498e-aabd-aa5b05957607/wix-cms) →
**Create Collection** named exactly **`Rooms`**, with these fields (field keys must match):

| Field key | Type | Notes |
|---|---|---|
| `title` | Text | e.g. "Apartment 1 — The Corner Suite" |
| `description` | Text | a short paragraph |
| `image` | Image | the room's main photo |
| `sleeps` | Number | e.g. 2 |
| `size` | Text | e.g. "45 m²" |
| `amenities` | Tags | e.g. Kitchen, A/C, Balcony |
| `order` | Number | display order 1–6 |

Then open the collection → **More Actions → Permissions & Privacy** and set
**Show content** to **Everyone** (the site reads as an anonymous visitor). Add one item
per apartment.

### 2. Facilities (optional)

A second collection named **`Facilities`** (`title` Text, `description` Text, `order`
Number), same Everyone read permission. It renders as a list on the Stay page; if the
collection doesn't exist, the section simply doesn't show.

### 3. Promote the city (optional)

Publish posts in the [Blog](https://manage.wix.com/dashboard/84489fa3-e628-498e-aabd-aa5b05957607/blog/posts)
(your Porto tips, neighbourhood guides, season stories) — they appear on the Porto page
and in the Journal. [Events](https://manage.wix.com/dashboard/84489fa3-e628-498e-aabd-aa5b05957607/events),
[Bookings services](https://manage.wix.com/dashboard/84489fa3-e628-498e-aabd-aa5b05957607/bookings/services)
(tours, experiences), and Stores products light up their own sections automatically.

### 4. Booking buttons

In `src/app/config.js` set:

- `BOOKING_URL` — your booking engine or Booking.com listing URL ("Book your stay" buttons
  stay hidden until this is set).
- `CONTACT_EMAIL` — the address for "Enquire" links (hidden until set).

## Run it locally

```bash
npm run dev            # serves on http://localhost:3000
# or: python3 -m http.server 3000
```

## Design

Brand tokens live at the top of `styles.css` (charcoal `#211e19`, ivory `#ede7db`, gold
`#a38b5f`, Playfair Display + Jost). Brand text lives in `src/app/config.js`.

## Notes

- The REST layer in `src/rest/` is copied as-is from Wix's official headless scaffolds,
  with this site's public client ID set (it's a visitor-facing credential, not a secret).
- Nothing is ever mocked: sections render live Wix content or an honest setup/empty state.
