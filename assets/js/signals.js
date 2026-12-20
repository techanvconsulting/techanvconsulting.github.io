// Advance only visible artwork. Sharing the player state keeps pause, dialogs and background tabs in sync.
function animateSignal(element, paint) {
  let inView = false,
    frame,
    previous = 0,
    elapsed = 0;
  function step(now) {
    if (now - previous >= 32) {
      elapsed += Math.min(65, now - previous);
      previous = now;
      paint(elapsed / 1000);
    }
    frame = requestAnimationFrame(step);
  }
  function sync() {
    cancelAnimationFrame(frame);
    if (inView && !document.body.classList.contains('motion-stopped')) {
      previous = performance.now();
      frame = requestAnimationFrame(step);
    } else if (inView) paint(elapsed / 1000);
  }
  document.addEventListener('motionchange', sync);
  new IntersectionObserver(([entry]) => {
    inView = entry.isIntersecting;
    sync();
  }).observe(element);
}
(() => {
  'use strict';
  const time = document.querySelector('.locator time');
  const clock = new Intl.DateTimeFormat('en-GB', {
    timeZone: 'Asia/Kolkata',
    hour: '2-digit',
    minute: '2-digit',
  });
  function tick() {
    time.textContent = `${clock.format(new Date())} IST`;
  }
  tick();
  setInterval(tick, 15000);

  // A type diagram: concentric paths counter-rotate as a single signal travels through them.
  const orbit = document.querySelector('.orbit');
  const svg = orbit.querySelector('svg');
  const ns = 'http://www.w3.org/2000/svg';
  function node(tag, attrs, parent = svg) {
    const el = document.createElementNS(ns, tag);
    for (const [name, value] of Object.entries(attrs)) el.setAttribute(name, value);
    parent.append(el);
    return el;
  }
  const rings = [
    'TECHANV   /   CONSULTING   /   ',
    '01 · CAPTURE   +   ',
    '02 · ROUTE   +   ',
    '03 · ACCESS   +   ',
    '04 · REVIEW   +   ',
    '05 · RESPONSE   +   ',
  ].map((label, i) => {
    const r = 262 - i * 39;
    const group = node('g', { fill: i === 2 ? '#ff633a' : '#eeeee9' });
    const id = `signal-path-${i}`;
    node(
      'path',
      {
        id,
        d: `M ${280 - r} 280 a ${r} ${r} 0 1 1 ${2 * r} 0 a ${r} ${r} 0 1 1 ${-2 * r} 0`,
        fill: 'none',
      },
      group,
    );
    const text = node('text', { 'font-size': i === 0 ? 16 : 14, 'xml:space': 'preserve' }, group);
    const path = node('textPath', { href: `#${id}`, textLength: 2 * Math.PI * r - 4 }, text);
    path.textContent = label.repeat(Math.max(2, Math.round((2 * Math.PI * r) / (label.length * 10))));
    node(
      'circle',
      { cx: 280, cy: 280, r: r - 13, fill: 'none', stroke: '#ffffff44', 'stroke-dasharray': '1 5' },
      group,
    );
    return group;
  });
  node('circle', { cx: 280, cy: 280, r: 22, fill: '#ff633a' });
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  animateSignal(orbit, (seconds) => {
    const rect = orbit.getBoundingClientRect();
    const position = motion.matches
      ? 0
      : (rect.top + rect.height / 2 - innerHeight / 2) / (rect.height + innerHeight);
    rings.forEach((g, i) => {
      const angle = i * 44 + (i % 2 ? 1 : -1) * (position * (54 + 23 * i) + seconds * (5 + 1.2 * i));
      g.setAttribute('transform', `rotate(${angle} 280 280)`);
    });
    svg.style.transform = `translateX(${position * 10}%) scale(${1.03 - position * 0.3})`;
  });

  // Illustrations are entirely local: no file writes, account data, or network requests.
  const monitor = document.querySelector('#openarmor .lab');
  const events = monitor.querySelector('.trace-log');
  let count = 0;
  monitor.querySelector('button').onclick = () => {
    count++;
    const row = document.createElement('p');
    row.textContent = `${new Date().toISOString().slice(11, 19)}   File modified`;
    if (events.childElementCount === 3) events.firstElementChild.remove();
    events.append(row);
    monitor.querySelector('output').textContent = `${count} ${count === 1 ? 'change' : 'changes'} recorded`;
  };
  const review = document.querySelector('#warden .lab');
  const roles = ['Support', 'Engineering', 'Finance'];
  let activeRole = 0;
  review.querySelector('button').onclick = () => {
    activeRole = (activeRole + 1) % roles.length;
    review.querySelector('strong').textContent = roles[activeRole];
    review.querySelectorAll('li b').forEach((el, i) => {
      const read = i === 0 || i === activeRole;
      el.textContent = read ? 'Read' : 'Blocked';
      el.classList.toggle('allow', read);
    });
    review.querySelector('output').textContent =
      `${roles[activeRole]} · ${activeRole === 0 ? 1 : 2} of 3 sources allowed`;
  };
  const host = document.querySelector('#techanv-ai .lab');
  host.querySelector('button').onclick = () => {
    const managed = host.classList.toggle('managed');
    host.querySelector('strong').textContent = managed ? 'Managed cloud' : 'Your infrastructure';
    host.querySelector('output').textContent = managed
      ? 'A provider manages the server'
      : 'Your team manages the server';
  };
})();

// Halftone surface. Mix a continuous wave with the pointer position.
(() => {
  const field = document.querySelector('.signal-map');
  const ctx = field.getContext('2d');
  if (!ctx) return;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  let phase = 0,
    bias = 0,
    time = 0;
  function raster() {
    if (!field.width || !field.height) return;
    const w = field.width,
      h = field.height;
    ctx.clearRect(0, 0, w, h);
    const pitch = w / 81;
    for (let i = 0; i <= 80; i++) {
      const u = i / 80,
        edge = Math.sin(Math.PI * u) ** 0.65;
      for (let j = 0; j < 25; j++) {
        const v = j / 24;
        const wave =
          Math.sin(7 * u + 3.2 * v + phase + time) + 0.46 * Math.cos(10 * u - 3 * v + bias - time * 0.62);
        const x = pitch * (i + 0.25);
        const y = h * (0.5 + edge * (wave * 0.207 + (v - 0.5) * 0.37));
        const size = Math.max(0.55, pitch * edge * (0.33 + 0.19 * Math.cos(7 * u + 3 * v + phase + time)));
        ctx.fillStyle = j === 12 ? '#f34e1c' : `rgba(25,25,23,${0.25 + 0.68 * edge})`;
        ctx.fillRect(x, y, size, size);
      }
    }
  }
  animateSignal(field, (seconds) => {
    time = seconds * 1.2;
    raster();
  });
  new ResizeObserver(([entry]) => {
    const dpr = Math.min(devicePixelRatio, 2);
    field.width = Math.round(entry.contentRect.width * dpr);
    field.height = Math.round(entry.contentRect.height * dpr);
    raster();
  }).observe(field);
  window.addEventListener('pointermove', (e) => {
    if (!field.width || e.pointerType === 'touch' || reduced.matches || scrollY > innerHeight * 0.4) return;
    phase = 2.5 * (e.clientX / innerWidth - 0.5);
    bias = 3 * (e.clientY / innerHeight - 0.5);
  });
})();
