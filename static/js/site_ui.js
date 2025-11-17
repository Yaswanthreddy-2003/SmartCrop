// Site UI helpers: background toggle and persistence
(function () {
  function $(sel) {
    return document.querySelector(sel);
  }
  const body = document.body;
  const key = "sc-bg-disabled";

  function isDisabled() {
    return localStorage.getItem(key) === "true";
  }

  function setDisabled(val) {
    localStorage.setItem(key, val ? "true" : "false");
    updateUI();
  }

  function updateUI() {
    const btn = $("#bg-toggle");
    if (!btn) return;
    if (isDisabled()) {
      body.classList.add("bg-disabled");
      btn.setAttribute("aria-pressed", "true");
      btn.innerText = "Background: Off";
    } else {
      body.classList.remove("bg-disabled");
      btn.setAttribute("aria-pressed", "false");
      btn.innerText = "Background: On";
    }
  }

  document.addEventListener("DOMContentLoaded", function () {
    // Initialize state
    if (isDisabled()) body.classList.add("bg-disabled");
    // Ensure UI (button text/aria) reflects current state
    updateUI();

    const btn = document.getElementById("bg-toggle");
    if (btn) {
      btn.addEventListener("click", function (e) {
        const cur = isDisabled();
        setDisabled(!cur);
      });
    }

    // Respect reduced motion preference by pausing animation
    try {
      const mq = window.matchMedia("(prefers-reduced-motion: reduce)");
      if (mq && mq.matches) {
        document.body.classList.add("prefers-reduced-motion");
      }
    } catch (e) {
      // ignore
    }
  });
})();
