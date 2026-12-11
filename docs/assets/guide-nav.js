const nav = document.querySelector('.guide-nav');
const links = nav.querySelector('.guide-nav-links');
const toggle = nav.querySelector('.guide-nav-toggle');
const label = nav.querySelector('.guide-nav-current');
const content = document.querySelector('.guide-content');
const entries = Array.from(links.querySelectorAll('a'), link => ({
  link,
  section: document.getElementById(link.hash.slice(1)),
})).filter(entry => entry.section);

let current;
let frame;

function revealCurrentLink() {
  if (!current || !links.clientHeight) return;

  const item = current.link.getBoundingClientRect();
  const list = links.getBoundingClientRect();
  if (item.top < list.top) links.scrollTop += item.top - list.top;
  if (item.bottom > list.bottom) links.scrollTop += item.bottom - list.bottom;
}

function updateCurrentSection() {
  frame = undefined;

  const viewport = document.scrollingElement;
  const atBottom = viewport.scrollTop > 0 &&
    viewport.scrollTop + viewport.clientHeight >= viewport.scrollHeight - 1;
  const anchorOffset = parseFloat(getComputedStyle(entries[0].section).scrollMarginTop);
  const readingLine = anchorOffset + Math.min(56, viewport.clientHeight * 0.15);
  const next = atBottom ? entries.at(-1) :
    entries.findLast(({ section }) => section.getBoundingClientRect().top <= readingLine) ?? entries[0];

  if (current === next) return;

  current?.link.removeAttribute('aria-current');
  current = next;
  current.link.setAttribute('aria-current', 'location');
  label.textContent = current.link.textContent;
  revealCurrentLink();
}

function scheduleUpdate() {
  frame ??= requestAnimationFrame(updateCurrentSection);
}

function closeMenu() {
  toggle.setAttribute('aria-expanded', 'false');
}

toggle.addEventListener('click', () => {
  const expanded = toggle.getAttribute('aria-expanded') === 'true';
  toggle.setAttribute('aria-expanded', String(!expanded));
  if (!expanded) revealCurrentLink();
});

links.addEventListener('click', event => {
  if (event.target.closest('a')) closeMenu();
});

nav.addEventListener('keydown', event => {
  if (event.key === 'Escape' && toggle.getAttribute('aria-expanded') === 'true') {
    closeMenu();
    toggle.focus();
  }
});

nav.addEventListener('focusout', event => {
  if (!nav.contains(event.relatedTarget)) closeMenu();
});

nav.classList.add('is-scroll-aware');
toggle.hidden = false;
updateCurrentSection();

window.addEventListener('scroll', scheduleUpdate, { passive: true });
window.addEventListener('resize', scheduleUpdate);
window.addEventListener('pageshow', scheduleUpdate);
new ResizeObserver(scheduleUpdate).observe(content);
