// Tarragon Automation Hub - small progressive enhancements. The site works without JS.
(function () {
  "use strict";

  // Mobile menu
  var toggle = document.querySelector(".nav-toggle");
  var nav = document.getElementById("primary-nav");
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var expanded = toggle.getAttribute("aria-expanded") === "true";
      toggle.setAttribute("aria-expanded", String(!expanded));
      nav.classList.toggle("is-open", !expanded);
    });
  }

  function toArray(selector) {
    return Array.prototype.slice.call(document.querySelectorAll(selector));
  }

  // Only one viewer (photo or video) is open at a time.
  // They close with the Close button or the Escape key only, so a stray click never shuts them.
  var active = null;      // the open dialog element
  var lastFocus = null;   // where focus returns when the viewer closes
  var photoBox = document.getElementById("lightbox");
  var videoBox = document.getElementById("videobox");

  function openDialog(dialog, focusTarget) {
    lastFocus = document.activeElement;
    dialog.hidden = false;
    active = dialog;
    document.body.classList.add("lb-open");
    focusTarget.focus();
  }

  function closeDialog() {
    if (!active) return;
    active.hidden = true;
    if (active === photoBox) photoImg.removeAttribute("src");
    if (active === videoBox) videoFrame.setAttribute("src", "about:blank"); // stops playback
    active = null;
    document.body.classList.remove("lb-open");
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }

  // ---------- Photo viewer ----------
  var photoImg, photoCaption, photoCounter, photoPrev, photoNext, photoClose;
  var photoItems = [];
  var photoIndex = 0;

  function showPhoto(index) {
    photoIndex = (index + photoItems.length) % photoItems.length;
    var item = photoItems[photoIndex];
    photoImg.src = item.src;
    photoImg.alt = item.caption;
    photoCaption.textContent = item.caption;
    photoCounter.textContent = (photoIndex + 1) + " of " + photoItems.length;
    var single = photoItems.length < 2;
    photoPrev.hidden = single;
    photoNext.hidden = single;
  }

  if (photoBox) {
    var photoTriggers = toArray(".lightbox-trigger");
    if (photoTriggers.length) {
      photoImg = photoBox.querySelector("img");
      photoCaption = photoBox.querySelector(".lb-caption");
      photoCounter = photoBox.querySelector(".lb-counter");
      photoPrev = photoBox.querySelector(".lb-prev");
      photoNext = photoBox.querySelector(".lb-next");
      photoClose = photoBox.querySelector(".lb-close");
      photoItems = photoTriggers.map(function (link) {
        return { src: link.getAttribute("href"), caption: link.dataset.caption || "" };
      });

      photoTriggers.forEach(function (link, index) {
        link.addEventListener("click", function (event) {
          event.preventDefault();
          showPhoto(index);
          openDialog(photoBox, photoClose);
        });
      });

      photoPrev.addEventListener("click", function () { showPhoto(photoIndex - 1); });
      photoNext.addEventListener("click", function () { showPhoto(photoIndex + 1); });
      photoClose.addEventListener("click", closeDialog);

      // Swipe left or right on phones and tablets
      var touchStartX = null;
      photoBox.addEventListener("touchstart", function (event) {
        touchStartX = event.changedTouches[0].clientX;
      }, { passive: true });
      photoBox.addEventListener("touchend", function (event) {
        if (touchStartX === null) return;
        var dx = event.changedTouches[0].clientX - touchStartX;
        touchStartX = null;
        if (Math.abs(dx) > 50) showPhoto(photoIndex + (dx < 0 ? 1 : -1));
      }, { passive: true });
    }
  }

  // ---------- Video popup ----------
  var videoFrame, videoTitle, videoClose;
  if (videoBox) {
    videoFrame = videoBox.querySelector("iframe");
    videoTitle = videoBox.querySelector(".vm-title");
    videoClose = videoBox.querySelector(".vm-close");

    toArray(".video-trigger").forEach(function (button) {
      button.addEventListener("click", function () {
        var src = button.getAttribute("data-embed");
        var caption = button.getAttribute("data-caption") || "Video";
        videoFrame.title = caption;
        videoTitle.textContent = caption;
        videoFrame.setAttribute("src", src + (src.indexOf("?") === -1 ? "?" : "&") + "autoplay=1");
        openDialog(videoBox, videoClose);
      });
    });
    videoClose.addEventListener("click", closeDialog);
  }

  // ---------- Keyboard ----------
  document.addEventListener("keydown", function (event) {
    if (!active) return;

    if (event.key === "Escape") {
      event.preventDefault();
      closeDialog();
      return;
    }
    if (active === photoBox) {
      if (event.key === "ArrowRight") showPhoto(photoIndex + 1);
      if (event.key === "ArrowLeft") showPhoto(photoIndex - 1);
    }
    // Keep Tab focus inside the open viewer
    if (event.key === "Tab") {
      var controls = Array.prototype.slice.call(active.querySelectorAll("button, iframe")).filter(function (el) {
        return el.closest("[hidden]") === null;
      });
      var first = controls[0];
      var last = controls[controls.length - 1];
      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault();
        last.focus();
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first.focus();
      }
    }
  });
})();

// Slideshows: homepage cover, About photo and service photos.
// Cycles the .slide images. Pauses on hover or keyboard focus. Arrows and dots are optional.
(function () {
  "use strict";
  var reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  document.querySelectorAll("[data-slideshow]").forEach(function (root) {
    var slides = root.querySelectorAll(".slide");
    if (slides.length < 2) return;
    var dots = root.querySelectorAll(".slide-dot");
    var interval = parseInt(root.getAttribute("data-interval"), 10) || 5000;
    var index = 0;
    var timer = null;

    function show(n) {
      slides[index].classList.remove("is-active");
      if (dots.length) dots[index].classList.remove("is-active");
      index = (n + slides.length) % slides.length;
      slides[index].classList.add("is-active");
      if (dots.length) dots[index].classList.add("is-active");
    }
    function stop() {
      if (timer) { clearInterval(timer); timer = null; }
    }
    function start() {
      if (reduceMotion) return; // people who prefer less motion see the first slide only
      stop();
      timer = setInterval(function () { show(index + 1); }, interval);
    }

    var prev = root.querySelector(".slide-prev");
    var next = root.querySelector(".slide-next");
    if (prev) prev.addEventListener("click", function () { show(index - 1); start(); });
    if (next) next.addEventListener("click", function () { show(index + 1); start(); });
    dots.forEach(function (dot, i) {
      dot.addEventListener("click", function () { show(i); start(); });
    });

    root.addEventListener("mouseenter", stop);
    root.addEventListener("mouseleave", start);
    root.addEventListener("focusin", stop);
    root.addEventListener("focusout", start);
    start();
  });
})();
