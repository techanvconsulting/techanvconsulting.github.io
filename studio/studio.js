'use strict';
const $ = (selector) => document.querySelector(selector);
const canvas = $('canvas');
const viewport = $('.viewport');
const formats = { desktop: [3840, 2160], phone: [1440, 3200], square: [2400, 2400] };
const inks = {
  iris: ['#bf9aff', '#5031fb', '#ffabdf', '#0a061a'],
  ember: ['#ff693b', '#ca174a', '#ffda8b', '#150607'],
  lime: ['#c8fa56', '#049578', '#fffbad', '#071209'],
  frost: ['#f2f5ff', '#606f9c', '#86edff', '#090e18'],
};
const shapes = ['knot', 'bloom', 'tide'];
const controls = ['shape', 'ink', 'format'];
const motion = matchMedia('(prefers-reduced-motion: reduce)');
const params = new URLSearchParams(location.search);
const tau = 2 * Math.PI;
const { sin, cos } = Math;

// Work in the same coordinate space for the live preview and full-size download.
function draw(target, design, detail = 1) {
  const { shape, ink, twist, lines, frame } = design;
  const [primary, shadow, highlight, background] = inks[ink];
  const { width: w, height: h } = target;
  const ctx = target.getContext('2d', { alpha: false });
  const phase = (frame * tau) / 360;
  const bend = twist / 100;
  const scale = Math.min(w, h);
  const phone = w < h;
  ctx.save();
  ctx.translate(w / 2, h / 2);
  ctx.scale(scale, scale);
  if (phone) ctx.rotate(Math.PI / 2);
  const glow = ctx.createRadialGradient(0, 0, 0, 0, 0, 0.8);
  glow.addColorStop(0, shadow + '35');
  glow.addColorStop(1, background);
  ctx.fillStyle = background;
  ctx.fillRect(-2, -2, 4, 4);
  ctx.fillStyle = glow;
  ctx.fillRect(-2, -2, 4, 4);
  ctx.globalCompositeOperation = 'lighter';
  const pigment = ctx.createLinearGradient(-0.58, -0.18, 0.55, 0.22);
  pigment.addColorStop(0, shadow);
  pigment.addColorStop(0.28, primary);
  pigment.addColorStop(0.5, highlight);
  pigment.addColorStop(0.75, primary);
  pigment.addColorStop(1, shadow);
  ctx.strokeStyle = pigment;
  ctx.lineJoin = 'round';
  ctx.rotate(-0.15 + 0.14 * sin(phase));
  const spread = Math.max(w, h) / scale;
  const steps = Math.round((shape === 'tide' ? 300 : 480) * detail);
  for (let i = 0; i < lines; i++) {
    const t = i / (lines - 1),
      v = t - 0.5;
    ctx.globalAlpha = (0.2 + 0.45 * sin(Math.PI * t)) * (0.8 + 0.2 * cos(t * tau * 2 + phase));
    ctx.lineWidth = 0.00125 + v * v * 0.002;
    ctx.beginPath();
    for (let j = 0; j <= steps; j++) {
      const u = j / steps,
        a = tau * u;
      let x, y;
      if (shape === 'knot') {
        const angle = 2 * a + v * (0.45 + bend) + phase;
        const radius = 0.29 + 0.125 * cos(3 * a + phase * 2 + v * (2 + 4 * bend)) + 0.1 * v;
        x = radius * cos(angle) * (spread > 1.2 ? 1.35 : 0.94);
        y = radius * sin(angle) * 0.84 + 0.075 * sin(3 * a + phase + v * 3);
      } else if (shape === 'bloom') {
        const petals = cos(5 * a + phase + v * (1 + 4 * bend));
        const radius = 0.262 + 0.11 * petals + 0.13 * v + 0.027 * cos(9 * a - phase + v * 2);
        const angle = a + 0.12 * sin(a * 3 + phase) + phase;
        x = radius * cos(angle) * 0.97;
        y = radius * sin(angle) * 0.97;
      } else {
        x = (u - 0.5) * spread * 1.25;
        const wave = sin(5 * x + phase + v * (2 + 6 * bend));
        y = 0.19 * wave + 0.13 * cos(8 * x - phase + v * 3) + 0.4 * v + 0.05 * sin(13 * x + phase);
        x += 0.09 * cos(x * 4 + phase + v * 6);
      }
      if (j === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }
    if (shape !== 'tide') ctx.closePath();
    ctx.stroke();
  }
  ctx.restore();
}

let state,
  playing = false,
  request,
  lastTime,
  lastFrame = 0,
  slow = 0,
  interval = 42,
  quality = 1; // Lowered while playing if this device cannot keep up. A paused frame and the download are always full detail.
const moving = () => playing && quality < 1;
function read() {
  state = {};
  for (const key of controls) state[key] = $(`input[name=${key}]:checked`).value;
  for (const key of ['twist', 'lines', 'frame']) state[key] = Number($('#' + key).value);
}
function paint() {
  $('#degrees').textContent = state.frame + '°';
  $('#frame').value = state.frame;
  draw(canvas, state, moving() ? quality : 1);
}
function size(onlyIfChanged = false) {
  const [w, h] = formats[state.format];
  const ratio = Math.min(viewport.clientWidth / w, viewport.clientHeight / h);
  const full = Math.min(ratio * devicePixelRatio, 1600 / Math.max(w, h));
  const resolution = moving() ? full * quality : full;
  const width = Math.round(w * resolution);
  const height = Math.round(h * resolution);
  const same = canvas.width === width && canvas.height === height;
  if (canvas.width !== width) canvas.width = width;
  if (canvas.height !== height) canvas.height = height;
  canvas.style.width = w * ratio + 'px';
  canvas.style.height = h * ratio + 'px';
  if (!same || !onlyIfChanged) paint();
}
function refresh() {
  read();
  $('#twist-value').textContent = state.twist + '%';
  $('#lines-value').textContent = state.lines;
  $('#title').textContent = `0${1 + shapes.indexOf(state.shape)} / ${state.shape} · ${state.ink}`;
  $('#pixels').textContent = formats[state.format].join(' × ');
  $('#share-url').hidden = true;
  $('#notice').textContent = 'Rendered on this device. No uploads.';
  size();
}
function load(query) {
  for (const input of document.querySelectorAll('input[type=radio]')) {
    if (input.name === 'ink') input.parentElement.style.setProperty('--color', inks[input.value][0]);
    if (input.value === query.get(input.name)) input.checked = true;
  }
  for (const id of ['twist', 'lines', 'frame']) {
    const el = $('#' + id);
    const value = query.get(id);
    if (value !== null && /^\d{1,3}$/.test(value)) el.value = value;
  }
  refresh();
}
function tick(now) {
  // Time between frames includes painting on the graphics side, which a script timer cannot see.
  const gap = now - lastFrame;
  lastFrame = now;
  slow = gap < 1000 ? slow * 0.7 + gap * 0.3 : 0;
  if (slow > 38) {
    slow = 0;
    // Sharpness gives way first, but only to half. After that, draw fewer frames.
    if (quality > 0.5) {
      quality = Math.max(0.5, quality * 0.7);
      size(true);
    } else interval = Math.min(200, interval * 1.4);
  }
  if (now - lastTime >= interval) {
    state.frame = (state.frame + Math.min(4, Math.round((now - lastTime) / 50))) % 360;
    lastTime = now;
    paint();
  }
  request = requestAnimationFrame(tick);
}
function play(on) {
  playing = on;
  cancelAnimationFrame(request);
  if (!on && quality < 1) size(true);
  if (on && !document.hidden) {
    lastTime = lastFrame = performance.now();
    slow = 0;
    request = requestAnimationFrame(tick);
  }
  $('#play').textContent = playing ? 'Pause' : 'Play';
}
load(params);
new ResizeObserver(() => size(true)).observe(viewport);
play(!motion.matches && !params.has('frame'));
$('#play').onclick = () => play(!playing);
motion.addEventListener('change', () => play(false));
document.addEventListener('visibilitychange', () => play(playing));
$('.editor').oninput = (event) => {
  if (event.target.type === 'range' || event.target.type === 'radio') refresh();
};
$('#frame').oninput = () => {
  play(false);
  refresh();
};
let start;
canvas.onpointerdown = (e) => {
  if (!e.isPrimary) return;
  play(false);
  start = { x: e.clientX, frame: state.frame };
  canvas.setPointerCapture(e.pointerId);
};
canvas.onpointermove = (e) => {
  if (!start || !canvas.hasPointerCapture(e.pointerId)) return;
  const delta = Math.round(((e.clientX - start.x) * 360) / canvas.clientWidth);
  state.frame = (((start.frame + delta) % 360) + 360) % 360;
  paint();
};
canvas.onlostpointercapture = () => {
  start = null;
};
const random = (list) => list[Math.floor(Math.random() * list.length)];
$('#shuffle').onclick = () =>
  load(
    new URLSearchParams({
      shape: random(shapes),
      ink: random(Object.keys(inks)),
      twist: Math.floor(Math.random() * 101),
      lines: Math.floor(Math.random() * 105) + 40,
      frame: Math.floor(Math.random() * 360),
    }),
  );
$('#reset').onclick = () => {
  for (const input of document.querySelectorAll('input')) {
    if (input.type === 'radio') input.checked = input.defaultChecked;
    if (input.type === 'range') input.value = input.defaultValue;
  }
  refresh();
  play(!motion.matches);
};
$('#copy').onclick = async () => {
  play(false);
  const url = new URL('?' + new URLSearchParams(state), location.href).href;
  history.replaceState(null, '', url);
  try {
    await navigator.clipboard.writeText(url);
    $('#notice').textContent = 'Design link copied.';
    $('#copy').textContent = 'Copied ✓';
    setTimeout(() => ($('#copy').textContent = 'Copy design link ↗'), 1800);
  } catch {
    const field = $('#share-url');
    field.hidden = false;
    field.value = url;
    field.select();
    $('#notice').textContent = 'Copy the selected link to share your frame.';
  }
};
$('#save').onclick = () => {
  play(false);
  const file = document.createElement('canvas');
  [file.width, file.height] = formats[state.format];
  const name = `techanv-${state.shape}-${state.ink}-${state.format}.png`;
  $('#save').disabled = true;
  $('#notice').textContent = 'Rendering your wallpaper…';
  draw(file, state);
  file.toBlob((blob) => {
    $('#save').disabled = false;
    if (!blob) {
      $('#notice').textContent = 'Could not export. Try the square format.';
      return;
    }
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob);
    link.download = name;
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 30000);
    $('#notice').textContent = `PNG ready · ${file.width} × ${file.height}`;
  }, 'image/png');
};
