export function describeServiceHours(interval, used) {
  const remaining = interval - used;
  const hours = new Intl.NumberFormat(undefined, { maximumSignificantDigits: 10 });
  if (remaining < 0) return `${hours.format(-remaining)} operating hours past the service interval.`;
  if (remaining === 0) return "Service interval reached.";
  return `${hours.format(remaining)} operating hours until service.`;
}

const form = globalThis.document?.querySelector("#part-life");
if (form) {
  const replacement = form.querySelector("#replacement");
  const replacementFields = replacement.querySelector("fieldset");
  const result = form.querySelector("#part-life-result");
  const estimateButton = form.querySelector("#estimate-part-life");

  const syncReplacement = () => {
    replacementFields.disabled = !replacement.open;
    result.replaceChildren();
  };

  replacement.addEventListener("toggle", syncReplacement);
  syncReplacement();
  estimateButton.type = "submit";
  estimateButton.disabled = false;
  form.addEventListener("input", () => result.replaceChildren());
  form.addEventListener("submit", event => {
    event.preventDefault();
    const data = new FormData(form);
    const device = data.get("device").trim();
    const displayPart = (prefix, fallback) => {
      const part = document.createElement("p");
      const name = data.get(`${prefix}Name`).trim() || fallback;
      const interval = Number(data.get(`${prefix}Interval`));
      const used = Number(data.get(`${prefix}Used`));
      part.textContent = `${name}${device ? ` (${device})` : ""}: ${describeServiceHours(interval, used)}`;
      result.append(part);
      return { name, remaining: Math.max(0, interval - used) };
    };
    result.replaceChildren();
    const installed = displayPart("installed", "Installed part");
    if (replacement.open) {
      const candidate = displayPart("replacement", "Replacement part");
      const difference = candidate.remaining - installed.remaining;
      const ranking = document.createElement("p");
      const hours = new Intl.NumberFormat(undefined, { maximumSignificantDigits: 10 });
      ranking.textContent = difference === 0
        ? "Both have the same estimated hours remaining."
        : `${difference > 0 ? candidate.name : installed.name} has ${hours.format(Math.abs(difference))} more estimated operating hours until service.`;
      result.append(ranking);
    }
  });
}
