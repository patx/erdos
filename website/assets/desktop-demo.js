const demo = document.querySelector('.shot-frame video');
const motion = matchMedia('(prefers-reduced-motion: reduce)');

function updateDemo() {
  if (motion.matches || navigator.connection?.saveData) {
    // Reset to the poster without fetching a video.
    if (!demo.paused) {
      demo.pause();
      demo.load();
    }
  } else {
    demo.play().catch(() => {});
  }
}

demo.querySelector('source:last-of-type').addEventListener('error', () => {
  motion.removeEventListener('change', updateDemo);
  demo.replaceWith(demo.querySelector('a'));
});
motion.addEventListener('change', updateDemo);
updateDemo();
