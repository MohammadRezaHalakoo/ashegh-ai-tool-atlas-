/* One-shot, viewport-triggered CSS motion. Data/semantics exist without JS. */
(() => {
  if (!('IntersectionObserver' in window) || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const observer = new IntersectionObserver(entries => {
    for (const entry of entries) if (entry.isIntersecting) {
      entry.target.setAttribute('data-motion-visible','true');
      observer.unobserve(entry.target);
    }
  }, {threshold:0.6});
  document.querySelectorAll('[data-atlas-measure]').forEach(node => observer.observe(node));
})();
