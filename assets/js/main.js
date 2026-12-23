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
// The reel's aspect ratio drives both grid lines. Once the left rail has
// reached its final width, the horizontal line docks against the header.
const hold = 430;
const dock = 680;
const drift = 50;
const opening = $('.opening');
const metrics = all('.metrics div');
const numbers = $('.numbers');
const railCards = [...all('.rail')].map((element) => ({ element }));
const story = $('.story');
// A cached page can briefly run a newer script, so fall back when the films chapter is missing.
const lastStage = $('.screening') || $('.project:last-child .showcase');
let bar, height, lift, nightTop, dayTop, finaleTop, duration, screenHeight, screenWidth;
let startY, fullY, split;
let wheel;
function setupMotion() {
  wheel?.destroy();
  wheel = null;
  if (!reduced.matches && !compact.matches && window.Lenis) {
    wheel = new Lenis({ autoRaf: true, lerp: 0.135, prevent: (el) => el.tagName === 'DIALOG' });
  }
  measure();
}
// Scrolling touches every chapter. Skip values that have not changed so only visible ones restyle.
const written = new WeakMap();
function set(element, name, value) {
  value = String(value);
  if (!written.has(element)) written.set(element, new Map());
  const values = written.get(element);
  if (values.get(name) === value) return;
  values.set(name, value);
  if (name.startsWith('--')) element.style.setProperty(name, value);
  else element.style[name] = value;
}
function measure() {
  set(day, 'transform', '');
  set(story, 'translate', '');
  height = hero.offsetHeight;
  screenHeight = scene.offsetHeight;
  bar = parseFloat(getComputedStyle(root).scrollPaddingTop);
  screenWidth = root.clientWidth;
  const width = screenWidth;
  const gap = width * 0.0135;
  lift = intro.offsetHeight + width * 0.016;
  split = Math.max(29, Math.min(38, 39000 / width));
  // Keep enough space for the introduction on short landscape screens.
  startY = Math.max(bar + lift, height - gap * 2 - (width * 0.412) / 1.85);
  fullY = Math.max(bar, height - gap * 2 - (width * (0.9666 - split / 100)) / 1.85);
  const animate = !compact.matches && !reduced.matches;
  set(hero, '--initial-seam', `${startY}px`);
  set(body, '--split', `${split}%`);
  set(opening, 'height', animate ? `${height + hold - (fullY - bar) - drift}px` : '');
  nightTop = night.offsetTop;
  dayTop = day.offsetTop;
  finaleTop = finale.offsetTop;
  duration = finale.offsetHeight - screenHeight;
  for (const layer of layers) {
    const r = layer.element.getBoundingClientRect();
    layer.top = r.top + scrollY;
    layer.height = r.height;
  }
  for (const card of railCards) {
    const r = card.element.parentElement.getBoundingClientRect();
    card.top = r.top + scrollY;
    card.height = r.height;
  }
  updateSpread();
}
function drawOpening(y, still) {
  const grow = still ? 0 : range(y, 0, hold);
  const release = still ? 0 : range(y, hold, dock);
  const side = 55.45 + (split - 55.45) * grow;
  const seam = startY + (fullY - startY) * grow + (bar - fullY) * release;
  const film = height - startY - (fullY - startY) * grow;
  const change = still ? 0 : smooth(range(y, 245, 440));
  const gray = Math.round(206 - 187 * change);
  set(body, 'backgroundColor', `rgb(${gray},${gray},${gray})`);
  set(night, '--curtain', `rgb(${gray},${gray},${gray})`);
  set(night, '--overlap', `${Math.max(0, Math.min(y, dock) + height - nightTop)}px`);
  set(body, '--x', `${side}%`);
  set(body, '--y', `${seam}px`);
  set(masthead, '--contrast', 1 - 0.9 * Math.sin(change * Math.PI));
  set(actions, '--lift', `${Math.max(0, lift - Math.max(0, startY - seam - 40))}px`);
  set(actions, '--shorten', 1 - smooth(range(grow, 0.38, 0.85)));
  set(hero, '--pin', `${still ? 0 : Math.min(y, hold)}px`);
  // Move the story by the same amount as the reel until both scroll normally.
  set(story, 'translate', still || release === 1 ? '' : `0 ${(fullY - bar + drift) * (1 - release)}px`);
  set(hero, '--drift', `${-drift * release}px`);
  set(hero, '--film', `${film}px`);
  set(hero, '--fade', still ? 1 : 1 - range(y, 0, 250));
  set(intro, 'opacity', still ? '' : 1 - range(y, 0, 118));
  intro.inert = !still && y >= 118;
  metrics.forEach((item, i) => {
    set(item, 'opacity', still ? '' : 1 - range(y, 230 - 115 * i, 410 - 115 * i));
  });
}
function updateSpread() {
  const y = Math.max(0, scrollY);
  const mobile = compact.matches;
  const still = reduced.matches;
  const daylight = range(y, dayTop - screenHeight, dayTop - bar);
  const ending = duration ? clamp((y - finaleTop) / duration) : 1;
  const atEnd = duration ? ending > 0.72 : y >= finaleTop - bar;
  const inNight = mobile || still ? y >= nightTop - bar - 1 : y >= 343;
  body.classList.toggle('light', daylight >= 0.999 && !atEnd);
  body.classList.toggle('dark', atEnd || (daylight < 0.999 && inNight));
  body.classList.toggle('closing', atEnd);
  body.classList.toggle('static-bar', still && !mobile && y > 0);
  if (!mobile) {
    drawOpening(y, still);
    if (still && inNight) {
      set(body, 'backgroundColor', 'var(--black)');
      set(body, '--x', `${split}%`);
      set(body, '--y', `${bar}px`);
      set(actions, '--lift', '0px');
      set(actions, '--shorten', 0);
    }
  } else {
    set(body, 'backgroundColor', '');
    set(masthead, '--contrast', '');
    set(story, 'translate', '');
    set(hero, '--fade', '');
    metrics.forEach((item) => set(item, 'opacity', ''));
    set(hero, '--mobile-drift', `${still ? 0 : Math.min(y, height) * 0.16}px`);
    set(intro, 'opacity', '');
    intro.inert = false;
  }
  const expand = smooth(daylight);
  const transition = !mobile && !still;
  const lead = Math.max(0, nightTop - y - bar);
  set(numbers, 'translate', transition && lead ? `0 ${-lead}px` : '');
  numbers.inert = transition && y < 610;
  set(numbers, 'opacity', transition ? smooth(range(y, 530, 740)) : '');
  set(night, '--exit', transition ? 1 - smooth(range(daylight, 0, 0.43)) : 1);
  set(story, '--read',
    transition ? `${100 * (1 - range(y, nightTop - screenHeight * 0.68, nightTop - bar))}%` : '0%',
  );
  set(guides, 'opacity', 1 - daylight);
  set(masthead, '--handoff',
    transition ? 1 - smooth(range(daylight, 0.1, 0.6)) + smooth(range(daylight, 0.96, 1)) : 1,
  );
  set(day, 'transform', transition && daylight < 1 ? `scale(${0.5 + 0.5 * expand})` : '');
  set(lastStage, 'translate', transition && daylight > 0 ? `${-split * expand}vw 0` : '');
  for (const { element, top, height: size } of railCards) {
    const progress = range(y + screenHeight, top, top + size);
    const enter = smooth(range(y + screenHeight, top, top + 160));
    set(element, '--progress', still ? 1 : progress);
    set(element, '--enter', mobile || still ? 1 : enter);
  }
  for (const { element, top, height: size } of layers) {
    const p = (y + screenHeight - top) / (screenHeight + size);
    if (still || (p >= 0 && p <= 1)) {
      set(element, '--depth', still ? 0 : p - 0.5);
      set(element, '--unmask', still ? 1 : smooth(range(p, 0, 0.23)));
    }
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
// Defer layout writes until after WebKit delivers resize notifications.
new ResizeObserver(() => requestAnimationFrame(measure)).observe(body);
addEventListener('resize', measure);
document.fonts.ready.then(measure);
compact.addEventListener('change', setupMotion);
reduced.addEventListener('change', setupMotion);

// Zoom out of a single line into columns of copy, then resolve the field
// into the photograph. Cache the typesetting rather than laying it out per tick.
const canvas = $('.scene canvas');
const ctx = canvas.getContext('2d');
const field = document.createElement('canvas');
field.width = 0;
let lastFrame;
function typeset() {
  const type = field.getContext('2d');
  const copy = [...all('.intro p, .story > h2, .story > p, .detail p, #services p')]
    .map((element) => element.textContent)
    .join(' ')
    .split(' ');
  field.width = 3 * 420;
  field.height = 1400;
  type.font = '500 24px Inter, sans-serif';
  type.fillStyle = '#56575c';
  let word = 0;
  for (let column = 0; column < 3; column++) {
    for (let row = 0; row < 50; row++) {
      if (row % 9 === 0) continue;
      let line = '';
      while (type.measureText(line + copy[word]).width < 385) {
        line += copy[word] + ' ';
        word = (word + 1) % copy.length;
      }
      type.fillText(line, column * 420 + 18, 28 * row + 24);
    }
  }
}
function renderFinale(progress) {
  const frame = duration ? Math.round(progress * 400) : -1;
  const w = screenWidth,
    h = screenHeight;
  if (frame === lastFrame && canvas.width === w && canvas.height === h) return;
  lastFrame = frame;
  const p = duration ? frame / 400 : 1;
  const reveal = smooth(range(p, 0.76, 0.91));
  set(scene, '--reveal', reveal);
  set(scene, '--title', 1 - smooth(range(p, 0.18, 0.37)));
  set(scene, '--focus', smooth(range(p, 0, 0.08)));
  invitation.inert = reveal < 0.65;
  if (!ctx || !duration) return;
  if (canvas.width !== w || canvas.height !== h) {
    canvas.width = w;
    canvas.height = h;
  }
  ctx.clearRect(0, 0, w, h);
  if (p >= 0.79) return;
  ctx.fillStyle = '#fafaf8';
  ctx.fillRect(0, 0, w, h);
  if (!p) return;
  if (!field.width) typeset();
  const zoom = smooth(range(p, 0.12, 0.47));
  const scatter = smooth(range(p, 0.36, 0.58));
  const dissolve = range(p, 0.54, 0.79);
  const size = (compact.matches ? 19 : 32) * (1 - zoom) + 8 * zoom;
  const scale = size / 24;
  const tileW = scale * field.width,
    tileH = scale * field.height;
  ctx.globalAlpha = smooth(range(p, 0.08, 0.24)) * (0.63 - scatter * 0.48);
  const origin = (w - tileW) / 2;
  for (let x = (origin % tileW) - tileW; x < w; x += tileW) {
    for (let y = ((h / 2 - tileH * 0.55) % tileH) - tileH; y < h; y += tileH) {
      ctx.drawImage(field, x, y, tileW, tileH);
    }
  }
  ctx.globalAlpha = 1;
  // Repeatable positions keep the effect continuous on reverse scroll.
  let seed = 2735;
  const random = () => (seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296;
  const symbols = '01+/.#:~';
  ctx.font = `${size}px monospace`;
  ctx.fillStyle = `rgba(10,55,130,${0.4 * Math.sin(Math.PI * range(p, 0, 0.3))})`;
  if (p < 0.3) {
    for (let i = 0; i < 240; i++) {
      const x = random() * w,
        y = random() * h;
      ctx.fillText(symbols[i % symbols.length], x, y + (1 - zoom) * Math.sin(i + p * 16) * 60);
    }
  }
  if (!scatter) return;
  const cell = Math.max(6, Math.ceil(w / 180));
  ctx.fillStyle = `rgba(18,69,148,${0.56 * scatter})`;
  for (let y = 0; y < h; y += cell) {
    for (let x = 0; x < w; x += cell) {
      const noise = random();
      const distance = Math.hypot(x / w - 0.5, y / h - 0.5) * Math.SQRT2;
      if (dissolve && dissolve > 0.46 * noise + 0.54 * distance) {
        ctx.clearRect(x, y, cell, cell);
      } else if (noise + distance * 0.17 < 0.33 * scatter) {
        ctx.fillRect(x, y, 2, 2);
      }
    }
  }
}
setupMotion();

// The footer can exceed a viewport. Land on the signature, not the first row.
function landOnSignature() {
  if (!['#contact', '#signature'].includes(location.hash)) return;
  const target = document.documentElement.scrollHeight;
  if (wheel) {
    wheel.resize();
    wheel.scrollTo(target, { immediate: true });
  } else window.scrollTo({ top: target, behavior: 'instant' });
}
window.addEventListener('hashchange', landOnSignature);
window.addEventListener('load', () => requestAnimationFrame(landOnSignature));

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
const onScreen = new Set();
// Stills arrive just before their chapter, and clips wait until the page itself has loaded.
let loaded = document.readyState === 'complete';
addEventListener('load', () => {
  loaded = true;
  syncPlayback();
});
const stills = new IntersectionObserver(
  (entries) => {
    for (const { target, isIntersecting } of entries) {
      if (!isIntersecting) continue;
      target.poster = target.dataset.poster;
      stills.unobserve(target);
    }
  },
  { rootMargin: '1200px 0px' },
);
all('video[data-poster]').forEach((video) => stills.observe(video));
const chapterControl = $('.chapter-playback');
let paused = reduced.matches || !!navigator.connection?.saveData;
function playClip(video, play) {
  if (!play) return video.pause();
  if (!video.paused) return;
  if (!loaded) return;
  if (!video.src) video.src = (compact.matches && video.dataset.portrait) || video.dataset.src;
  video.muted = true;
  video.play().catch((error) => {
    if (error.name === 'NotAllowedError') {
      paused = true;
      syncPlayback();
    }
  });
}
function syncPlayback() {
  const running = !paused && !document.hidden;
  const inline = running && !gallery.open && !inquiry.open;
  body.classList.toggle('motion-stopped', !inline);
  for (const item of all('.reel video, .poster video')) {
    playClip(item, inline && onScreen.has(item));
  }
  playClip(artwork, running && gallery.open);
  chapterControl.hidden = !onScreen.size || onScreen.has(reel);
  all('.playback').forEach((button) => {
    button.classList.toggle('paused', paused);
    button.setAttribute('aria-label', paused ? 'Play animation' : 'Pause animation');
  });
  document.dispatchEvent(new Event('motionchange'));
}
compact.addEventListener('change', () => {
  reel.removeAttribute('src');
  reel.load();
  syncPlayback();
});
const observer = new IntersectionObserver((entries) => {
  for (const entry of entries) {
    if (entry.isIntersecting) onScreen.add(entry.target);
    else onScreen.delete(entry.target);
    entry.target.classList.toggle('away', !entry.isIntersecting);
  }
  syncPlayback();
});
all('.preview video, .poster video, .orbit, .screening, .photo').forEach((item) => observer.observe(item));
reduced.addEventListener('change', () => {
  paused = reduced.matches || !!navigator.connection?.saveData;
  syncPlayback();
});
document.addEventListener('visibilitychange', syncPlayback);
all('.playback').forEach((button) =>
  button.addEventListener('click', () => {
    paused = !paused;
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
  artwork.poster = `assets/media/form-${current + 1}.webp`;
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
