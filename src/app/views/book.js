/**
 * Bookings: service list, per-service slot picker (appointments and classes),
 * booking form, and Wix-hosted checkout. Slots are always re-validated with
 * getAvailableSlot before an appointment is booked; participant counts are
 * capped by the service booking policy, never by slot capacity alone.
 */

import { queryServices, getService, mediaUrl, listSlotsForService, getAvailableSlot } from "../../rest/wix-bookings-services.js";
import { bookAndCheckout } from "../../rest/wix-bookings-checkout.js";
import { el, mount, formatMoney, formatLocalTime, skeletonGrid, skeleton, toast, emptyState, errorPanel } from "../dom.js";
import { DASHBOARD } from "../config.js";

const SLOT_WINDOW_DAYS = 14;

function servicePrice(service) {
  const rate = service.payment?.rateType;
  if (rate === "NO_FEE") return "Free";
  const fixed = service.payment?.fixed?.price;
  if (fixed) return formatMoney(fixed);
  if (rate === "VARIED") {
    const from = service.payment?.varied?.minPrice;
    return from ? `From ${formatMoney(from)}` : "Varies";
  }
  if (rate === "CUSTOM") return service.payment?.custom?.description || "";
  return "";
}

function serviceCard(service) {
  const img = service.media?.items?.[0]?.image;
  const src = img ? mediaUrl(img) : null;
  return el(
    "a",
    { class: "card", href: `#/book/${encodeURIComponent(service.id)}` },
    el("div", { class: "card-media" }, src ? el("img", { src, alt: img?.altText || service.name, loading: "lazy" }) : el("div", { class: "card-media-fallback" }, "◷")),
    el(
      "div",
      { class: "card-body" },
      el("h3", { class: "card-title" }, service.name),
      service.tagLine && el("p", { class: "card-sub" }, service.tagLine),
      el("p", { class: "card-price" }, servicePrice(service)),
    ),
  );
}

export async function renderBook(container) {
  mount(container, sectionHead("Book", "Appointments and classes, booked in a minute."), skeletonGrid(6));
  try {
    const { services } = await queryServices({ limit: 100 });
    const bookable = services.filter((s) => s.type !== "COURSE");
    if (!bookable.length) {
      mount(
        container,
        sectionHead("Book", ""),
        emptyState({
          title: "No services yet",
          copy: "Services created in the Wix dashboard appear here automatically. Add staff with working hours so time slots open up.",
          linkHref: DASHBOARD.bookingServices,
          linkLabel: "Add services in Wix",
        }),
      );
      return;
    }
    mount(container, sectionHead("Book", "Appointments and classes, booked in a minute."), el("div", { class: "card-grid" }, bookable.map(serviceCard)));
  } catch (err) {
    mount(container, sectionHead("Book", ""), errorPanel(err.message));
  }
}

/* ----------------------------------------------------------- detail view */

