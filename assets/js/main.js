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
let bar, height, lift, nightTop, dayTop;

// The axis collapses into the masthead as the reel clears the opening spread.
function measure() {
  height = hero.offsetHeight;
  bar = parseFloat(getComputedStyle(root).scrollPaddingTop);
  lift = intro.offsetHeight + innerWidth * 0.016;
  nightTop = night.offsetTop;
  dayTop = day.offsetTop;
  updateSpread();
}
function updateSpread() {
  const y = Math.max(0, scrollY);
  const mobile = compact.matches;
  const light = y >= dayTop - bar - 1;
  const seam = height * 0.598;
  const progress = Math.min(1, y / (seam - bar));
  const t = reduced.matches ? Number(progress >= 0.5) : progress * progress * (3 - 2 * progress);
  body.classList.toggle('light', light);
  body.classList.toggle('dark', !light && (mobile ? y >= nightTop - bar - 1 : t >= 0.45));
  if (mobile) {
    body.style.backgroundColor = '';
    return;
  }
  const gray = Math.round(206 - 187 * t);
  body.style.backgroundColor = `rgb(${gray},${gray},${gray})`;
  body.style.setProperty('--x', `${55.45 - 26.45 * t}%`);
  body.style.setProperty('--y', `${Math.max(bar, seam - y)}px`);
  // Keep the contact buttons above the copy until it has faded out.
  const remaining = Math.max(0, Math.min(1, 1.5 - t * 2));
  actions.style.setProperty('--lift', `${lift * remaining}px`);
  hero.style.setProperty('--fade', Math.max(0, 1 - t * 4));
  guides.style.opacity = y > dayTop - height ? Math.max(0, (dayTop - y - bar) / (height - bar)) : 1;
}
let pending = false;
addEventListener(
  'scroll',
  () => {
    if (pending) return;
    pending = true;
    requestAnimationFrame(() => {
      updateSpread();
      pending = false;
    });
  },
  { passive: true },
);
new ResizeObserver(measure).observe(body);
addEventListener('resize', measure);
document.fonts.ready.then(measure);
measure();

const menu = $('.menu-toggle');
function toggleMenu(open) {
  menu.setAttribute('aria-expanded', String(open));
  masthead.classList.toggle('menu-open', open);
  $('main').inert = $('footer').inert = open;
  if (open) $('#menu a').focus();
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
  $('#gallery a').href = '#' + project.id;
  $('#gallery .counter').textContent = `${current + 1}/${projects.length}`;
  artwork.poster = project.querySelector('img').src;
  artwork.removeAttribute('src');
  artwork.dataset.src = `assets/media/form-${current + 1}.mp4`;
  artwork.load();
  if (!gallery.open) gallery.showModal();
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
$('#gallery a').onclick = () => gallery.close();
all('dialog').forEach((dialog) => {
  dialog.querySelector('.close').onclick = () => dialog.close();
  dialog.addEventListener('close', syncPlayback);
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
      ? 'Schedule an intro call'
      : mode === 'message'
        ? 'Send a message'
        : 'Let’s Talk';
    form.hidden = mode === 'talk';
    $('.options').hidden = !form.hidden;
    slot.parentElement.hidden = $('form p span').hidden = !call;
    slot.required = call;
    if (!inquiry.open) inquiry.showModal();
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
