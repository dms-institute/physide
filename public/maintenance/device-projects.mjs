export function openDeviceProjects(storage) {
  const key = "physide.maintenance.projects.v1";
  const read = () => JSON.parse(storage.getItem(key) ?? "[]");
  const write = projects => storage.setItem(key, JSON.stringify(projects));

  function create(name, kind) {
    const project = {
      id: globalThis.crypto.randomUUID(), name: required(name), kind,
      configuration: {}, parts: [], history: [],
    };
    write([...read(), project]);
    return project.id;
  }

  function update(id, change) {
    const projects = read();
    const project = projects.find(item => item.id === id);
    if (!project) throw new Error("Choose an existing project.");
    change(project);
    write(projects);
  }

  return { read, create, update };
}

export function required(value) {
  const trimmed = value?.trim();
  if (!trimmed) throw new Error("Fill in all required fields.");
  return trimmed;
}

export function addPart(project, input) {
  const { role, unit, basis, compatible, compatibility } = input;
  const slot = required(input.slot).toLowerCase();
  const installed = project.parts.find(part => part.slot === slot && part.role === "installed");
  if (role === "installed" && installed) throw new Error("Use the replacement workflow for an occupied slot.");
  if (role === "candidate" && !installed) throw new Error("Record the installed part for this slot first.");
  if (role === "candidate" && installed.unit !== unit) throw new Error("Use the same service unit as the installed part.");
  const interval = Number(input.interval);
  const used = Number(input.used);
  if (!Number.isFinite(interval) || interval <= 0 || !Number.isFinite(used) || used < 0) {
    throw new Error("Enter a positive service interval and nonnegative usage.");
  }
  const part = {
    id: globalThis.crypto.randomUUID(), name: required(input.name), slot, role,
    unit, interval, used, basis, source: required(input.source),
    compatible: compatible && Boolean(compatibility?.trim()), compatibility,
  };
  project.parts.push(part);
  addEvent(project, role === "installed" ? "Baseline installed part" : "Proposed replacement", part.name, part.id);
}

export const remainingLife = part => Math.max(0, part.interval - part.used);

export function rankedCandidates(project, installed) {
  return project.parts.filter(part => part.role === "candidate" && part.slot === installed.slot &&
    part.unit === installed.unit && part.compatible)
    .sort((first, second) => remainingLife(second) - remainingLife(first));
}

export function addEvent(project, kind, notes, partId = null, outcome = null) {
  project.history.push({ date: new Date().toISOString(), kind, notes: required(notes), partId, outcome });
}

export function recordUsage(project, id, amount) {
  const part = project.parts.find(item => item.id === id && item.role === "installed");
  const usage = Number(amount);
  if (!part || !Number.isFinite(usage) || usage <= 0 || !Number.isFinite(part.used + usage)) {
    throw new Error("Choose an installed part and enter positive usage.");
  }
  part.used += usage;
  addEvent(project, "Part usage", `+${usage} ${part.unit} · ${part.used} ${part.unit} total`, id);
}

export function recordTest(project, id, outcome, notes) {
  const candidate = project.parts.find(part => part.id === id && part.role === "candidate");
  if (!candidate) throw new Error("Choose a replacement candidate.");
  addEvent(project, "Replacement test", notes, id, outcome);
}

export function installable(project, candidate) {
  const lastTest = project.history.findLast(event => event.kind === "Replacement test" && event.partId === candidate.id);
  return candidate.role === "candidate" && candidate.compatible && lastTest?.outcome === "pass";
}

export function installPart(project, id, confirmed) {
  const candidate = project.parts.find(part => part.id === id);
  if (!confirmed || !candidate || !installable(project, candidate)) {
    throw new Error("Choose a compatible candidate with a passing test and confirm installation.");
  }
  const previous = project.parts.find(part => part.slot === candidate.slot && part.role === "installed");
  if (!previous) throw new Error("No installed part was found for this slot.");
  previous.role = "retired";
  candidate.role = "installed";
  addEvent(project, "Part removed", previous.name, previous.id);
  addEvent(project, "Replacement installed", candidate.name, candidate.id);
}
