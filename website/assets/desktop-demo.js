const demo = document.querySelector('.shot-frame video');
const motion = matchMedia('(prefers-reduced-motion: reduce)');
let autoplay = !motion.matches && !navigator.connection?.saveData;
let started = false;

// Preserve a manual pause when the visitor scrolls away and back.
const visibility = new IntersectionObserver(([entry]) => {
  if (entry.intersectionRatio >= 0.25) {
    started = true;
    if (autoplay) demo.play().catch(() => {});
  } else if (started) {
    autoplay = !demo.paused;
    started = false;
    demo.pause();
  }
}, { threshold: 0.25 });

motion.addEventListener('change', () => {
  if (motion.matches) {
    autoplay = false;
    demo.pause();
  }
});
demo.querySelector('source:last-of-type').addEventListener('error', () => {
  visibility.disconnect();
  demo.replaceWith(demo.querySelector('a'));
});
visibility.observe(demo);
