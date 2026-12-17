import { plotSpectrum } from "./spectrogram.mjs";

const form = document.querySelector("#device-audio");
const start = document.querySelector("#start-audio");
const stop = document.querySelector("#stop-audio");
const baseline = document.querySelector("#audio-baseline");
const comparison = document.querySelector("#audio-comparison");
const plots = document.querySelector("#audio-plots");
const status = document.querySelector("#audio-status");
let projectId;
let records = [];
let recording;
let recorder;
let timer;
let database;
let plotUrls = [];
let plotVersion = 0;

function storage() {
  database ??= new Promise((resolve, reject) => {
    const request = indexedDB.open("physide-maintenance-audio", 1);
    request.onupgradeneeded = () => {
      const store = request.result.createObjectStore("recordings", { keyPath: "id" });
      store.createIndex("project", "project");
    };
    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error);
  });
  return database;
}

async function access(mode, operation) {
  const db = await storage();
  return new Promise((resolve, reject) => {
    const transaction = db.transaction("recordings", mode);
    const request = operation(transaction.objectStore("recordings"));
    transaction.oncomplete = () => resolve(request.result);
    transaction.onabort = () => reject(transaction.error);
  });
}

function clearPlots() {
  plotVersion++;
  plots.replaceChildren();
  plotUrls.forEach(url => URL.revokeObjectURL(url));
  plotUrls = [];
}

async function refresh(id) {
  try {
    const saved = await access("readonly", store => store.index("project").getAll(id));
    if (id !== projectId) return;
    records = saved.sort((first, second) => first.date.localeCompare(second.date));
    for (const select of [baseline, comparison]) {
      const current = select.value;
      select.replaceChildren(new Option("Choose a recording", ""),
        ...records.map(item => new Option(`${item.label} · ${new Date(item.date).toLocaleString()}`, item.id)));
      if (records.some(item => item.id === current)) select.value = current;
    }
  } catch (error) {
    if (id === projectId) status.textContent = `Could not read local recordings. ${error.message}`;
  }
}

export function selectAudioProject(id) {
  if (projectId === id) return;
  projectId = id;
  if (recorder?.state === "recording") recorder.stop();
  recording = null;
  records = [];
  form.reset();
  status.textContent = "";
  clearPlots();
  for (const select of [baseline, comparison]) select.replaceChildren();
  if (id) refresh(id);
}

start.addEventListener("click", async () => {
  const id = projectId;
  start.disabled = true;
  let stream;
  try {
    stream = await navigator.mediaDevices.getUserMedia({
      audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false },
    });
    if (id !== projectId) {
      stream.getTracks().forEach(track => track.stop());
      start.disabled = false;
      return;
    }
    const chunks = [];
    recorder = new MediaRecorder(stream);
    recorder.ondataavailable = event => chunks.push(event.data);
    recorder.onstop = () => {
      clearTimeout(timer);
      stream.getTracks().forEach(track => track.stop());
      start.disabled = false;
      stop.disabled = true;
      if (id === projectId) {
        recording = new Blob(chunks, { type: recorder.mimeType });
        status.textContent = "Microphone recording ready to attach.";
      }
    };
    recorder.start();
    stop.disabled = false;
    status.textContent = "Recording microphone…";
    timer = setTimeout(() => { if (recorder.state === "recording") recorder.stop(); }, 59000);
  } catch (error) {
    stream?.getTracks().forEach(track => track.stop());
    start.disabled = false;
    status.textContent = `Microphone unavailable. You can attach a file. ${error.message}`;
  }
});
stop.addEventListener("click", () => { if (recorder?.state === "recording") recorder.stop(); });

form.addEventListener("submit", async event => {
  event.preventDefault();
  const id = projectId;
  const fields = new FormData(form);
  const file = fields.get("audio");
  const blob = file?.size ? file : recording;
  const button = form.querySelector('[type="submit"]');
  let audio;
  button.disabled = true;
  try {
    if (!id || !blob?.size || blob.size > 20_000_000) throw new Error("Choose or record audio up to 20 MB.");
    audio = new AudioContext();
    const decoded = await audio.decodeAudioData(await blob.arrayBuffer());
    if (decoded.duration > 60) throw new Error("Use a recording no longer than 60 seconds.");
    if (id !== projectId) return;
    await access("readwrite", store => store.add({
      id: crypto.randomUUID(), project: id, date: new Date().toISOString(), blob,
      ...Object.fromEntries(["label", "rpm", "temperature", "load", "position"].map(key => [key, fields.get(key)])),
    }));
    if (id !== projectId) return;
    form.reset();
    recording = null;
    status.textContent = "Recording attached to this local project.";
    await refresh(id);
  } catch (error) {
    if (id === projectId) status.textContent = error.message;
  } finally {
    if (audio) await audio.close();
    button.disabled = false;
  }
});

document.querySelector("#compare-audio").addEventListener("click", async () => {
  clearPlots();
  const version = plotVersion;
  const recordA = records.find(item => item.id === baseline.value);
  const recordB = records.find(item => item.id === comparison.value);
  const chosen = [recordA, recordB].filter(Boolean);
  if (!chosen.length) {
    status.textContent = "Choose at least one recording.";
    return;
  }
  let audio;
  try {
    audio = new AudioContext({ sampleRate: 48000 });
    const decoded = await Promise.all(chosen.map(async item => audio.decodeAudioData(await item.blob.arrayBuffer())));
    if (version !== plotVersion) return;
    const seconds = Math.max(...decoded.map(item => item.duration));
    for (const [index, item] of chosen.entries()) {
      const title = document.createElement("h4");
      title.textContent = item.label;
      const metadata = document.createElement("p");
      metadata.textContent = `RPM: ${item.rpm || "not recorded"} · Temperature: ${item.temperature ? item.temperature + " °C" : "not recorded"} · Load: ${item.load || "not recorded"} · Mic: ${item.position}`;
      const player = document.createElement("audio");
      player.controls = true;
      player.src = URL.createObjectURL(item.blob);
      plotUrls.push(player.src);
      const canvas = document.createElement("canvas");
      canvas.style.maxWidth = "100%";
      canvas.setAttribute("role", "img");
      canvas.setAttribute("aria-label", `Frequency over time for ${item.label}`);
      plotSpectrum(canvas, decoded[index], seconds);
      plots.append(title, metadata, player, canvas);
    }
    status.textContent = "Shared time, frequency and −90 to 0 dBFS color scales. Brighter bands indicate stronger recorded sound. Compare matching conditions; the plots do not diagnose faults.";
  } catch (error) {
    if (version === plotVersion) status.textContent = error.message;
  } finally {
    if (audio) await audio.close();
  }
});
