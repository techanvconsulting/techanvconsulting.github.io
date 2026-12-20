'use strict';
const $ = (selector) => document.querySelector(selector);
const all = (selector) => document.querySelectorAll(selector);
const root = document.documentElement;
const body = document.body;
const compact = matchMedia('(max-width: 800px), (max-height: 539px)');
const reduced = matchMedia('(prefers-reduced-motion: reduce)');
const masthead = $('.masthead');
const guides = $('.guides');
const actions = $('.actions');
const intro = $('.intro');
const hero = $('.hero');
const night = $('.night');
const day = $('.day');
const finale = $('.finale');
const scene = $('.scene');
const invitation = $('.invitation');
const clamp = (x) => Math.min(1, Math.max(0, x));
const range = (x, start, end) => clamp((x - start) / (end - start));
const smooth = (t) => t * t * (3 - 2 * t);
const layers = [...all('.poster, .story img, .detail img, #services img')].map((element) => {
  if (element.tagName === 'IMG') {
    const frame = document.createElement('div');
    frame.className = 'photo';
    element.replaceWith(frame);
    frame.append(element);
    element = frame;
  }
  return { element };
});
let bar, height, lift, nightTop, dayTop, finaleTop, duration, screenHeight;
let wheel;
function setupMotion() {
  wheel?.destroy();
  wheel = null;
  if (!reduced.matches && !compact.matches && window.Lenis) {
    wheel = new Lenis({ autoRaf: true, lerp: 0.205, prevent: (el) => el.tagName === 'DIALOG' });
  }
  measure();
}
function measure() {
  day.style.transform = '';
  height = hero.offsetHeight;
  screenHeight = scene.offsetHeight;
  bar = parseFloat(getComputedStyle(root).scrollPaddingTop);
  lift = intro.offsetHeight + innerWidth * 0.016;
  nightTop = night.offsetTop;
  dayTop = day.offsetTop;
  finaleTop = finale.offsetTop;
  duration = finale.offsetHeight - screenHeight;
  for (const layer of layers) {
    const r = layer.element.getBoundingClientRect();
    layer.top = r.top + scrollY;
    layer.height = r.height;
  }
  updateSpread();
}
// First hold the film against the bottom edge, then let it scroll behind the masthead.
function updateSpread() {
  const y = Math.max(0, scrollY);
  const mobile = compact.matches;
  const still = reduced.matches;
  const t = y / height;
  const grow = still ? 0 : range(t, 0, 0.535);
  const release = still ? Number(t > 0.5) : range(t, 0.535, 0.86);
  const shade = still ? release : smooth(range(t, 0.29, 0.6));
  const daylight = range(y, dayTop - screenHeight, dayTop - bar);
  const ending = duration ? clamp((y - finaleTop) / duration) : 1;
  const atEnd = duration ? ending > 0.76 : y >= finaleTop - bar;
  body.classList.toggle('light', daylight >= 0.999 && !atEnd);
  body.classList.toggle(
    'dark',
    atEnd || (daylight < 0.999 && (mobile ? y >= nightTop - bar - 1 : shade > 0.48)),
  );
  body.classList.toggle('closing', atEnd);
  if (!mobile) {
    const side = 55.45 - 23.45 * grow - 3 * release;
    const seam = height * (0.598 - 0.203 * grow) * (1 - release) + bar * release;
    const gray = Math.round(206 - 187 * shade);
    body.style.backgroundColor = `rgb(${gray},${gray},${gray})`;
    body.style.setProperty('--x', `${side}%`);
    body.style.setProperty('--y', `${seam}px`);
    hero.style.setProperty('--film', `${height * (0.402 + 0.203 * grow)}px`);
    hero.style.setProperty('--fade', still ? 1 : 1 - range(t, 0, 0.3125));
    actions.style.setProperty('--lift', `${lift * (1 - smooth(range(t, 0.27, 0.65)))}px`);
    guides.style.opacity = 1 - daylight;
    day.style.transform = still || daylight >= 1 ? '' : `scale(${0.5 + 0.5 * smooth(daylight)})`;
  } else {
    body.style.backgroundColor = '';
    day.style.transform = '';
  }
  const zoom = still ? 0 : mobile ? range(t, 0.16, 0.54) : grow;
  hero.style.setProperty('--zoom', zoom);
  hero.style.setProperty('--wipe', smooth(range(zoom, 0.46, 0.95)));
  for (const { element, top, height: size } of layers) {
    const p = (y + innerHeight - top) / (innerHeight + size);
    if (p >= 0 && p <= 1) element.style.setProperty('--depth', still ? 0 : p - 0.5);
  }
  renderFinale(ending);
}
let pending = false;
addEventListener(
  'scroll',
  () => {
    if (pending) return;
    pending = true;
    requestAnimationFrame(() => {
      pending = false;
      updateSpread();
    });
  },
  { passive: true },
);
new ResizeObserver(measure).observe(body);
addEventListener('resize', measure);
document.fonts.ready.then(measure);
compact.addEventListener('change', setupMotion);
reduced.addEventListener('change', setupMotion);

