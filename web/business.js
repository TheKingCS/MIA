/*
 * business.js — Orders & Quotes (claude, 2026-10-17, DEC-0030 phase C).
 * Renders MIA.business() (core/web_business.py) in tabs: Orders (what's
 * owed, Payment, Start Build, Ready / Delivered), Quotes (what the price
 * is made of, Sent / Accepted / Declined), Customers, and the Portfolio of
 * finished builds (Feature). Every button proposes an action from
 * core/business_actions.py. Formatting only. DEC-0153: ?business=<id> shows one business's own orders and quotes
 * ("none": the ones not sorted yet), and adding one there starts it in that business; each row says its business.
 */
(function () {
  "use strict";
  const { el, act, form } = MIAShell;
  const $ = (id) => document.getElementById(id);
  const TABS = [["orders", "Orders"], ["quotes", "Quotes"], ["customers", "Customers"], ["portfolio", "Portfolio"]];
  let page = null;
  const only = new URLSearchParams(location.search).get("business") || "";
  let tab = TABS.some(([t]) => t === location.hash.slice(1)) ? location.hash.slice(1) : "orders";

  const btn = (label, cls, onclick) => el("button", { type: "button", class: "btn " + cls, onclick }, label);
  const buttons = (...list) => el("div", { class: "row-buttons" }, list.filter(Boolean));
  const chip = (text, cls) => el("span", { class: "chip " + (cls || "") }, text);
  const section = (title, actions, ...body) =>
    el("section", { class: "glass money-section" }, el("div", { class: "sect" }, el("h2", {}, title), actions), ...body);
  const day = (iso) => iso ? new Date(iso + "T00:00:00").toLocaleDateString(undefined, { month: "short", day: "numeric" }) : "";
  const STATUS = { Open: "", Building: "chip-soon", Ready: "chip-ok", Delivered: "chip-ok", Cancelled: "chip-bad",
    Draft: "", Sent: "chip-soon", Accepted: "chip-ok", Declined: "chip-bad" };

  async function add(key, title) {
    const start = only && only !== "none" && key !== "customer" ? { entity_id: only } : {};
    const v = await form(title, page.forms[key].fields, start, page.picks);
    if (v) act({ kind: key + ".add", params: Object.assign({}, start, v) });
  }
  async function edit(key, item, name) {
    const v = await form("Edit " + name, page.forms[key].fields, item.values, page.picks);
    if (v) act({ kind: key + ".edit", params: Object.assign({ [page.forms[key].id_param]: item.id }, v) });
  }
  const del = (key, item) => act({ kind: key + ".delete", params: { [page.forms[key].id_param]: item.id } });
  async function pay(o) {
    const v = await form("Payment On " + o.title, [{ name: "amount", label: "What they paid", type: "money", required: true, options: [], default: o.left_value || null }], {});
    if (v) act({ kind: "order.pay", params: { order_id: o.id, amount: v.amount } });
  }
  async function accept(q) {
    const v = await form("Accept " + q.title, [{ name: "due_date", label: "When it's due (optional)", type: "date", required: false, options: [], default: null }], {});
    if (v) act({ kind: "quote.accept", params: { quote_id: q.id, due_date: v.due_date } });
  }
  const status = (o, s) => act({ kind: "order.status", params: { order_id: o.id, status: s } });
  // MIA drafts an order's invoice the same way (what's paid, what's left); you press Send.
  async function emailInvoice(o) {
    if (!(await act({ kind: "order.invoice", params: { order_id: o.id } }))) return;
    try {
      const all = await MIA.emailDrafts();
      const d = all.drafts.find((x) => x.subject.endsWith(": " + o.title)) || all.drafts[0];
      if (d) MIAShell.showDraft(d, all.can_send);
    } catch (e) { MIAShell.say(e.message); }
  }
  // A follow-up for a quote sent with no answer (core/quote_followups.py): drafted, then opened to check and Send.
  async function followUp(q) {
    if (!(await act({ kind: "quote.followup", params: { quote_id: q.id } }))) return;
    try {
      const all = await MIA.emailDrafts();
      const d = all.drafts.find((x) => x.subject === "Following up: your quote for " + q.title) || all.drafts[0];
      if (d) MIAShell.showDraft(d, all.can_send);
    } catch (e) { MIAShell.say(e.message); }
  }

  // MIA drafts the quote email; you check it and press Send (never sent by itself).
  async function emailQuote(q) {
    if (!(await act({ kind: "quote.email", params: { quote_id: q.id } }))) return;
    try {
      const all = await MIA.emailDrafts();
      const d = all.drafts.find((x) => x.subject === "Your quote: " + q.title) || all.drafts[0];
      if (d) MIAShell.showDraft(d, all.can_send);
    } catch (e) { MIAShell.say(e.message); }
  }

  // The canvas's order card (DEC-0113): what and the price, who and what's owed, the stage rail (New, Building,
  // Ready, Delivered), and the one step the engine says moves it on (core/web_business.order_stage).
  function orderCard(o) {
    const st = o.stage, step = st.next;
    const run = step ? (step.opens === "payment" ? () => pay(o) : () => act(step.action)) : null;
    return el("article", { class: "glass ord-card" + (o.overdue ? " overdue" : "") },
      el("div", { class: "ord-line" }, el("h3", {}, o.title), el("span", { class: "ord-price" }, o.price)),
      el("div", { class: "ord-line ord-sub" },
        el("span", { class: "dim" }, [only ? null : o.business, o.customer, o.quantity > 1 ? o.quantity + " ×" : null, o.due ? (o.overdue ? "was due " : "due ") + day(o.due) : null]
          .filter(Boolean).join(" · ")),
        el("span", { class: "ord-owed" + (o.left_value > 0 ? " owed" : " paid") }, o.left_value > 0 ? o.left + " owed" : "Paid")),
      st.index != null ? el("div", { class: "ord-rail", role: "img", "aria-label": "Stage: " + st.name },
        st.names.map((n, i) => el("span", { class: "ord-seg" + (i < st.index ? " done" : i === st.index ? " now" : ""), title: n }))) : null,
      el("div", { class: "ord-line ord-foot" }, el("span", { class: "ord-stage" }, st.name),
        step ? btn(step.label, "btn-ghost btn-small ord-next", run) : null),
      o.build && !o.build.finished ? el("p", { class: "dim ord-build" }, "Build" + (o.build.steps ? " · " + o.build.steps + " steps" : "") + " · ",
        el("a", { href: "workshop.html#builds" }, "open it")) : null,
      o.open ? el("div", { class: "row-buttons ord-more" },
        o.left_value > 0 && !(step && step.opens === "payment") ? btn("Payment", "btn-ghost btn-small", () => pay(o)) : null,
        btn("Email Invoice", "btn-ghost btn-small", () => emailInvoice(o)),
        btn("Edit", "btn-ghost btn-small", () => edit("order", o, o.title)),
        btn("Cancel Order", "btn-ghost btn-small", () => status(o, "Cancelled"))) :
        o.status === "Delivered" ? el("div", { class: "row-buttons ord-more" },
          btn("Ask For A Review", "btn-ghost btn-small", () => act({ kind: "order.review_request", params: { order_id: o.id } })),
          btn("Email Invoice", "btn-ghost btn-small", () => emailInvoice(o))) : null);
  }

  function quoteCard(q) {
    return el("article", { class: "glass craft-card" },
      el("div", { class: "craft-head static" },
        el("div", {}, el("h3", {}, q.title), el("p", { class: "dim" },
          [only ? null : q.business, q.customer, q.quantity > 1 ? q.quantity + " ×" : null, q.recipe, q.valid_until ? "good until " + day(q.valid_until) : null].filter(Boolean).join(" · "))),
        chip(q.status, STATUS[q.status])),
      el("div", { class: "craft-tiles" },
        el("div", { class: "craft-tile ok" }, el("span", { class: "dim" }, "Price"), el("strong", {}, q.price)),
        q.custom_price && q.suggested ? el("div", { class: "craft-tile" }, el("span", { class: "dim" }, "Suggested"), el("strong", {}, q.suggested)) : null),
      q.parts.length ? el("ul", { class: "craft-needs" }, q.parts.map(([label, value]) => el("li", {}, el("span", {}, label), el("span", { class: "dim" }, value)))) : null,
      q.notes ? el("p", { class: "dim" }, q.notes) : null,
      buttons(q.open ? btn("Email Quote", "btn-amber btn-small", () => emailQuote(q)) : null,
        q.open && q.status === "Draft" ? btn("Sent", "btn-ghost btn-small", () => act({ kind: "quote.send", params: { quote_id: q.id } })) : null,
        q.status === "Sent" ? btn("Follow Up", "btn-ghost btn-small", () => followUp(q)) : null,
        q.open ? btn("Accepted", "btn-green btn-small", () => accept(q)) : null,
        q.open ? btn("Declined", "btn-ghost btn-small", () => act({ kind: "quote.decline", params: { quote_id: q.id } })) : null,
        q.open ? btn("Edit", "btn-ghost btn-small", () => edit("quote", q, q.title)) : null,
        btn("Delete", "btn-ghost btn-small", () => del("quote", q))));
  }

  const mediaUrl = (p, m) => "/api/workshop/builds/" + encodeURIComponent(p.id) + "/media?name=" + encodeURIComponent(m.name);
  function portfolioCard(p) {
    const pics = p.photos.filter((m) => m.kind === "image");
    const shown = pics.filter((m) => m.tag === "after").concat(pics.filter((m) => m.tag !== "after")).slice(0, 4);
    return el("article", { class: "glass craft-card" + (p.featured ? " featured" : "") },
      el("div", { class: "craft-head static" }, el("div", {}, el("h3", {}, p.name),
        el("p", { class: "dim" }, [p.dimensions, p.sold ? "sold for " + p.sold : null].filter(Boolean).join(" · "))),
        p.featured ? chip("Featured", "chip-ok") : null),
      shown.length ? el("div", { class: "media-grid" }, shown.map((m) => {
        const img = el("img", { alt: p.name + (m.tag ? " (" + m.tag + ")" : ""), loading: "lazy" });
        MIA.image(mediaUrl(p, m)).then((src) => { if (src) img.src = src; });
        return el("div", { class: "media-tile kind-image" }, img, m.tag ? el("span", { class: "craft-tag tag-" + m.tag }, m.tag === "during" ? "Progress" : m.tag.charAt(0).toUpperCase() + m.tag.slice(1)) : null);
      })) : el("p", { class: "dim" }, "No photos yet: add before and after photos on the build."),
      p.description ? el("p", {}, p.description) : null,
      buttons(btn(p.featured ? "Unfeature" : "Feature", "btn-ghost btn-small", () => act({ kind: "portfolio.feature", params: { job_id: p.id } }))));
  }

  const VIEWS = {
    orders: () => {
      const open = page.orders.filter((o) => o.open), done = page.orders.filter((o) => !o.open);
      const watch = (page.cash_watch || []).length ? section("Money Watch", null, el("div", { class: "rows" },
        page.cash_watch.map((w) => el("div", { class: "row" }, el("div", {}, el("div", { class: "row-title" }, w.title),
          el("div", { class: "row-sub" }, w.text)))))) : null;
      return [watch, section("Orders", btn("Add Order", "btn-amber", () => add("order", "Add An Order")),
        open.length ? el("div", { class: "craft-grid" }, open.map(orderCard))
          : el("p", { class: "empty" }, "No open orders. Accept a quote, or add an order someone placed.")),
      done.length ? section("Done", null, el("div", { class: "craft-grid" }, done.map(orderCard))) : null].filter(Boolean);
    },
    quotes: () => section("Quotes", btn("Add Quote", "btn-amber", () => add("quote", "Add A Quote")),
      page.quotes.length ? el("div", { class: "craft-grid" }, page.quotes.map(quoteCard))
        : el("p", { class: "empty" }, "Price a job: pick a recipe and MIA adds up its materials, your time, extras and your margin.")),
    customers: () => section("Customers", btn("Add Customer", "btn-amber", () => add("customer", "Add A Customer")),
      page.customers.length ? el("div", { class: "rows" }, page.customers.map((c) => el("div", { class: "row money-row" },
        el("div", {}, el("div", { class: "row-title" }, c.name),
          el("div", { class: "row-sub" }, [c.phone, c.email, c.orders ? c.orders + (c.orders === 1 ? " order" : " orders") : null,
            c.spent ? "paid " + c.spent : null, c.quiet ? "gone quiet" : null].filter(Boolean).join(" · ")),
          c.ready ? el("div", { class: "row-sub" }, "Ready to buy, " + c.ready.score + "/100: " + c.ready.why
            + ". Most often: " + c.ready.offer) : null),
        buttons(c.quiet ? btn("Write A Note", "btn-ghost btn-small", () => act({ kind: "customer.winback", params: { customer_id: c.id } })) : null,
          btn("Edit", "btn-ghost btn-small", () => edit("customer", c, c.name)), btn("Delete", "btn-ghost btn-small", () => del("customer", c))))))
        : el("p", { class: "empty" }, "No customers yet.")),
    portfolio: () => [(page.posts || []).length ? section("Posts To Share", null, el("div", { class: "rows" },
      page.posts.map((p) => el("div", { class: "row" }, el("div", {}, el("div", { class: "row-title" }, p.name),
        el("div", { class: "row-sub" }, "Finished " + day(p.finished)), el("p", { class: "post-text" }, p.text)),
        buttons(btn("Copy", "btn-amber btn-small", () => { MIAShell.copy(p.text); MIAShell.say("Copied the post about " + p.name + "."); }),
          btn("Mark Posted", "btn-ghost btn-small", () => act({ kind: "post.done", params: { source: p.source } })),
          btn("Skip", "btn-ghost btn-small", () => act({ kind: "post.skip", params: { source: p.source } }))))))) : null,
      section("Portfolio", null,
      page.portfolio.length ? el("div", { class: "craft-grid" }, page.portfolio.map(portfolioCard))
        : el("p", { class: "empty" }, "Finished builds show here with their photos. Feature your best ones."))],
  };

  function draw() {
    const c = page.counts;
    $("strip").replaceChildren(
      el("div", { class: "cell soon" }, el("span", { class: "n" }, c.open_orders), el("span", { class: "t" }, "Open Orders")),
      el("div", { class: "cell ok" }, el("span", { class: "n" }, c.open_quotes), el("span", { class: "t" }, "Open Quotes")),
      el("div", { class: "cell ok" }, el("span", { class: "n" }, c.owed), el("span", { class: "t" }, "Still Owed")));
    $("tabs").hidden = false;
    $("tabs").replaceChildren(...TABS.map(([id, l]) => el("button", { type: "button", role: "tab", "aria-selected": String(id === tab),
      onclick: () => { tab = id; history.replaceState(null, "", "#" + id); draw(); } }, l)));
    $("panel").replaceChildren(...[].concat(VIEWS[tab]()));
  }

  MIAShell.start(async () => {
    page = await MIA.business(only);
    if (page.business) {  // one business's own (DEC-0153)
      $("hero-tagline").replaceChildren(page.business.name + " · ",
        el("a", { href: only === "none" ? "business.html" : "biz.html?id=" + encodeURIComponent(only) }, only === "none" ? "every business" : "its dashboard"),
        " · ", el("a", { href: "business.html" }, "all orders and quotes"));
    }
    if (!page.available) {
      $("panel").replaceChildren(el("p", { class: "empty" }, "Orders & Quotes isn't set up on this MIA."));
      return;
    }
    draw();
  });
})();
