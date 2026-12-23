// Some devices ask every site to stop moving, often without their owner knowing why.
// We follow that request, and offer a switch for people who want to see the motion here anyway.
(() => {
  'use strict';
  const asked = matchMedia('(prefers-reduced-motion: reduce)');
  const KEY = 'techanv-motion';
  let on = false;
  try {
    on = localStorage.getItem(KEY) === 'on';
  } catch {
    // Storage is blocked: the switch still works for this visit through the address.
  }
  on = on || /[?&]motion=on\b/.test(location.search);
  if (!asked.matches) return;

  if (on) {
    const native = window.matchMedia.bind(window);
    window.matchMedia = (query) =>
      native(
        query
          .replace(/\(prefers-reduced-motion:\s*reduce\)/g, '(max-width: 0px)')
          .replace(/\(prefers-reduced-motion:\s*no-preference\)/g, '(min-width: 0px)'),
      );
    const relax = (rules) => {
      for (const rule of rules) {
        if (rule.media?.mediaText.includes('prefers-reduced-motion')) {
          rule.media.mediaText = rule.media.mediaText
            .replace(/\(prefers-reduced-motion:\s*reduce\)/g, '(max-width: 0px)')
            .replace(/\(prefers-reduced-motion:\s*no-preference\)/g, '(min-width: 0px)');
        }
        if (rule.cssRules) relax(rule.cssRules);
      }
    };
    for (const sheet of document.styleSheets) {
      try {
        relax(sheet.cssRules);
      } catch {
        // A stylesheet from an extension or another origin cannot be read, and is not ours to change.
      }
    }
  }

  const button = document.createElement('button');
  button.type = 'button';
  button.textContent = on ? 'Turn off animations' : '▶ Turn on animations';
  button.style.cssText =
    'min-height:44px;padding:0 1.1em;border:1px solid #ffffff70;font:600 15px Inter,Arial,sans-serif;letter-spacing:-.02em;cursor:pointer;' +
    (on
      ? 'display:block;margin-top:1.5rem;color:inherit;background:none;border-color:currentColor'
      : 'position:fixed;z-index:8;right:calc(var(--edge, 16px) + 56px);bottom:var(--edge, 16px);white-space:nowrap;color:#111;background:#c2ed55');
  button.addEventListener('click', () => {
    const url = new URL(location.href);
    url.searchParams.delete('motion');
    try {
      if (on) localStorage.removeItem(KEY);
      else localStorage.setItem(KEY, 'on');
    } catch {
      if (!on) url.searchParams.set('motion', 'on');
    }
    // Start again so every animation sets itself up from the beginning.
    if (url.href === location.href) location.reload();
    else location.replace(url);
  });
  (on ? document.querySelector('footer') || document.body : document.body).append(button);
})();
