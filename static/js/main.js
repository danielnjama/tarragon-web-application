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

  // Photo viewer: every photo link on the page becomes part of one gallery,
  // so the user can move between photos with the arrows, keyboard or swipe.
  var box = document.getElementById("lightbox");
  var triggers = Array.prototype.slice.call(document.querySelectorAll(".lightbox-trigger"));
  if (!box || !triggers.length) return;

  var img = box.querySelector("img");
  var caption = box.querySelector(".lb-caption");
  var counter = box.querySelector(".lb-counter");
  var closeBtn = box.querySelector(".lb-close");
  var prevBtn = box.querySelector(".lb-prev");
  var nextBtn = box.querySelector(".lb-next");
  var items = triggers.map(function (link) {
    return { src: link.getAttribute("href"), caption: link.dataset.caption || "" };
  });
  var current = 0;
  var lastFocus = null;
  var touchStartX = null;

  function show(index) {
    current = (index + items.length) % items.length;
    var item = items[current];
    img.src = item.src;
    img.alt = item.caption;
    caption.textContent = item.caption;
    counter.textContent = (current + 1) + " / " + items.length;
    var single = items.length < 2;
    prevBtn.hidden = single;
    nextBtn.hidden = single;
    counter.hidden = single;
  }

  function open(index) {
    lastFocus = document.activeElement;
    show(index);
    box.hidden = false;
    document.body.classList.add("lb-open");
    closeBtn.focus();
  }

  function close() {
    box.hidden = true;
    img.removeAttribute("src");
    document.body.classList.remove("lb-open");
    if (lastFocus) lastFocus.focus();
  }

  function next() { show(current + 1); }
  function prev() { show(current - 1); }

  triggers.forEach(function (link, index) {
    link.addEventListener("click", function (event) {
      event.preventDefault();
      open(index);
    });
  });

  closeBtn.addEventListener("click", close);
  prevBtn.addEventListener("click", prev);
  nextBtn.addEventListener("click", next);

  // Click on the dark background (not the photo) closes the viewer
  box.addEventListener("click", function (event) {
    if (event.target === box || event.target.classList.contains("lb-figure")) close();
  });

  document.addEventListener("keydown", function (event) {
    if (box.hidden) return;
    if (event.key === "Escape") close();
    if (event.key === "ArrowRight") next();
    if (event.key === "ArrowLeft") prev();
    // Keep keyboard focus inside the viewer while it is open
    if (event.key === "Tab") {
      var focusable = [closeBtn, prevBtn, nextBtn].filter(function (el) { return !el.hidden; });
      var first = focusable[0];
      var last = focusable[focusable.length - 1];
      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault();
        last.focus();
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first.focus();
      }
    }
  });

  // Swipe left/right on phones and tablets
  box.addEventListener("touchstart", function (event) {
    touchStartX = event.changedTouches[0].clientX;
  }, { passive: true });
  box.addEventListener("touchend", function (event) {
    if (touchStartX === null) return;
    var dx = event.changedTouches[0].clientX - touchStartX;
    touchStartX = null;
    if (Math.abs(dx) > 50) (dx < 0 ? next : prev)();
  }, { passive: true });
})();

//trigger
