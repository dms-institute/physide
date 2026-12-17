// Hann window and radix-2 FFT. Return channel-averaged spectral magnitude in dBFS.
export function spectrum(audio, offset, size = 2048) {
  const real = new Float64Array(size);
  const imag = new Float64Array(size);
  for (let channel = 0; channel < audio.numberOfChannels; channel++) {
    const samples = audio.getChannelData(channel);
    for (let i = 0; i < size; i++) {
      real[i] += (samples[offset + i] ?? 0) / audio.numberOfChannels;
    }
  }
  for (let i = 0; i < size; i++) real[i] *= 0.5 - 0.5 * Math.cos(2 * Math.PI * i / size);
  for (let i = 0, reversed = 0; i < size; i++) {
    if (i < reversed) [real[i], real[reversed]] = [real[reversed], real[i]];
    let bit = size >> 1;
    while (bit && (reversed & bit)) {
      reversed ^= bit;
      bit >>= 1;
    }
    reversed ^= bit;
  }
  for (let span = 2; span <= size; span *= 2) {
    for (let k = 0; k < span / 2; k++) {
      const angle = -2 * Math.PI * k / span;
      const cos = Math.cos(angle);
      const sin = Math.sin(angle);
      for (let a = k; a < size; a += span) {
        const b = a + span / 2;
        const x = real[b] * cos - imag[b] * sin;
        const y = real[b] * sin + imag[b] * cos;
        real[b] = real[a] - x;
        imag[b] = imag[a] - y;
        real[a] += x;
        imag[a] += y;
      }
    }
  }
  return real.slice(0, size / 2).map((value, i) => {
    const scale = i === 0 ? 2 : 4;
    return 20 * Math.log10(Math.max(1e-6, scale * Math.hypot(value, imag[i]) / size));
  });
}

export function plotSpectrum(canvas, audio, seconds) {
  const context = canvas.getContext("2d");
  const width = 480;
  const height = 256;
  canvas.width = width + 65;
  canvas.height = height + 44;
  const pixels = context.createImageData(width, height);
  for (let x = 0; x < width; x++) {
    const time = x * seconds / width;
    const bins = time < audio.duration ? spectrum(audio, Math.round(time * audio.sampleRate)) : null;
    for (let y = 0; y < height; y++) {
      const bin = Math.floor((height - 1 - y) * 1024 / height);
      const db = bins ? Math.max(...bins.subarray(bin, bin + 4)) : -90;
      const intensity = Math.min(1, Math.max(0, (db + 90) / 90));
      pixels.data.set([255 * intensity, 210 * intensity ** 2, 125 * intensity, 255], (y * width + x) * 4);
    }
  }
  context.putImageData(pixels, 59, 5);
  context.fillStyle = "#6c7585";
  context.font = "12px system-ui";
  for (let i = 0; i <= 4; i++) {
    context.fillText(`${(i * audio.sampleRate / 8000).toFixed(1)} kHz`, 0, 261 - i * 63);
    context.fillText(`${(i * seconds / 4).toFixed(1)} s`, 52 + i * 115, 279);
  }
}
