// Tarragon Automation Hub - small progressive enhancements. The site works without JS.
(function () {
  "use strict";

  // Mobile menu
  var toggle = document.querySelector(".nav-toggle");
  var nav = document.getElementById("primary-nav");
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = toggle.getAttribute("aria-expanded") === "true";
      toggle.setAttribute("aria-expanded", String(!open));
      nav.classList.toggle("is-open", !open);
    });
  }

  // Lightbox for gallery photos
  var box = document.getElementById("lightbox");
  if (!box) return;
  var img = box.querySelector("img");
  var caption = box.querySelector(".lightbox-caption");
  var closeBtn = box.querySelector(".lightbox-close");

  function open(src, text) {
    img.src = src;
    img.alt = text || "";
    caption.textContent = text || "";
    box.hidden = false;
    closeBtn.focus();
  }
  function close() {
    box.hidden = true;
    img.removeAttribute("src");
  }

  document.querySelectorAll(".lightbox-trigger").forEach(function (link) {
    link.addEventListener("click", function (event) {
      event.preventDefault();
      open(link.getAttribute("href"), link.dataset.caption);
    });
  });
  closeBtn.addEventListener("click", close);
  box.addEventListener("click", function (event) {
    if (event.target === box) close();
  });
  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape" && !box.hidden) close();
  });
})();
