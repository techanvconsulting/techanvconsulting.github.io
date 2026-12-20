// Draw the TechAnv lettering in the original logo's 442 × 72 coordinate space.
// Keep the original image in the layout as the no-script and print fallback.
(() => {
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  if (!window.IntersectionObserver || !Element.prototype.animate) return;
  const letters = [
    ['M26 11.5H66', 'M46 11.5V54'],
    ['M82 11.5H116', 'M116 31.5H87Q85 31.5 85 34V41Q85 51.5 94 51.5H116'],
    ['M167 11.5H145Q135.5 11.5 135.5 24V39Q135.5 52 145 52H167'],
    ['M186.5 9V54.5', 'M186.5 31.5H217.5', 'M217.5 9V54.5'],
    [], // The two overlapping folds of the A have a separate animation.
    [
      'M309 54.5V14Q309 11.5 311.5 11.5H313Q315 11.5 316 14L337.5 50Q339 52 341 52H342Q344.5 52 344.5 49V9',
    ],
    ['M366 8L382 48Q386 56 390 48L405.5 8'],
  ];
  document.querySelectorAll('a.brand').forEach((link, index) => {
    const large = !!link.closest('footer');
    const id = `fold-${index}`;
    const paths = letters
      .map((letter, i) =>
        letter.map((d, j) => `<path pathLength="1" data-start="${i * 175 + j * 95}" d="${d}"/>`).join(''),
      )
      .join('');
    link.insertAdjacentHTML(
      'beforeend',
      `<svg class="wordmark" aria-hidden="true" focusable="false" viewBox="${large ? '22 0 390 64' : '0 0 442 72'}">
      <defs>
        <linearGradient id="${id}" x1=".85" y1=".05" x2=".32" y2=".9">
          <stop stop-color="#00dfc3"/><stop offset=".49" stop-color="#176ce7"/><stop offset="1" stop-color="#3200fe"/>
        </linearGradient>
        <linearGradient id="${id}-tail" x2=".25" y2="1">
          <stop stop-color="#2300fc"/><stop offset="1" stop-color="#d000ee"/>
        </linearGradient>
      </defs>
      <g stroke="currentColor" fill="none" stroke-width="8.8" stroke-linecap="square" stroke-linejoin="round">${paths}</g>
      <g class="fold">
        <path fill="url(#${id}-tail)" d="M264 36L276 55C281 64 296 59 292 47L282 30Z"/>
        <path fill="url(#${id})" d="M234.5 46L256 8C259 2 267 2 270 8L291 46Q292.6 49 292.5 51C283 40 262 41 250 56C243 65 229 56 234.5 46Z"/>
      </g></svg>`,
    );
    const mark = link.querySelector('.wordmark');
    const fold = mark.querySelector('.fold');
    const strokes = mark.querySelectorAll('[data-start]');
    let animations = [];
    const stop = () => {
      animations.forEach((animation) => animation.cancel());
      animations = [];
    };
    function draw() {
      if (reduced.matches || document.body.classList.contains('motion-stopped')) return;
      stop();
      const speed = large ? 1 : 0.57;
      for (const path of strokes) {
        animations.push(
          path.animate(
            [
              { strokeDasharray: '0 1', opacity: 0 },
              { strokeDasharray: '.02 1', opacity: 1, offset: 0.06 },
              { strokeDasharray: '1 1', opacity: 1 },
            ],
            {
              delay: Number(path.dataset.start) * speed,
              duration: 540 * speed,
              fill: 'backwards',
              easing: 'cubic-bezier(.32,0,.12,1)',
            },
          ),
        );
      }
      animations.push(
        fold.animate(
          [
            { transform: 'translateY(12px) scale(.15)', opacity: 0 },
            { transform: 'translateY(-1px) scale(1.07)', opacity: 1, offset: 0.32 },
            { transform: 'scale(1)', offset: 0.56 },
            { transform: 'scale(1.07,.93)', offset: 0.79 },
            { transform: 'scale(1)', opacity: 1 },
          ],
          { delay: 690 * speed, duration: 1020 * speed, easing: 'ease-out', fill: 'backwards' },
        ),
      );
    }
    const visibility = new IntersectionObserver(
      ([entry]) => {
        if (entry.intersectionRatio >= 0.3) draw();
        else if (!entry.isIntersecting) stop();
      },
      { threshold: [0, 0.3] },
    );
    visibility.observe(link);
    const replay = () => {
      if (!animations.some((animation) => animation.playState === 'running')) draw();
    };
    link.addEventListener('pointerenter', (e) => {
      if (e.pointerType === 'mouse') replay();
    });
    link.addEventListener('focus', () => {
      if (link.matches(':focus-visible')) replay();
    });
    reduced.addEventListener('change', stop);
    document.addEventListener('motionchange', () => {
      if (document.body.classList.contains('motion-stopped')) stop();
    });
  });
})();
