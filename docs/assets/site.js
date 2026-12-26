// Extras only. Without JavaScript every link still works and everything can be read.
const root = document.documentElement;
const calm = matchMedia('(prefers-reduced-motion: reduce)');

// ---- Light, dark or automatic ----
const pageColors = { light: '#F3F4F6', dark: '#0B0C0E' };
const metas = [...document.querySelectorAll('meta[name=theme-color]')];
const themes = [...document.querySelectorAll('input[name=theme]')];
function applyTheme(theme) {
  if (theme === 'auto') delete root.dataset.theme; else root.dataset.theme = theme;
  metas.forEach((meta, i) => { meta.content = pageColors[theme] ?? Object.values(pageColors)[i]; });
}
function showTheme() {
  const theme = root.dataset.theme ?? 'auto';
  themes.forEach(input => { input.checked = input.value === theme; });
  applyTheme(theme);
}
showTheme();
themes.forEach(input => input.addEventListener('change', () => {
  try {
    if (input.value === 'auto') localStorage.removeItem('theme'); else localStorage.setItem('theme', input.value);
  } catch { /* storage is off: the choice lasts until the next page */ }
  revealTheme(input);
}));
// The new look opens as a circle from the button.
let reveals = 0;
function revealTheme(input) {
  if (!document.startViewTransition || calm.matches) return applyTheme(input.value);
  const box = input.getBoundingClientRect(), x = box.left + box.width / 2, y = box.top + box.height / 2;
  const reach = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));
  const turn = ++reveals;
  root.classList.add('theming');
  const transition = document.startViewTransition(() => applyTheme(input.value));
  pressThrough(transition);
  transition.ready.then(() => root.animate(
    { clipPath: [`circle(0 at ${x}px ${y}px)`, `circle(${reach}px at ${x}px ${y}px)`] },
    { duration: 620, easing: 'cubic-bezier(.35, 0, .15, 1)', pseudoElement: '::view-transition-new(root)' }
  )).catch(() => { /* a newer choice took over */ });
  transition.finished.finally(() => { if (turn === reveals) root.classList.remove('theming'); });
}
// Going back shows a page as it was left, so read the choice again.
addEventListener('pageshow', event => {
  if (!event.persisted) return;
  let theme = null;
  try { theme = localStorage.getItem('theme'); } catch { /* storage is off */ }
  if (theme) root.dataset.theme = theme; else delete root.dataset.theme;
  showTheme();
});

// ---- The large title shrinks into the bar ----
const title = document.querySelector('h1');
if (title) new IntersectionObserver(([entry]) => {
  document.body.classList.toggle('scrolled', !entry.isIntersecting && entry.boundingClientRect.top < 100);
}, { rootMargin: '-40px 0px 0px' }).observe(title);

// ---- The two doors: their drawings turn a little towards the pointer, and the glass catches the light ----
if (matchMedia('(hover: hover)').matches) {
  document.querySelectorAll('.door').forEach(door => {
    door.addEventListener('pointermove', event => {
      if (calm.matches) return;
      const box = door.getBoundingClientRect();
      door.style.setProperty('--x', ((event.clientX - box.left) / box.width * 2 - 1).toFixed(3));
      door.style.setProperty('--y', ((event.clientY - box.top) / box.height * 2 - 1).toFixed(3));
    }, { passive: true });
    door.addEventListener('pointerleave', () => { door.style.removeProperty('--x'); door.style.removeProperty('--y'); });
  });
  const lit = document.querySelectorAll('.glass');
  let pointer;
  addEventListener('pointermove', event => {
    if (!pointer && !calm.matches) requestAnimationFrame(() => {
      lit.forEach(glass => {
        const box = glass.getBoundingClientRect();
        const angle = Math.atan2(pointer.clientY - box.top - box.height / 2, pointer.clientX - box.left - box.width / 2);
        glass.style.setProperty('--light', `${Math.round(angle * 60 / Math.PI) * 3 + 90}deg`);
      });
      pointer = null;
    });
    if (!calm.matches) pointer = event;
  }, { passive: true });
}

// The old home page's sections. The GIS portfolio took them along.
if (['#projects', '#skills'].includes(location.hash) && !document.querySelector(location.hash)) location.replace(root.dataset.gis + '/' + location.hash);
