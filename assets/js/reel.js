// Films chapter: scroll position drives the wipe, and only the film on screen is downloaded and played.
(() => {
  'use strict';
  const section = document.querySelector('.films');
  const screen = section.querySelector('.screen');
  const stage = section.querySelector('.screening');
  const films = [...screen.querySelectorAll('.film')];
  const links = [...section.querySelectorAll('.work-index a')];
  const count = section.querySelector('.reel-count');
  const small = matchMedia('(max-width: 800px), (max-height: 539px)');
  const still = matchMedia('(prefers-reduced-motion: reduce)');
  const WIPE = 0.42; // Share of a film's scroll distance spent revealing it.
  const unit = (x) => Math.min(1, Math.max(0, x));
  const ease = (t) => t * t * (3 - 2 * t);
  let top = 0,
    travel = 1,
    active = -1,
    near = false,
    pinned = false,
    y = 0,
    drawnAt = -1;

  function clip(film) {
    let video = film.querySelector('video');
    if (video) return video;
    video = document.createElement('video');
    video.muted = video.loop = video.playsInline = true;
    video.preload = 'none';
    video.setAttribute('aria-hidden', 'true');
    video.tabIndex = -1;
    const av1 = video.canPlayType('video/webm; codecs="av01.0.05M.10"');
    video.src = `${film.dataset.clip}${small.matches ? '-tall' : ''}.${av1 ? 'webm' : 'mp4'}`;
    video.addEventListener('playing', () => video.classList.add('on'));
    film.querySelector('figure').append(video);
    return video;
  }
  function play() {
    const run = near && !still.matches && !document.body.classList.contains('motion-stopped');
    films.forEach((film, i) => {
      if (run && i === active) clip(film).play().catch(() => {});
      else film.querySelector('video')?.pause();
    });
  }
  function show(index) {
    if (index === active) return;
    active = index;
    films.forEach((film, i) => {
      film.classList.toggle('current', i === index);
      // Stacked films behind the current one stay reachable from the index beside them.
      film.inert = pinned && i !== index;
    });
    links.forEach((link, i) => {
      if (i === index) link.setAttribute('aria-current', 'true');
      else link.removeAttribute('aria-current');
    });
    count.textContent = `${String(index + 1).padStart(2, '0')} / ${films.length}`;
    play();
  }
  function draw() {
    if (!pinned) return;
    // Nothing changes until the chapter is about to arrive, or after it has gone.
    const spot = Math.min(top + travel, Math.max(top - innerHeight, y));
    if (spot === drawnAt) return;
    drawnAt = spot;
    const at = unit((spot - top) / travel) * films.length;
    const wipe = (i) => (i ? ease(unit((at - i + WIPE) / WIPE)) : 1);
    films.forEach((film, i) => {
      film.style.setProperty('--in', wipe(i));
      film.style.setProperty('--out', i + 1 < films.length ? wipe(i + 1) : 0);
      links[i].style.setProperty('--seen', unit(at - i));
    });
    screen.style.setProperty('--arrive', ease(unit((spot - top + innerHeight) / innerHeight)));
    show(Math.min(films.length - 1, Math.floor(at + WIPE / 2)));
  }
  function measure() {
    const bar = parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop);
    top = section.getBoundingClientRect().top + scrollY - bar;
    travel = Math.max(1, section.offsetHeight - stage.offsetHeight);
    y = scrollY;
    drawnAt = -1;
    draw();
  }
  function setup() {
    films.forEach((film) => film.querySelector('video')?.remove());
    pinned = !small.matches && !still.matches;
    section.style.setProperty('--films', films.length - 1);
    section.classList.toggle('pinned', pinned);
    section.classList.toggle('swipe', small.matches);
    active = -1;
    measure();
    if (!pinned) show(0);
  }
  let queued = false;
  function queue() {
    y = scrollY; // Read before the frame's style writes, which would otherwise force a layout.
    if (queued) return;
    queued = true;
    requestAnimationFrame(() => {
      queued = false;
      draw();
    });
  }
  addEventListener('scroll', queue, { passive: true });
  new ResizeObserver(() => requestAnimationFrame(measure)).observe(document.body);
  small.addEventListener('change', setup);
  still.addEventListener('change', setup);
  document.addEventListener('motionchange', play);
  new IntersectionObserver(([entry]) => {
    near = entry.isIntersecting;
    play();
  }).observe(stage);

  // Swiping: whichever card sits closest to the leading edge is the current one.
  screen.addEventListener(
    'scroll',
    () => {
      if (pinned || !small.matches) return;
      const step = films[1].offsetLeft - films[0].offsetLeft;
      const end = screen.scrollLeft + screen.clientWidth >= screen.scrollWidth - 4;
      show(end ? films.length - 1 : Math.round(screen.scrollLeft / step));
    },
    { passive: true },
  );
  // Tabbing through the index brings the matching film on screen.
  links.forEach((link, i) =>
    link.addEventListener('focus', () => {
      if (!pinned || !link.matches(':focus-visible')) return;
      scrollTo({ top: top + (travel * (i + 0.3)) / films.length, behavior: 'instant' });
    }),
  );
  films.forEach((film) => {
    const link = film.querySelector('a');
    link.addEventListener('pointermove', (e) => {
      if (e.pointerType === 'touch') return;
      const r = link.getBoundingClientRect();
      link.style.setProperty('--mx', `${e.clientX - r.left}px`);
      link.style.setProperty('--my', `${e.clientY - r.top}px`);
    });
  });
  setup();
})();
