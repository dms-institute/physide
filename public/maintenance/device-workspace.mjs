import { selectAudioProject } from "./maintenance-audio.mjs";
import {
  addEvent, addPart, installable, installPart, openDeviceProjects,
  rankedCandidates, recordTest, recordUsage, remainingLife,
} from "./device-projects.mjs";

const list = document.querySelector("#device-list");
const status = document.querySelector("#device-status");
const details = document.querySelector("#device-details");
const configuration = document.querySelector("#device-configuration");
const usage = document.querySelector("#device-usage");
const test = document.querySelector("#device-test");
const install = document.querySelector("#device-install");
const create = document.querySelector("#new-device");
const projects = openDeviceProjects({
  getItem: key => localStorage.getItem(key),
  setItem: (key, value) => localStorage.setItem(key, value),
});
let selected = "";
if (new URLSearchParams(location.search).get("type") === "vehicle") create.elements.kind.value = "vehicle";

function option(value, label) {
  return new Option(label, value);
}

function line(parent, label) {
  const item = document.createElement("li");
  item.textContent = label;
  parent.append(item);
}

function describe(part) {
  const format = new Intl.NumberFormat(undefined, { maximumSignificantDigits: 10 });
  return `${part.name} · ${format.format(remainingLife(part))} ${part.unit} remaining · ${part.interval} ${part.unit} from ${part.basis}, less ${part.used} recorded · ${part.source}`;
}

function render() {
  const all = projects.read();
  list.replaceChildren(option("", "Choose a project"), ...all.map(project => option(project.id, project.name)));
  list.value = selected;
  const project = all.find(item => item.id === selected);
  details.hidden = !project;
  selectAudioProject(project?.id);
  if (!project) return;
  document.querySelector("#selected-device").textContent = `${project.name} (${project.kind}) · ${project.id}`;
  configuration.elements.configuration.value = JSON.stringify(project.configuration, null, 2);
  const installedParts = project.parts.filter(part => part.role === "installed");
  usage.elements.part.replaceChildren(...installedParts.map(part => option(part.id, `${part.name} (${part.unit})`)));
  const candidates = project.parts.filter(part => part.role === "candidate");
  test.elements.candidate.replaceChildren(...candidates.map(part => option(part.id, part.name)));
  install.elements.candidate.replaceChildren(...candidates.filter(part => installable(project, part)).map(part => option(part.id, part.name)));
  install.elements.confirm.checked = false;
  const ranking = document.querySelector("#device-ranking");
  ranking.replaceChildren();
  for (const installed of installedParts) {
    const heading = document.createElement("p");
    heading.textContent = `${installed.slot} · Installed: ${describe(installed)}`;
    ranking.append(heading);
    const ranked = document.createElement("ol");
    for (const part of rankedCandidates(project, installed)) {
      line(ranked, `${describe(part)} · Compatibility: ${part.compatibility}`);
    }
    ranking.append(ranked);
    const excluded = document.createElement("ul");
    for (const part of candidates.filter(part => part.slot === installed.slot && !part.compatible)) {
      line(excluded, `${part.name} · Compatibility verification required`);
    }
    ranking.append(excluded);
  }
  const history = document.querySelector("#device-history");
  history.replaceChildren();
  for (const part of project.parts.filter(item => item.role === "retired")) {
    line(history, `Retired · ${part.slot} · ${describe(part)}`);
  }
  for (const event of [...project.history].reverse()) {
    const part = project.parts.find(item => item.id === event.partId);
    const context = part ? ` · ${part.slot} / ${part.name}` : "";
    const outcome = event.outcome ? ` (${event.outcome})` : "";
    line(history, `${new Date(event.date).toLocaleString()} · ${event.kind}${outcome}${context} · ${event.notes}`);
  }
}

async function run(action, message) {
  try {
    await action();
    render();
    status.textContent = message;
  } catch (error) {
    status.textContent = error.message;
  }
}

function writeProject(action) {
  return navigator.locks.request("physide.maintenance.projects.v1", action);
}

function bind(form, change, reset = false) {
  form.addEventListener("submit", event => {
    event.preventDefault();
    const fields = Object.fromEntries(new FormData(form));
    const id = selected;
    run(() => writeProject(() => {
      projects.update(id, project => change(project, fields));
      if (reset) form.reset();
    }), "Saved locally.");
  });
}

create.addEventListener("submit", event => {
  event.preventDefault();
  const { name, kind } = Object.fromEntries(new FormData(create));
  run(() => writeProject(() => {
    selected = projects.create(name, kind);
    create.elements.name.value = "";
  }), "Local project created.");
});
list.addEventListener("change", () => run(() => { selected = list.value; }, "Project selection updated."));
bind(configuration, (project, fields) => {
  const value = JSON.parse(fields.configuration);
  if (!value || Array.isArray(value) || typeof value !== "object") throw new Error("Enter a JSON object.");
  project.configuration = value;
});
bind(document.querySelector("#device-event"), (project, fields) => addEvent(project, fields.kind, fields.notes));
bind(usage, (project, fields) => recordUsage(project, fields.part, fields.amount));
bind(document.querySelector("#device-part"), addPart, true);
bind(test, (project, fields) => recordTest(project, fields.candidate, fields.outcome, fields.notes), true);
bind(install, (project, fields) => installPart(project, fields.candidate, fields.confirm === "on"));
bind(document.querySelector("#device-leak"), (project, fields) => {
  const after = fields.after === "" ? "not recorded" : `${fields.after} ${fields.unit}`;
  addEvent(project, "Ultrasonic leak check",
    `${fields.location} · ${fields.probe} · Before: ${fields.before} ${fields.unit} · After: ${after} · ${fields.conditions}`);
}, true);
run(() => {}, "");