function localDateString(date, endOfDay = false) {
  const pad = (n) => String(n).padStart(2, "0");
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}T${endOfDay ? "23:59:59" : "00:00:00"}`;
}

export async function renderService(container, serviceId) {
  mount(container, el("div", { class: "detail-loading" }, skeleton("line"), skeleton("media"), skeleton("line-short")));

  let service;
  try {
    service = await getService(serviceId);
  } catch (err) {
    mount(container, errorPanel(err.message));
    return;
  }
  if (!service) {
    mount(container, emptyState({ title: "Service not found", copy: "It may have been removed.", linkHref: "#/book", linkLabel: "Back to services" }));
    return;
  }

  const from = new Date();
  const to = new Date();
  to.setDate(to.getDate() + SLOT_WINDOW_DAYS);

  let slots = [];
  let slotError = null;
  try {
    const res = await listSlotsForService(service, {
      fromLocalDate: localDateString(from),
      toLocalDate: localDateString(to, true),
    });
    slots = res.slots.filter((s) => s.bookable !== false);
  } catch (err) {
    slotError = err.message;
  }

  const byDay = new Map();
  for (const slot of slots) {
    const day = slot.localStartDate?.split("T")[0];
    if (!day) continue;
    if (!byDay.has(day)) byDay.set(day, []);
    byDay.get(day).push(slot);
  }

  const state = { slot: null, participants: 1 };
  const policyMax = service.bookingPolicy?.participantsPolicy?.maxParticipantsPerBooking || 1;

  const bookBtn = el("button", { class: "btn btn-primary btn-block", disabled: true }, "Select a time");
  const form = bookingForm();
  const participantsField = el("div", { class: "field", hidden: true });

  function syncParticipants() {
    if (policyMax <= 1) {
      participantsField.hidden = true;
      state.participants = 1;
      return;
    }
    const cap = state.slot?.remainingCapacity ? Math.min(policyMax, state.slot.remainingCapacity) : policyMax;
    const select = el(
      "select",
      {
        class: "text-input",
        onchange: (e) => {
          state.participants = Number(e.target.value);
        },
      },
      Array.from({ length: cap }, (_, i) => el("option", { value: String(i + 1), selected: state.participants === i + 1 }, String(i + 1))),
    );
    mount(participantsField, el("label", { class: "field-label" }, "Participants"), select);
    participantsField.hidden = false;
    if (state.participants > cap) state.participants = cap;
  }

  function syncBookBtn() {
    const ready = state.slot && form.isValid();
    bookBtn.disabled = !ready;
    bookBtn.textContent = state.slot ? "Book & pay" : "Select a time";
  }
  form.onInput(syncBookBtn);

  bookBtn.addEventListener("click", async () => {
    if (!state.slot) return;
    bookBtn.disabled = true;
    bookBtn.textContent = "Booking…";
    try {
      let slot = state.slot;
      // Appointments: re-validate right before booking (slots get taken) and
      // pick up the staff resource. Class slots come from scheduled sessions.
      if (!slot.eventInfo?.eventId) {
        const fresh = await getAvailableSlot(service.id, {
          localStartDate: slot.localStartDate,
          localEndDate: slot.localEndDate,
        });
        if (!fresh || fresh.bookable === false) {
          throw new Error("That time was just taken — please pick another slot.");
        }
        slot = fresh;
      }
      const { checkoutUrl } = await bookAndCheckout(slot, form.values(), { totalParticipants: state.participants });
      window.location.href = checkoutUrl;
    } catch (err) {
      toast(err.message);
      bookBtn.disabled = false;
      syncBookBtn();
    }
  });

  const dayBlocks = [...byDay.entries()].map(([day, daySlots]) => {
    const date = new Date(`${day}T12:00:00`);
    const heading = new Intl.DateTimeFormat(undefined, { weekday: "long", month: "long", day: "numeric" }).format(date);
    const row = el("div", { class: "choice-row" });
    for (const slot of daySlots) {
      const btn = el(
        "button",
        {
          class: "choice",
          type: "button",
          onclick: () => {
            state.slot = slot;
            container.querySelectorAll(".choice-active").forEach((n) => n.classList.remove("choice-active"));
            btn.classList.add("choice-active");
            syncParticipants();
            syncBookBtn();
          },
        },
        formatLocalTime(slot.localStartDate),
      );
      row.appendChild(btn);
    }
    return el("div", { class: "slot-day" }, el("h3", { class: "slot-day-title" }, heading), row);
  });

  const img = service.media?.items?.[0]?.image;
  const src = img ? mediaUrl(img) : null;

  mount(
    container,
    el("a", { class: "back-link", href: "#/book" }, "← Services"),
    el(
      "article",
      { class: "detail-grid" },
      el("div", { class: "detail-media" }, src ? el("img", { src, alt: img?.altText || service.name }) : el("div", { class: "card-media-fallback detail-fallback" }, "◷")),
      el(
        "div",
        { class: "detail-body" },
        el("h1", { class: "detail-title" }, service.name),
        el("p", { class: "detail-price" }, servicePrice(service)),
        service.tagLine && el("p", { class: "detail-tagline" }, service.tagLine),
        service.description && el("p", { class: "detail-description" }, service.description),
        el(
          "section",
          { class: "slot-picker" },
          el("h2", { class: "field-label" }, `Next ${SLOT_WINDOW_DAYS} days`),
          slotError
            ? errorPanel(slotError)
            : dayBlocks.length
              ? dayBlocks
              : el("p", { class: "empty-copy" }, "No open times in the next two weeks. Check back soon."),
        ),
        dayBlocks.length ? [form.element, participantsField, bookBtn] : null,
      ),
    ),
  );
  syncParticipants();
}

function bookingForm() {
  const listeners = [];
  const fields = {
    firstName: input("First name", "given-name"),
    lastName: input("Last name", "family-name"),
    email: input("Email", "email", "email"),
    phone: input("Phone", "tel", "tel"),
  };

  function input(label, autocomplete, type = "text") {
    const node = el("input", { class: "text-input", type, autocomplete, oninput: () => listeners.forEach((fn) => fn()) });
    return { node, label };
  }

  const element = el(
    "div",
    { class: "form-grid" },
    Object.values(fields).map((f) => el("div", { class: "field" }, el("label", { class: "field-label" }, f.label), f.node)),
  );

  return {
    element,
    onInput: (fn) => listeners.push(fn),
    isValid: () => /.+@.+\..+/.test(fields.email.node.value) && fields.firstName.node.value.trim() && fields.lastName.node.value.trim(),
    values: () => ({
      firstName: fields.firstName.node.value.trim(),
      lastName: fields.lastName.node.value.trim(),
      email: fields.email.node.value.trim(),
      phone: fields.phone.node.value.trim() || undefined,
    }),
  };
}

function sectionHead(title, sub) {
  return el("header", { class: "section-head" }, el("h1", { class: "section-title" }, title), sub && el("p", { class: "section-sub" }, sub));
}