// A typography field breaks up into the pixels of the closing photograph.
const canvas = $('.scene canvas');
const ctx = canvas.getContext('2d');
let lastFrame;
function renderFinale(progress) {
  const frame = duration ? Math.round(progress * 240) : -1;
  if (frame === lastFrame && canvas.width === innerWidth && canvas.height === screenHeight) return;
  lastFrame = frame;
  const p = duration ? frame / 240 : 1;
  const reveal = duration ? smooth(range(p, 0.71, 0.89)) : 1;
  scene.style.setProperty('--reveal', reveal);
  scene.style.setProperty('--title', duration ? 1 - range(p, 0.14, 0.34) : 0);
  invitation.inert = reveal < 0.65;
  if (!ctx || !duration) return;
  const w = innerWidth,
    h = screenHeight;
  if (canvas.width !== w || canvas.height !== h) {
    canvas.width = w;
    canvas.height = h;
  }
  ctx.clearRect(0, 0, w, h);
  if (p >= 0.93) return;
  ctx.fillStyle = '#fafaf8';
  ctx.fillRect(0, 0, w, h);
  if (!p) return;
  const dissolve = range(p, 0.5, 0.93);
  const size = 9 + 15 * (1 - smooth(range(p, 0.12, 0.5)));
  const rows = Math.ceil(h / size) + 1;
  const source =
    '  trace.route   /  services   edge   log  :  response    TechAnv    platform   /   telemetry    latency   =   status   200     ';
  ctx.font = `${size * 0.82}px monospace`;
  ctx.fillStyle = `rgba(20,24,34,${0.47 * smooth(range(p, 0, 0.3))})`;
  const step = size * 14;
  for (let row = 0; row < rows; row++) {
    for (let col = 0; col * step < w; col++) {
      const i = (row * 29 + col * 23 + Math.floor(p * 35)) % source.length;
      ctx.fillText((source + source).slice(i, i + 26), col * step, (row + 1) * size);
    }
  }
  if (!dissolve) return;
  // Stable noise thresholds let the same cells reassemble on reverse scroll.
  const cell = compact.matches ? 7 : 10;
  let seed = 2735;
  for (let y = 0; y < h; y += cell) {
    for (let x = 0; x < w; x += cell) {
      seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
      if (dissolve > 0.52 * (seed / 4294967296) + 0.48 * Math.hypot(x / w - 0.5, y / h - 0.5) * 1.414)
        ctx.clearRect(x, y, cell, cell);
    }
  }
}
setupMotion();

// Stagger the label roll without duplicating its accessible name.
all('nav > *').forEach((item, index) => {
  item.style.setProperty('--order', index);
  const label = item.textContent;
  item.setAttribute('aria-label', label);
  item.textContent = '';
  for (const [i, letter] of [...label].entries()) {
    const glyph = document.createElement('span');
    glyph.setAttribute('aria-hidden', 'true');
    glyph.style.setProperty('--i', i);
    glyph.textContent = letter === ' ' ? '\u00a0' : letter;
    item.append(glyph);
  }
});
all('.poster,.preview').forEach((button) => {
  button.addEventListener('pointermove', (e) => {
    if (e.pointerType === 'touch' || reduced.matches) return;
    const r = button.getBoundingClientRect();
    button.style.setProperty('--mx', `${e.clientX - r.left}px`);
    button.style.setProperty('--my', `${e.clientY - r.top}px`);
  });
});
const menu = $('.menu-toggle');
function toggleMenu(open) {
  menu.setAttribute('aria-expanded', String(open));
  masthead.classList.toggle('menu-open', open);
  $('main').inert = $('footer').inert = open;
  if (open) $('#menu a').focus({ preventScroll: true });
}
menu.addEventListener('click', () => toggleMenu(menu.getAttribute('aria-expanded') !== 'true'));
compact.addEventListener('change', () => toggleMenu(false));
masthead.addEventListener('click', (e) => {
  if (e.target.closest('a,[data-gallery],[data-contact]')) toggleMenu(false);
});
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape' && masthead.classList.contains('menu-open')) {
    toggleMenu(false);
    menu.focus();
  }
});

// No audio request or autoplay: synthesize a quiet, slowly beating chord on demand.
const sound = $('.sound');
let audio;
sound.addEventListener('click', async () => {
  if (!audio) {
    audio = new AudioContext();
    const gain = audio.createGain();
    gain.gain.value = 0.019;
    gain.connect(audio.destination);
    for (const frequency of [110, 110.14, 164.81, 220.08, 277.18]) {
      const oscillator = audio.createOscillator();
      oscillator.frequency.value = frequency;
      oscillator.connect(gain);
      oscillator.start();
    }
  }
  if (sound.getAttribute('aria-pressed') === 'true') await audio.suspend();
  else await audio.resume();
  sound.setAttribute('aria-pressed', String(audio.state === 'running'));
});

