/* Load VK embeds only after an explicit user action. */
(() => {
  document.querySelectorAll(".diary-video-load").forEach((button) => {
    button.addEventListener("click", () => {
      const frame = button.parentElement.querySelector("iframe[data-src]");
      if (!frame) return;
      frame.src = frame.dataset.src;
      frame.removeAttribute("data-src");
      button.remove();
    }, { once: true });
  });
  const gallery = document.querySelector(".archive-gallery-mosaic");
  const more = document.querySelector("[data-gallery-more]");
  if (!gallery || !more) return;
  more.addEventListener("click", () => {
    const expanded = more.getAttribute("aria-expanded") !== "true";
    more.setAttribute("aria-expanded", String(expanded));
    gallery.classList.toggle("is-expanded", expanded);
    more.textContent = expanded ? "Свернуть фотографии" : "Показать все фотографии";
  });
})();