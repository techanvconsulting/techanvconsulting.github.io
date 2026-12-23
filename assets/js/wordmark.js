// Draw the TechAnv lettering in the original logo's 442 × 72 coordinate space.
// Keep the original image in the layout as the no-script and print fallback.
(() => {
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  if (!window.IntersectionObserver || !Element.prototype.animate) return;
  const panel = document.querySelector('.logo-controls');
  const replay = panel?.querySelector('[data-replay]');
  const freeze = panel?.querySelector('[data-freeze]');
  let paused = false;
  if (panel) panel.hidden = reduced.matches;
  // A muted video being blocked should not turn off the vector wordmark.
  const blocked = () =>
    paused || reduced.matches || document.hidden || document.querySelector('dialog[open]');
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
    // Every letter is its own layer, so the travelling pulse moves finished artwork instead of
    // repainting the logo on each frame. The green and blue twins of a letter only fade in and out.
    const [left, top, wide, tall] = large ? [22, 0, 390, 64] : [0, 0, 442, 72];
    const layer = (name, i, content, style = '') =>
      `<svg class="${name}" data-i="${i}" viewBox="${left} ${top} ${wide} ${tall}" style="position:absolute;inset:0;width:100%;height:100%;overflow:visible;${style}">${content}</svg>`;
    const pen = 'fill="none" stroke-width="8.8" stroke-linecap="square" stroke-linejoin="round"';
    const paths = letters
      .map((letter, i) => {
        if (!letter.length) return '';
        const strokes = letter
          .map((d, j) => `<path data-start="${i * 155 + j * 95}" d="${d}"/>`)
          .join('');
        return (
          layer('glyph', i, `<g stroke="currentColor" ${pen}>${strokes}</g>`) +
          ['#00c6ba', '#5679ff']
            .map((tint) => layer('glyph tint', i, `<g stroke="${tint}" ${pen}>${strokes.replace(/ data-start="\d+"/g, '')}</g>`, 'opacity:0'))
            .join('')
        );
      })
      .join('');
    link.insertAdjacentHTML(
      'beforeend',
      `<span class="wordmark" aria-hidden="true" style="position:relative;display:block;aspect-ratio:${wide}/${tall}">${paths}${layer(
        'fold',
        4,
        `<defs>
        <linearGradient id="${id}" x1=".85" y1=".05" x2=".32" y2=".9">
          <stop stop-color="#00dfc3"/><stop offset=".49" stop-color="#176ce7"/><stop offset="1" stop-color="#3200fe"/>
        </linearGradient>
        <linearGradient id="${id}-tail" x2=".25" y2="1">
          <stop stop-color="#2300fc"/><stop offset="1" stop-color="#d000ee"/>
        </linearGradient>
      </defs>
      <path fill="url(#${id}-tail)" d="M264 36L276 55C281 64 296 59 292 47L282 30Z"/>
      <path fill="url(#${id})" d="M234.5 46L256 8C259 2 267 2 270 8L291 46Q292.6 49 292.5 51C283 40 262 41 250 56C243 65 229 56 234.5 46Z"/>`,
        `transform-box:border-box;transform-origin:${((262.6 - left) / wide) * 100}% ${((31.5 - top) / tall) * 100}%`,
      )}</span>`,
    );
    const mark = link.querySelector('.wordmark');
    const rise = (units) => `translateY(${((units / tall) * 100).toFixed(3)}%)`;
    const fold = mark.querySelector('.fold');
    const strokes = mark.querySelectorAll('[data-start]');
    let visible = false;
    let animations = [];
    let lastStart = -Infinity;
    const stop = () => {
      animations.forEach((animation) => animation.cancel());
      animations = [];
    };
    function draw() {
      if (!visible || blocked()) return;
      stop();
      lastStart = performance.now();
      const scale = large ? 1.18 : 0.78;
      for (const path of strokes) {
        const length = Math.ceil(path.getTotalLength()) + 10;
        path.style.strokeDasharray = `${length} ${length}`;
        animations.push(
          path.animate(
            [
              { strokeDashoffset: String(length), opacity: 0 },
              { strokeDashoffset: String(length * 0.91), opacity: 1, offset: 0.09 },
              { strokeDashoffset: '0', opacity: 1 },
            ],
            {
              delay: Number(path.dataset.start) * scale,
              duration: 590 * scale,
              fill: 'backwards',
              easing: 'cubic-bezier(.32,0,.12,1)',
            },
          ),
        );
      }
      animations.push(
        fold.animate(
          [
            { transform: `${rise(10)} scale(.1)`, opacity: 0 },
            { transform: `${rise(-1)} scale(1.06)`, opacity: 1, offset: 0.72 },
            { transform: 'none', opacity: 1 },
          ],
          { delay: 620 * scale, duration: 550 * scale, fill: 'backwards', easing: 'ease-out' },
        ),
      );
      // A travelling pulse keeps the name legible after the initial handwriting.
      const duration = large ? 3400 : 4600;
      for (const glyph of mark.querySelectorAll('.glyph')) {
        const lift = large ? 6 : 4;
        animations.push(
          glyph.animate(
            glyph.classList.contains('tint')
              ? [
                  { transform: 'none', opacity: 0 },
                  { transform: rise(-lift), opacity: glyph.nextElementSibling?.matches('.tint') ? 1 : 0, offset: 0.115 },
                  { transform: rise(2), opacity: glyph.nextElementSibling?.matches('.tint') ? 0 : 1, offset: 0.23 },
                  { transform: 'none', opacity: 0, offset: 0.39 },
                  { transform: 'none', opacity: 0 },
                ]
              : [
                  { transform: 'none' },
                  { transform: rise(-lift), offset: 0.115 },
                  { transform: rise(2), offset: 0.23 },
                  { transform: 'none', offset: 0.39 },
                  { transform: 'none' },
                ],
            {
              delay: 1500 * scale + Number(glyph.dataset.i) * 195,
              duration,
              iterations: Infinity,
              easing: 'ease-in-out',
            },
          ),
        );
      }
      animations.push(
        fold.animate(
          [
            { transform: 'none' },
            { transform: `${rise(-4)} rotate(9deg) scale(1.12)`, offset: 0.12 },
            { transform: `${rise(2)} rotate(-6deg) scale(.95,1.08)`, offset: 0.24 },
            { transform: 'none', offset: 0.38 },
            { transform: 'none' },
          ],
          { delay: 1500 * scale + 4 * 195, duration, iterations: Infinity, easing: 'ease-in-out' },
        ),
      );
    }
    function sync() {
      if (panel) panel.hidden = reduced.matches;
      if (!visible || blocked()) stop();
      else if (!animations.length) draw();
    }
    new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting;
      sync();
    }).observe(link);
    const hover = () => {
      if (performance.now() - lastStart > 1900) draw();
    };
    link.addEventListener('pointerenter', (e) => {
      if (e.pointerType === 'mouse') hover();
    });
    link.addEventListener('focus', () => {
      if (link.matches(':focus-visible')) hover();
    });
    reduced.addEventListener('change', sync);
    document.addEventListener('visibilitychange', sync);
    document.addEventListener('motionchange', sync);
    document.addEventListener('signaturechange', () => {
      stop();
      sync();
    });
  });
  function setPaused(value) {
    paused = value;
    if (freeze) freeze.textContent = paused ? 'Play' : 'Pause';
    document.dispatchEvent(new Event('signaturechange'));
  }
  replay?.addEventListener('click', () => setPaused(false));
  freeze?.addEventListener('click', () => setPaused(!paused));
  document.querySelectorAll('.playback').forEach((button) => {
    button.addEventListener('click', () => setPaused(button.classList.contains('paused')));
  });
})();
