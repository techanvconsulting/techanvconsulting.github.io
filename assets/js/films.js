// Film player: format switch, chapter seeking and deep links (?t=12, as used by search key moments). Index cards preview on hover or in view.
(() => {
  const theatre = document.querySelector('.theatre');
  if (theatre) {
    const video = theatre.querySelector('video');
    const base = video.dataset.base;
    const buttons = [...theatre.querySelectorAll('[data-format]')];
    const small = matchMedia('(max-width: 760px)').matches;
    const show = (vertical, resume) => {
      const at = video.currentTime;
      const playing = !video.paused;
      const name = base + (vertical ? '-vertical' : '');
      theatre.classList.toggle('vertical', vertical);
      buttons.forEach((b) => b.setAttribute('aria-pressed', String((b.dataset.format === 'vertical') === vertical)));
      video.poster = small && vertical ? base.replace('/films/', '/films/home/') + '-tall.webp' : name + '.webp';
      video.querySelectorAll('source').forEach((s) => { s.src = name + (s.type.includes('webm') ? '.webm' : '.mp4'); });
      video.load();
      if (resume && at) video.addEventListener('loadedmetadata', () => { video.currentTime = at; if (playing) video.play().catch(() => {}); }, { once: true });
    };
    buttons.forEach((b) => b.addEventListener('click', () => show(b.dataset.format === 'vertical', true)));
    if (matchMedia('(max-width: 760px) and (orientation: portrait)').matches) show(true, false);
    // The page asks for nothing until the format is settled, so only one version is ever fetched.
    addEventListener('load', () => {
      if (video.preload === 'none') video.preload = 'metadata';
    });

    const seek = (t) => {
      const go = () => { video.currentTime = t; video.play().catch(() => {}); };
      if (video.readyState) go(); else { video.addEventListener('loadedmetadata', go, { once: true }); video.load(); }
      theatre.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'center' });
    };
    document.querySelectorAll('[data-seek]').forEach((b) => b.addEventListener('click', () => seek(+b.dataset.seek)));
    const deep = /[?#&]t=([\d.]+)/.exec(location.search + location.hash);
    if (deep) seek(+deep[1]);
  }

  const cards = [...document.querySelectorAll('.film')];
  if (!cards.length || matchMedia('(prefers-reduced-motion: reduce)').matches || navigator.connection?.saveData) return;
  const play = (card) => {
    const v = card.querySelector('video');
    if (!v.src) v.src = v.canPlayType('video/webm; codecs="av01.0.05M.10"') ? v.dataset.webm : v.dataset.mp4;
    v.play().then(() => v.classList.add('on')).catch(() => {});
  };
  const stop = (card) => { const v = card.querySelector('video'); v.pause(); v.classList.remove('on'); };
  if (matchMedia('(hover: hover)').matches) {
    cards.forEach((c) => {
      ['mouseenter', 'focus'].forEach((e) => c.addEventListener(e, () => play(c)));
      ['mouseleave', 'blur'].forEach((e) => c.addEventListener(e, () => stop(c)));
    });
  } else {
    const io = new IntersectionObserver((all) => all.forEach((e) => (e.isIntersecting ? play : stop)(e.target)), { threshold: 0.8 });
    cards.forEach((c) => io.observe(c));
  }
})();
