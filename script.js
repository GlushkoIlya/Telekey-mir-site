// Recover local-first photos when a reserved local file has not been uploaded yet.
document.querySelectorAll('img[data-fallback]').forEach((image) => {
  image.addEventListener('error', () => {
    const fallback = image.dataset.fallback;
    if (!fallback || image.dataset.fallbackTried === 'true') {
      image.classList.add('image-unavailable');
      return;
    }
    image.dataset.fallbackTried = 'true';
    image.src = fallback;
  });
  if (image.complete && image.naturalWidth === 0) {
    image.dispatchEvent(new Event('error'));
  }
});

// Keep images usable even if a remote fallback is temporarily unavailable.
document.querySelectorAll('img:not([data-fallback])').forEach((image) => {
  image.addEventListener('error', () => image.classList.add('image-unavailable'));
});

const menuButton = document.querySelector('.menu-toggle');
const navigation = document.querySelector('.main-nav');

if (menuButton && navigation) {
  menuButton.addEventListener('click', () => {
    const isOpen = navigation.classList.toggle('open');
    menuButton.setAttribute('aria-expanded', String(isOpen));
    menuButton.setAttribute('aria-label', isOpen ? 'Закрыть меню' : 'Открыть меню');
  });

  navigation.querySelectorAll('a').forEach((link) => {
    link.addEventListener('click', () => {
      navigation.classList.remove('open');
      menuButton.setAttribute('aria-expanded', 'false');
      menuButton.setAttribute('aria-label', 'Открыть меню');
    });
  });
}

const year = document.getElementById('year');
if (year) year.textContent = new Date().getFullYear();

const revealTargets = document.querySelectorAll(
  '.value-card, .shift-card, .team-photo-row img, .parent-links a, .about-grid, .section-heading'
);

if ('IntersectionObserver' in window) {
  const observer = new IntersectionObserver((entries, currentObserver) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add('visible');
        currentObserver.unobserve(entry.target);
      }
    });
  }, { threshold: 0.12 });

  revealTargets.forEach((element, index) => {
    element.classList.add('reveal');
    element.style.transitionDelay = `${(index % 4) * 70}ms`;
    observer.observe(element);
  });
} else {
  revealTargets.forEach((element) => element.classList.add('visible'));
}