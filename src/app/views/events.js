/**
 * Events: listing grid and event pages. The registration UI branches on
 * event.registration.type — RSVP form, ticket picker (reserve → Wix-hosted
 * ticket form), external link, or details only. Only OPEN_* registration
 * statuses accept new registrations.
 */

import { queryEvents, getEventBySlug } from "../../rest/wix-events-browse.js";
import { createRsvp, queryTicketDefinitions, reserveTickets, getTicketCheckoutUrl } from "../../rest/wix-events-registration.js";
import { renderRicos } from "../ricos.js";
import { el, mount, formatMoney, skeletonGrid, skeleton, toast, emptyState, errorPanel } from "../dom.js";
import { DASHBOARD } from "../config.js";

function eventCard(event) {
  const img = event.mainImage;
  const when = event.dateAndTimeSettings?.formatted?.dateAndTime || "Date to be announced";
  return el(
    "a",
    { class: "card", href: `#/events/${encodeURIComponent(event.slug)}` },
    el("div", { class: "card-media" }, img?.url ? el("img", { src: img.url, alt: img.altText || event.title, loading: "lazy" }) : el("div", { class: "card-media-fallback" }, "✳")),
    el(
      "div",
      { class: "card-body" },
      el("p", { class: "card-meta" }, when),
      el("h3", { class: "card-title" }, event.title),
      event.location?.name && el("p", { class: "card-sub" }, event.location.name),
      event.shortDescription && el("p", { class: "card-sub" }, event.shortDescription),
    ),
  );
}

export async function renderEvents(container) {
  mount(container, sectionHead("Events", "What's coming up."), skeletonGrid(6));
  try {
    let { events, nextOffset } = await queryEvents({ limit: 24 });
    if (!events.length) {
      mount(
        container,
        sectionHead("Events", ""),
        emptyState({
          title: "No upcoming events",
          copy: "Events published in the Wix dashboard appear here automatically.",
          linkHref: DASHBOARD.events,
          linkLabel: "Create an event in Wix",
        }),
      );
      return;
    }
    const grid = el("div", { class: "card-grid" }, events.map(eventCard));
    const more = el("div", { class: "load-more" });
    updateLoadMore();

    function updateLoadMore() {
      mount(
        more,
        nextOffset != null &&
          el(
            "button",
            {
              class: "btn btn-ghost",
              onclick: async (e) => {
                e.currentTarget.disabled = true;
                try {
                  const next = await queryEvents({ limit: 24, offset: nextOffset });
                  nextOffset = next.nextOffset;
                  for (const ev of next.events) grid.appendChild(eventCard(ev));
                } catch (err) {
                  toast(err.message);
                } finally {
                  updateLoadMore();
                }
              },
            },
            "Load more",
          ),
      );
    }

    mount(container, sectionHead("Events", "What's coming up."), grid, more);
  } catch (err) {
    mount(container, sectionHead("Events", ""), errorPanel(err.message));
  }
}

/* ----------------------------------------------------------- detail view */

export async function renderEvent(container, slug) {
  mount(container, el("div", { class: "detail-loading" }, skeleton("line"), skeleton("media"), skeleton("line-short")));

  const event = await getEventBySlug(slug);
  if (!event) {
    mount(container, emptyState({ title: "Event not found", copy: "It may have ended or been unpublished.", linkHref: "#/events", linkLabel: "Back to events" }));
    return;
  }

  const when = event.dateAndTimeSettings?.formatted?.dateAndTime || "Date to be announced";
  const where = event.location?.type === "ONLINE" ? "Online" : event.location?.name || (event.location?.locationTbd ? "Location to be announced" : "");
  const registrationOpen = String(event.registration?.status || "").startsWith("OPEN_");

  let registrationUI;
  switch (event.registration?.type) {
    case "RSVP":
      registrationUI = registrationOpen ? rsvpForm(event) : closedNote("Registration is closed for this event.");
      break;
    case "TICKETING":
      registrationUI = registrationOpen ? await ticketPicker(event) : closedNote("Ticket sales are closed for this event.");
      break;
    case "EXTERNAL":
      registrationUI = event.registration.external?.url
        ? el("a", { class: "btn btn-primary", href: event.registration.external.url, target: "_blank", rel: "noopener" }, "Register")
        : null;
      break;
    default:
      registrationUI = null;
  }

  const description = renderRicos(event.description);

  mount(
    container,
    el("a", { class: "back-link", href: "#/events" }, "← Events"),
    el(
      "article",
      { class: "detail-grid" },
      el(
        "div",
        { class: "detail-media" },
        event.mainImage?.url ? el("img", { src: event.mainImage.url, alt: event.mainImage.altText || event.title }) : el("div", { class: "card-media-fallback detail-fallback" }, "✳"),
      ),
      el(
        "div",
        { class: "detail-body" },
        el("h1", { class: "detail-title" }, event.title),
        el("p", { class: "detail-meta" }, when, where ? ` — ${where}` : ""),
        event.shortDescription && el("p", { class: "detail-tagline" }, event.shortDescription),
        registrationUI,
        description && el("div", { class: "detail-description" }, description),
      ),
    ),
  );
}

function closedNote(text) {
  return el("p", { class: "closed-note" }, text);
}