all('.numbers button').forEach((button) =>
  button.addEventListener('click', () => {
    const facts = all('.numbers p');
    facts.forEach((fact) => (fact.hidden = !fact.hidden));
    $('.numbers .counter').textContent = facts[0].hidden ? '2/2' : '1/2';
  }),
);

const gallery = $('#gallery');
const inquiry = $('#inquiry');
const reel = $('.preview video');
const artwork = $('#gallery video');
const projects = [...all('.project')];
let current = 0;
let visible = false;
let paused = reduced.matches || !!navigator.connection?.saveData;
function playback(video, play) {
  const control = video === reel ? $('.reel .playback') : $('#gallery .playback');
  control.classList.toggle('paused', !play);
  control.setAttribute('aria-label', play ? 'Pause animation' : 'Play animation');
  if (!play) return video.pause();
  if (!video.src) video.src = video.dataset.src;
  video.play().catch((error) => {
    if (error.name !== 'AbortError') playback(video, false);
  });
}
function syncPlayback() {
  playback(reel, !paused && visible && !gallery.open && !inquiry.open && !document.hidden);
  if (gallery.open) playback(artwork, !paused && !document.hidden);
  else artwork.pause();
}
new IntersectionObserver(([entry]) => {
  visible = entry.isIntersecting;
  syncPlayback();
}).observe(reel);
reduced.addEventListener('change', () => {
  paused = reduced.matches;
  syncPlayback();
});
document.addEventListener('visibilitychange', syncPlayback);
all('.playback').forEach((button) =>
  button.addEventListener('click', () => {
    paused = !button.classList.contains('paused');
    syncPlayback();
  }),
);
function showArt(index) {
  current = (index + projects.length) % projects.length;
  const project = projects[current];
  gallery.style.setProperty('--tint', getComputedStyle(project.querySelector('.poster')).backgroundColor);
  $('#art-title').textContent = project.querySelector('h2').textContent;
  $('#gallery .controls a').href = '#' + project.id;
  const preset = ['shape=knot&ink=iris', 'shape=bloom&ink=ember', 'shape=tide&ink=lime'];
  $('#design-link').href = 'studio/?' + preset[current];
  $('#gallery .counter').textContent = `${current + 1}/${projects.length}`;
  artwork.poster = project.querySelector('img').src;
  artwork.removeAttribute('src');
  artwork.dataset.src = `assets/media/form-${current + 1}.mp4`;
  artwork.load();
  if (!gallery.open) gallery.showModal();
  wheel?.stop();
  syncPlayback();
}
all('[data-gallery]').forEach((button) =>
  button.addEventListener('click', () => showArt(+button.dataset.gallery)),
);
$('#gallery .controls button:first-child').onclick = () => showArt(current - 1);
$('#gallery .controls button:nth-child(2)').onclick = () => showArt(current + 1);
gallery.addEventListener('keydown', (e) => {
  if (e.key === 'ArrowRight') showArt(current + 1);
  if (e.key === 'ArrowLeft') showArt(current - 1);
});
$('#gallery .controls a').onclick = () => gallery.close();
all('dialog').forEach((dialog) => {
  dialog.querySelector('.close').onclick = () => dialog.close();
  dialog.addEventListener('close', () => {
    wheel?.start();
    syncPlayback();
  });
  dialog.addEventListener('click', (e) => {
    if (e.target !== dialog) return;
    const rect = dialog.getBoundingClientRect();
    if (e.clientX < rect.left || e.clientX > rect.right || e.clientY < rect.top || e.clientY > rect.bottom)
      dialog.close();
  });
});

const form = $('#inquiry form');
const slot = form.elements.slot;
all('[data-contact]').forEach((button) =>
  button.addEventListener('click', () => {
    const mode = button.dataset.contact;
    const call = mode === 'call';
    $('#contact-title').textContent = call
      ? 'Request an intro call'
      : mode === 'message'
        ? 'Send a message'
        : 'Let’s Talk';
    form.hidden = mode === 'talk';
    $('.options').hidden = !form.hidden;
    slot.parentElement.hidden = $('form p span').hidden = !call;
    slot.required = call;
    if (!inquiry.open) inquiry.showModal();
    wheel?.stop();
    if (!form.hidden) form.elements.person.focus();
    syncPlayback();
  }),
);
form.addEventListener('submit', (event) => {
  event.preventDefault();
  const subject = slot.required ? 'Intro call request' : 'Project inquiry';
  const message = [
    form.querySelector('textarea').value,
    slot.required ? `Preferred time: ${slot.value}` : '',
    form.elements.person.value,
  ]
    .filter(Boolean)
    .join('\n\n');
  location.href = `mailto:contact@techanv.com?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(message)}`;
});
