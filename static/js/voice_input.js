// Simple Web Speech API helper to fill focused text inputs
window.voiceInput = (function () {
  // Feature detect SpeechRecognition
  const supports =
    "webkitSpeechRecognition" in window || "SpeechRecognition" in window;
  if (!supports) {
    return {
      startFor: function () {
        alert(
          "Voice input not supported in this browser. Use Chrome or Edge and enable microphone permissions."
        );
      },
    };
  }

  const SpeechRecognition =
    window.SpeechRecognition || window.webkitSpeechRecognition;
  const recog = new SpeechRecognition();
  recog.interimResults = false;
  recog.maxAlternatives = 1;

  // Choose recognition language based on page lang attr, with sensible fallbacks
  const langMap = {
    en: "en-IN",
    hi: "hi-IN",
    te: "te-IN",
  };
  function getDefaultLang() {
    try {
      const pageLang =
        document.documentElement.lang ||
        document.documentElement.getAttribute("lang") ||
        "en";
      const code = pageLang.split("-")[0];
      return langMap[code] || "en-IN";
    } catch (e) {
      return "en-IN";
    }
  }

  recog.lang = getDefaultLang();

  let target = null;
  let statusEl = null;

  function ensureStatusEl() {
    if (statusEl) return statusEl;
    statusEl = document.createElement("div");
    statusEl.setAttribute("aria-live", "polite");
    statusEl.style.position = "fixed";
    statusEl.style.right = "12px";
    statusEl.style.bottom = "12px";
    statusEl.style.padding = "8px 10px";
    statusEl.style.background = "rgba(16,24,40,0.88)";
    statusEl.style.color = "white";
    statusEl.style.borderRadius = "6px";
    statusEl.style.fontSize = "13px";
    statusEl.style.zIndex = 9999;
    statusEl.style.display = "none";
    document.body.appendChild(statusEl);
    return statusEl;
  }

  function showStatus(msg) {
    const el = ensureStatusEl();
    el.textContent = msg;
    el.style.display = "block";
  }
  function hideStatus() {
    if (statusEl) statusEl.style.display = "none";
  }

  recog.onstart = function () {
    showStatus("Listening...");
  };
  recog.onend = function () {
    showStatus("Processing...");
    setTimeout(hideStatus, 900);
  };
  recog.onerror = function (ev) {
    console.warn("SpeechRecognition error", ev);
    if (ev && ev.error === "not-allowed") {
      alert(
        "Microphone access blocked. Please allow microphone permissions for this site."
      );
    } else if (ev && ev.error) {
      alert("Voice input error: " + ev.error);
    }
    hideStatus();
  };

  recog.onresult = (e) => {
    try {
      const t = e.results[0][0].transcript;
      if (target) {
        target.value = t;
        // trigger input events so frameworks pick up change
        target.dispatchEvent(new Event("input", { bubbles: true }));
        target.dispatchEvent(new Event("change", { bubbles: true }));
      }
    } catch (err) {
      console.error("Error processing recognition result", err);
    }
  };

  return {
    startFor: async function (elemSelector) {
      const el = document.querySelector(elemSelector);
      if (!el) return alert("Input not found");
      target = el;

      // update recognition language from current page language each time
      recog.lang = getDefaultLang();

      // Request microphone permission explicitly to provide clearer errors
      try {
        if (navigator.mediaDevices && navigator.mediaDevices.getUserMedia) {
          // request a short permission to prompt user earlier
          await navigator.mediaDevices.getUserMedia({ audio: true });
        }
      } catch (err) {
        console.warn("getUserMedia failed", err);
        alert(
          "Microphone permission is required for voice input. Please allow access and try again."
        );
        return;
      }

      try {
        recog.start();
      } catch (err) {
        console.error("Failed to start SpeechRecognition", err);
        alert(
          "Voice input could not be started. Your browser may not allow multiple recordings at once."
        );
      }
    },
  };
})();