function rsvpForm(event) {
  const allowNo = event.registration?.rsvp?.responseType === "YES_AND_NO";
  const first = el("input", { class: "text-input", type: "text", autocomplete: "given-name" });
  const last = el("input", { class: "text-input", type: "text", autocomplete: "family-name" });
  const email = el("input", { class: "text-input", type: "email", autocomplete: "email" });
  let status = "YES";

  const submit = el("button", { class: "btn btn-primary" }, "RSVP");
  const wrap = el(
    "form",
    {
      class: "rsvp-form",
      onsubmit: async (e) => {
        e.preventDefault();
        if (!first.value.trim() || !last.value.trim() || !/.+@.+\..+/.test(email.value)) {
          toast("Please fill in your name and a valid email.");
          return;
        }
        submit.disabled = true;
        submit.textContent = "Sending…";
        try {
          const rsvp = await createRsvp(event.id, {
            firstName: first.value.trim(),
            lastName: last.value.trim(),
            email: email.value.trim(),
            status,
          });
          const note =
            rsvp?.status === "WAITLIST"
              ? "The event is full — you've been added to the waitlist."
              : "You're in! A confirmation email is on its way.";
          mount(wrap, el("p", { class: "rsvp-done" }, note));
        } catch (err) {
          toast(err.message);
          submit.disabled = false;
          submit.textContent = "RSVP";
        }
      },
    },
    el("h2", { class: "field-label" }, "RSVP"),
    allowNo &&
      el(
        "div",
        { class: "choice-row" },
        ["YES", "NO"].map((v) =>
          el(
            "button",
            {
              class: `choice${v === "YES" ? " choice-active" : ""}`,
              type: "button",
              onclick: (e) => {
                status = v;
                e.currentTarget.parentElement.querySelectorAll(".choice").forEach((n) => n.classList.remove("choice-active"));
                e.currentTarget.classList.add("choice-active");
              },
            },
            v === "YES" ? "I'll be there" : "Can't make it",
          ),
        ),
      ),
    el(
      "div",
      { class: "form-grid" },
      el("div", { class: "field" }, el("label", { class: "field-label" }, "First name"), first),
      el("div", { class: "field" }, el("label", { class: "field-label" }, "Last name"), last),
      el("div", { class: "field" }, el("label", { class: "field-label" }, "Email"), email),
    ),
    submit,
  );
  return wrap;
}

async function ticketPicker(event) {
  let defs = [];
  try {
    defs = await queryTicketDefinitions(event.id);
  } catch (err) {
    return errorPanel(`Could not load tickets: ${err.message}`);
  }
  defs = defs.filter((d) => d.saleStatus === "SALE_STARTED" || d.saleStatus === undefined);
  if (!defs.length) return closedNote("No tickets are on sale right now.");

  const quantities = new Map();
  const rows = defs.map((def) => {
    const soldOut = def.salesDetails?.soldOut;
    const priceLabel = def.free
      ? "Free"
      : def.pricingType === "DONATION"
        ? `From ${formatMoney(def.pricing?.minPrice || def.price)}`
        : formatMoney(def.pricing?.fixedPrice || def.price);
    const maxQty = Math.max(1, Math.min(def.limitPerCheckout || 10, 20));
    const qty = el(
      "select",
      {
        class: "text-input qty-select",
        disabled: soldOut,
        onchange: (e) => quantities.set(def.id, Number(e.target.value)),
      },
      Array.from({ length: maxQty + 1 }, (_, i) => el("option", { value: String(i) }, String(i))),
    );
    quantities.set(def.id, 0);

    let donationInput = null;
    if (def.pricingType === "DONATION") {
      donationInput = el("input", {
        class: "text-input donation-input",
        type: "number",
        min: def.pricing?.minPrice?.amount || "0",
        step: "0.01",
        placeholder: `Amount (min ${formatMoney(def.pricing?.minPrice || def.price)})`,
      });
    }

    return {
      def,
      donationInput,
      node: el(
        "div",
        { class: `ticket-row${soldOut ? " ticket-soldout" : ""}` },
        el(
          "div",
          { class: "ticket-info" },
          el("p", { class: "ticket-name" }, def.name, soldOut ? " — sold out" : ""),
          def.description && el("p", { class: "ticket-desc" }, def.description),
          el("p", { class: "ticket-price" }, priceLabel),
          donationInput,
        ),
        qty,
      ),
    };
  });

  const buy = el("button", { class: "btn btn-primary btn-block" }, "Get tickets");
  buy.addEventListener("click", async () => {
    const lines = [];
    for (const { def, donationInput } of rows) {
      const quantity = quantities.get(def.id) || 0;
      if (!quantity) continue;
      const line = { ticketDefinitionId: def.id, quantity };
      if (def.pricingType === "DONATION") {
        const amount = Number(donationInput?.value);
        const min = Number(def.pricing?.minPrice?.amount || 0);
        if (!amount || amount < min) {
          toast(`Enter an amount of at least ${formatMoney(def.pricing?.minPrice || def.price)} for "${def.name}".`);
          return;
        }
        line.guestPrice = String(amount);
      }
      lines.push(line);
    }
    if (!lines.length) {
      toast("Pick at least one ticket.");
      return;
    }
    buy.disabled = true;
    buy.textContent = "Reserving…";
    try {
      const reservation = await reserveTickets(lines);
      window.location.href = getTicketCheckoutUrl(event, reservation.id);
    } catch (err) {
      toast(err.message);
      buy.disabled = false;
      buy.textContent = "Get tickets";
    }
  });

  return el("section", { class: "ticket-picker" }, el("h2", { class: "field-label" }, "Tickets"), rows.map((r) => r.node), buy);
}

function sectionHead(title, sub) {
  return el("header", { class: "section-head" }, el("h1", { class: "section-title" }, title), sub && el("p", { class: "section-sub" }, sub));
}
