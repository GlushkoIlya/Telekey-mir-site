/* Accessible tabs for the venue photo/detail selector. */
(() => {
  document.querySelectorAll('[data-base-explorer]').forEach((root) => {
    const tabs = [...root.querySelectorAll('[data-base-target]')];
    const panels = [...root.querySelectorAll('[data-base-panel]')];
    const activate = (name) => {
      tabs.forEach((tab) => {
        const active = tab.dataset.baseTarget === name;
        tab.classList.toggle('is-active', active);
        tab.setAttribute('aria-selected', String(active));
        tab.tabIndex = active ? 0 : -1;
      });
      panels.forEach((panel) => {
        const active = panel.dataset.basePanel === name;
        panel.classList.toggle('is-active', active);
        panel.hidden = !active;
      });
    };
    tabs.forEach((tab, index) => {
      tab.addEventListener('click', () => activate(tab.dataset.baseTarget));
      tab.addEventListener('keydown', (event) => {
        if (!['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(event.key)) return;
        event.preventDefault();
        const next = event.key === 'Home' ? 0 : event.key === 'End' ? tabs.length - 1
          : (index + (event.key === 'ArrowRight' ? 1 : -1) + tabs.length) % tabs.length;
        tabs[next].focus();
        activate(tabs[next].dataset.baseTarget);
      });
    });
    const requested = location.hash.startsWith('#base-') ? location.hash.slice(6) : '';
    const initial = tabs.find((tab) => tab.dataset.baseTarget === requested) || tabs.find((tab) => tab.classList.contains('is-active')) || tabs[0];
    if (initial) {
      activate(initial.dataset.baseTarget);
      if (requested) panels.find((panel) => panel.dataset.basePanel === requested)?.scrollIntoView({block: 'start'});
    }
  });
})();