// Voice diagnostic UI (auto-inserted floating button)
(function () {
  function createFloatingButton() {
    if (document.getElementById("voice-diag-btn")) return;
    const btn = document.createElement("button");
    btn.id = "voice-diag-btn";
    btn.title = "Run voice diagnostics";
    btn.textContent = "Voice Diagnostics";
    btn.style.position = "fixed";
    btn.style.right = "12px";
    btn.style.bottom = "72px";
    btn.style.zIndex = 9999;
    btn.style.padding = "8px 12px";
    btn.style.background = "#0ea5a3";
    btn.style.color = "#fff";
    btn.style.border = "none";
    btn.style.borderRadius = "8px";
    btn.style.boxShadow = "0 6px 16px rgba(2,6,23,0.24)";
    btn.style.cursor = "pointer";
    btn.style.fontSize = "13px";
    document.body.appendChild(btn);

    const out = document.createElement("div");
    out.id = "voice-diag-out";
    out.style.position = "fixed";
    out.style.right = "12px";
    out.style.bottom = "12px";
    out.style.zIndex = 9999;
    out.style.padding = "8px 10px";
    out.style.background = "rgba(16,24,40,0.88)";
    out.style.color = "white";
    out.style.borderRadius = "6px";
    out.style.fontSize = "13px";
    out.style.maxWidth = "320px";
    out.style.display = "none";
    document.body.appendChild(out);

    btn.addEventListener("click", async function () {
      out.style.display = "block";
      out.textContent = "Running diagnostics... check console for details.";

      const diagInfo = {
        userAgent: navigator.userAgent,
        supportsSpeechRecognition: !!(
          window.SpeechRecognition || window.webkitSpeechRecognition
        ),
        supportsGetUserMedia: !!(
          navigator.mediaDevices && navigator.mediaDevices.getUserMedia
        ),
        pageLang:
          document.documentElement.lang ||
          document.documentElement.getAttribute("lang") ||
          "unset",
      };
      console.log("Voice diagnostics start:", diagInfo);
      out.textContent =
        "Support: " +
        (diagInfo.supportsSpeechRecognition
          ? "SpeechRecognition ✓"
          : "SpeechRecognition ✗") +
        "; " +
        (diagInfo.supportsGetUserMedia ? "getUserMedia ✓" : "getUserMedia ✗");

      // If SpeechRecognition supported, attempt a small recognition run using a hidden input
      if (!diagInfo.supportsSpeechRecognition) {
        out.textContent +=
          " — Your browser does not support Web Speech API. Try Chrome or Edge.";
        return;
      }

      // Create a hidden input to receive recognition text
      const hidId = "voice-diag-target";
      let hid = document.getElementById(hidId);
      if (!hid) {
        hid = document.createElement("input");
        hid.type = "text";
        hid.id = hidId;
        hid.style.position = "fixed";
        hid.style.left = "-9999px";
        hid.style.width = "1px";
        document.body.appendChild(hid);
      }

      hid.value = "";
      hid.addEventListener("input", function () {
        console.log("Voice diagnostic input received:", hid.value);
        out.textContent = "Recognized: " + hid.value;
      });

      // Try to start recognition via the main helper (which also requests mic permissions)
      try {
        await (window.voiceInput && window.voiceInput.startFor)("#" + hidId);
        console.log(
          "voiceInput.startFor invoked — if nothing happened, check mic permission or console errors."
        );
      } catch (err) {
        console.error("Error invoking voiceInput.startFor in diagnostic:", err);
        out.textContent =
          "Diagnostic failed: " +
          (err && err.message ? err.message : String(err));
      }

      // Hide output after 12s to keep UI tidy
      setTimeout(function () {
        try {
          out.style.display = "none";
        } catch (e) {}
      }, 12000);
    });
  }

  // insert after DOM ready
  if (document.readyState === "loading")
    document.addEventListener("DOMContentLoaded", createFloatingButton);
  else createFloatingButton();
})();
