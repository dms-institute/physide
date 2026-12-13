const $ = (id) => document.getElementById(id);
const form = $("request"),
  fields = form.elements;
const usd = (cents) => "$" + (cents / 100).toFixed(2);
const titles = {
  tray: "Open tray",
  organizer: "Divided organizer",
  spacer: "Round spacer",
  custom: "Custom part",
};
let token = location.hash.slice(1),
  revision = 0,
  timer,
  modelUrl;
if (location.search && !token) {
  token = sessionStorage.getItem("make-return") || "";
  history.replaceState(null, "", "/make/" + (token ? "#" + token : ""));
}
function problem(message) {
  $("error").textContent = message;
  if (message) $("error").scrollIntoView({ block: "nearest" });
}
async function api(route, body) {
  const headers = { "X-Make": "1" };
  if (token) headers.Authorization = "Bearer " + token;
  const response = await fetch("/api/make/" + route, {
    method: body ? "POST" : "GET",
    body,
    headers,
    cache: "no-store",
  });
  if (!response.ok) {
    const err = await response.json().catch(() => ({}));
    throw Error(err.error || "The shop is offline. Try again later.");
  }
  return route === "download" ? response.blob() : response.json();
}
function display({ spec, pricing: p, model, state }) {
  $("part").textContent = titles[spec.kind];
  $("viewer").hidden = $("hint").hidden = !model;
  $("empty").hidden = !!model;
  if (modelUrl) URL.revokeObjectURL(modelUrl);
  if (model) {
    const bytes = Uint8Array.from(atob(model), (c) => c.charCodeAt(0));
    modelUrl = URL.createObjectURL(
      new Blob([bytes], { type: "model/gltf-binary" }),
    );
    $("viewer").src = modelUrl;
  } else
    $("empty").textContent =
      "Send a sketch or description with dimensions. The shop will review it and add a model here if we can make it.";
  const final = state && !["review", "declined"].includes(state);
  $("priceLabel").textContent = final ? "Total" : "Estimate";
  $("price").textContent = p.cents ? usd(p.cents) : "By quote";
  $("size").textContent = p.size ? p.size.join(" × ") + " mm" : "Pending";
  $("details").textContent =
    p.option === "file"
      ? "Digital STL package · Print it yourself"
      : p.grams
        ? p.grams +
          " g " +
          p.material +
          " · " +
          p.minutes +
          " min · Includes " +
          usd(p.shipping) +
          " US shipping" +
          (final ? "" : " · Estimated before slicing")
        : p.material + " · Printed and shipped";
}
function configure() {
  const kind = fields.kind.value,
    spacer = kind === "spacer",
    custom = kind === "custom";
  $("dims").hidden = $("dims").disabled = custom;
  $("cells").hidden = fields.cells.disabled = kind !== "organizer";
  $("axisX").textContent = spacer ? "Outer Ø" : "Width";
  $("axisY").textContent = spacer ? "Hole Ø" : "Depth";
  $("wall").textContent = spacer
    ? "Allow at least 2 mm of material around the hole."
    : "Outside dimensions. Walls, dividers and base are 2 mm thick.";
  fields.brief.required = custom;
}
function update() {
  configure();
  const id = ++revision;
  clearTimeout(timer);
  $("submit").disabled = true;
  $("viewer").hidden = $("hint").hidden = true;
  $("empty").hidden = false;
  $("empty").textContent = "Updating…";
  $("price").textContent = $("size").textContent = "—";
  $("details").textContent = "";
  timer = setTimeout(async () => {
    const data = new FormData(form);
    for (const key of ["email", "photo", "brief"]) data.delete(key);
    try {
      const value = await api("preview", data);
      if (id !== revision) return;
      display(value);
      $("submit").disabled = false;
    } catch (e) {
      if (id === revision) $("empty").textContent = e.message;
    }
  }, 240);
}
form.oninput = (e) => {
  if (!["brief", "email", "photo"].includes(e.target.name)) update();
};
$("parse").onclick = () => {
  const s = fields.brief.value.toLowerCase();
  const match = s.match(
    /(\d+(?:\.\d+)?)\s*[x×]\s*(\d+(?:\.\d+)?)\s*[x×]\s*(\d+(?:\.\d+)?)\s*(mm|cm|inches|inch|in|")?/,
  );
  const cells = s.match(/(\d+)\s*(?:compartments|cells|sections)/);
  const kind = /spacer/.test(s)
    ? "spacer"
    : cells || /organi[sz]er/.test(s)
      ? "organizer"
      : /tray/.test(s)
        ? "tray"
        : "custom";
  fields.kind.value = kind;
  if (match && kind !== "custom") {
    const multiplier =
      match[4] === "cm" ? 10 : match[4] && match[4] !== "mm" ? 25.4 : 1;
    ["x", "y", "z"].forEach(
      (name, i) =>
        (fields[name].value =
          Math.round(Number(match[i + 1]) * multiplier * 10) / 10),
    );
    if (cells) fields.cells.value = cells[1];
    $("parsed").textContent =
      "Check the fields below. Other instructions go to the shop for review.";
  } else
    $("parsed").textContent =
      kind === "custom"
        ? "Custom request selected. Include dimensions in your description."
        : "Enter three measurements below or use 150 × 90 × 30 mm.";
  update();
};
async function run(button, task) {
  problem("");
  button.disabled = true;
  try {
    await task();
  } catch (e) {
    problem(e.message);
  } finally {
    button.disabled = false;
  }
}
form.onsubmit = (e) => {
  e.preventDefault();
  run($("submit"), async () => {
    if (fields.photo.files[0]?.size >= 5e6)
      throw Error("Use an image under 5 MB.");
    const result = await api("orders", new FormData(form));
    token = result.token;
    history.replaceState(null, "", "/make/#" + token);
    form.reset();
    window.scrollTo(0, 0);
    await loadOrder();
  });
};
const states = {
  review: "Waiting for shop review",
  approved: "Ready for checkout",
  declined: "Unable to make this part",
  paid: "Paid · In the print queue",
  printing: "Printing",
  shipped: "Shipped",
  delivered: "Your files are ready",
};
async function loadOrder() {
  form.hidden = true;
  $("order").hidden = false;
  $("title").textContent = "Your request";
  $("intro").textContent = "Refresh this page to see updates from the shop.";
  const data = await api("order");
  display(data);
  $("title").textContent = "Request #" + data.id;
  $("state").textContent = states[data.state];
  $("note").textContent = data.note;
  $("notice").textContent =
    data.state === "approved" && !data.checkout ? "Checkout is offline." : "";
  $("pay").hidden = data.state !== "approved" || !data.checkout;
  $("download").hidden = !["paid", "printing", "shipped", "delivered"].includes(
    data.state,
  );
  $("review").hidden = !["shipped", "delivered"].includes(data.state);
  $("review").elements.feedback.value = data.feedback;
}
$("refresh").onclick = () => run($("refresh"), loadOrder);
$("copy").onclick = () =>
  run($("copy"), async () => {
    await navigator.clipboard.writeText(location.href);
    $("notice").textContent = "Private link copied.";
  });
$("pay").onclick = () =>
  run($("pay"), async () => {
    sessionStorage.setItem("make-return", token);
    const result = await api("checkout", new FormData());
    if (result.url) location.assign(result.url);
    else await loadOrder();
  });
$("download").onclick = () =>
  run($("download"), async () => {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(await api("download"));
    a.download = "physide-make.zip";
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 10000);
  });
$("review").onsubmit = (e) => {
  e.preventDefault();
  run(e.submitter, async () => {
    await api("feedback", new FormData($("review")));
    $("notice").textContent = "Feedback saved. Thank you.";
  });
};
window.addEventListener("hashchange", () => location.reload());
if (token) run($("refresh"), loadOrder);
else update();
if (!token)
  api("features")
    .then((f) => {
      $("smart").hidden = !f.assist;
    })
    .catch(() => {});
$("assist").onclick = () =>
  run($("assist"), async () => {
    const data = new FormData();
    data.set("brief", fields.brief.value);
    if (fields.photo.files[0]) data.set("photo", fields.photo.files[0]);
    const spec = await api("assist", data);
    if (token) return;
    fields.kind.value = spec.kind;
    for (const key of ["x", "y", "z", "cells"])
      if (spec[key] != null) fields[key].value = spec[key];
    $("parsed").textContent =
      spec.kind === "custom"
        ? "This shape needs shop review. Include measurements in your brief."
        : "AI draft. Confirm each measurement against your original.";
    update();
    $("parsed").scrollIntoView({ block: "center" });
  });
