(function () {
  "use strict";

  // Shared with search.js and map.js, which load after this file.
  var editionDigits = Array.from(document.documentElement.getAttribute("data-digits") || "");
  window.SKIMO = {
    // Makes Persian and Arabic spellings of the same word match: letter variants,
    // short vowels, half-spaces, and local digits.
    foldText: function (value) {
      return String(value || "")
        .toLowerCase()
        .replace(/[\u064B-\u065F\u0670\u0640]/g, "")
        .replace(/[\u0622\u0623\u0625]/g, "\u0627")
        .replace(/[\u064A\u0649]/g, "\u06CC")
        .replace(/\u0643/g, "\u06A9")
        .replace(/[\u0629\u06C0]/g, "\u0647")
        .replace(/\u200C/g, " ")
        .replace(/[\u0660-\u0669\u06F0-\u06F9]/g, function (d) {
          return String(d.charCodeAt(0) & 15);
        });
    },
    // A label may place the number itself with {n}; otherwise the number comes first.
    countText: function (count, label) {
      var number = this.localizeDigits(count);
      return label.indexOf("{n}") === -1 ? number + " " + label : label.replace("{n}", number);
    },
    localizeDigits: function (value) {
      return String(value).replace(/[0-9]/g, function (d) {
        return editionDigits[d] || d;
      });
    }
  };

  // 1. Color theme toggle (light / dark)
  var root = document.documentElement;
  var themeBtn = document.querySelector("[data-theme-toggle]");
  function applyTheme(theme) {
    root.setAttribute("data-theme", theme);
    if (themeBtn) {
      themeBtn.setAttribute("aria-pressed", theme === "dark" ? "true" : "false");
    }
  }
  var savedTheme = null;
  try {
    savedTheme = localStorage.getItem("skimo-theme");
  } catch (e) {
    savedTheme = null;
  }
  if (savedTheme === "dark" || savedTheme === "light") {
    applyTheme(savedTheme);
  } else if (window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches) {
    applyTheme("dark");
  }
  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      var next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      applyTheme(next);
      try {
        localStorage.setItem("skimo-theme", next);
      } catch (e) {}
    });
  }

  // 2. Accessible mobile navigation drawer
  var navToggle = document.querySelector("[data-nav-toggle]");
  var navDrawer = document.querySelector("[data-nav-drawer]");
  function closeDrawer() {
    if (!navToggle || !navDrawer) return;
    navDrawer.classList.remove("is-open");
    navToggle.setAttribute("aria-expanded", "false");
  }
  if (navToggle && navDrawer) {
    navToggle.addEventListener("click", function () {
      var open = navToggle.getAttribute("aria-expanded") === "true";
      navToggle.setAttribute("aria-expanded", open ? "false" : "true");
      navDrawer.classList.toggle("is-open", !open);
      if (!open) {
        var firstLink = navDrawer.querySelector("a");
        if (firstLink) firstLink.focus();
      }
    });
    navDrawer.querySelectorAll("a").forEach(function (link) {
      link.addEventListener("click", closeDrawer);
    });
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape") closeDrawer();
    });
  }

  // 3. Reading progress bar
  var progressBar = document.querySelector("[data-reading-progress]");
  var progressTarget = document.querySelector("[data-toc-content]");
  if (progressBar && progressTarget) {
    var updateProgress = function () {
      var rect = progressTarget.getBoundingClientRect();
      var total = Math.max(1, progressTarget.offsetHeight - window.innerHeight * 0.65);
      var scrolled = Math.min(total, Math.max(0, -rect.top));
      var pct = Math.round((scrolled / total) * 100);
      progressBar.style.width = pct + "%";
    };
    window.addEventListener("scroll", updateProgress, { passive: true });
    window.addEventListener("resize", updateProgress, { passive: true });
    updateProgress();
  }

  // 4. Table of contents builder (enhances article/guide sidebar)
  var tocList = document.querySelector("[data-toc-list]");
  var tocWrapper = document.querySelector("[data-toc-wrapper]");
  if (tocList && progressTarget) {
    var headings = progressTarget.querySelectorAll("h2[id], h3[id]");
    if (headings.length >= 2) {
      var frag = document.createDocumentFragment();
      headings.forEach(function (h) {
        var li = document.createElement("li");
        if (h.tagName === "H3") li.className = "toc-sub";
        var a = document.createElement("a");
        a.href = "#" + h.id;
        a.textContent = h.textContent;
        li.appendChild(a);
        frag.appendChild(li);
      });
      tocList.innerHTML = "";
      tocList.appendChild(frag);
      if (tocWrapper) tocWrapper.hidden = false;
    } else if (tocWrapper) {
      tocWrapper.hidden = true;
    }
  }

  // 5. Copy link & Print buttons
  document.querySelectorAll("[data-copy-url]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var url = btn.getAttribute("data-copy-url") || window.location.href;
      var copiedLabel = btn.getAttribute("data-copied-label") || "Copied";
      var orig = btn.textContent;
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(url).then(function () {
          btn.textContent = copiedLabel;
          setTimeout(function () {
            btn.textContent = orig;
          }, 2000);
        });
      }
    });
  });

  document.querySelectorAll("[data-print-page]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      window.print();
    });
  });

  // 6. Photography Lightbox
  var lightbox = document.querySelector("[data-lightbox]");
  if (lightbox && typeof lightbox.showModal === "function") {
    var lbMedia = lightbox.querySelector("[data-lightbox-media]");
    var lbCap = lightbox.querySelector("[data-lightbox-caption]");
    var lbClose = lightbox.querySelector("[data-lightbox-close]");
    document.querySelectorAll("[data-lightbox-src]").forEach(function (trigger) {
      trigger.addEventListener("click", function () {
        if (lbMedia) {
          var lbImg = lbMedia.querySelector("img");
          if (!lbImg) {
            lbImg = document.createElement("img");
            lbImg.decoding = "async";
            lbMedia.appendChild(lbImg);
          }
          lbImg.src = trigger.getAttribute("data-lightbox-src");
          lbImg.alt = trigger.getAttribute("data-lightbox-alt") || "";
          var w = trigger.getAttribute("data-lightbox-width");
          var h = trigger.getAttribute("data-lightbox-height");
          if (w && h) {
            lbImg.setAttribute("width", w);
            lbImg.setAttribute("height", h);
          } else {
            lbImg.removeAttribute("width");
            lbImg.removeAttribute("height");
          }
        }
        if (lbCap) {
          lbCap.textContent = trigger.getAttribute("data-lightbox-caption") || "";
        }
        lightbox.showModal();
      });
    });
    if (lbClose) {
      lbClose.addEventListener("click", function () {
        lightbox.close();
      });
    }
    lightbox.addEventListener("close", function () {
      if (!lbMedia) return;
      var lbImg = lbMedia.querySelector("img");
      if (lbImg) {
        lbImg.removeAttribute("src");
        lbImg.alt = "";
        lbImg.removeAttribute("width");
        lbImg.removeAttribute("height");
      }
      if (lbCap) lbCap.textContent = "";
    });
  }

  // 7. Generic multi-facet client-side filtering (Destinations, Discovery Engine, Routes, Equipment, Glossary)
  document.querySelectorAll("[data-filter-root]").forEach(function (container) {
    var items = Array.prototype.slice.call(container.querySelectorAll("[data-filter-item]"));
    var selects = Array.prototype.slice.call(container.querySelectorAll("select[data-filter-key]"));
    var textInput = container.querySelector("input[data-filter-text]");
    var pills = Array.prototype.slice.call(container.querySelectorAll("button[data-filter-pill]"));
    var keyedPills = Array.prototype.slice.call(container.querySelectorAll("button[data-filter-pill-key]"));
    var resetBtn = container.querySelector("[data-filter-reset]");
    var emptyMsg = container.querySelector("[data-filter-empty]");
    var activePill = "all";
    var activeKeyed = {};

    function runFilter() {
      var q = textInput ? window.SKIMO.foldText(textInput.value).trim() : "";
      var visible = 0;
      items.forEach(function (item) {
        var match = true;
        if (activePill !== "all") {
          var pillVal = (item.getAttribute("data-pill") || "").toLowerCase();
          if (pillVal.split("|").indexOf(activePill.toLowerCase()) === -1) match = false;
        }
        Object.keys(activeKeyed).forEach(function (k) {
          var v = activeKeyed[k];
          if (v && v !== "all") {
            var tokens = (item.getAttribute("data-" + k) || "").toLowerCase().split(/\s+/);
            if (tokens.indexOf(v.toLowerCase()) === -1) match = false;
          }
        });
        selects.forEach(function (sel) {
          var key = sel.getAttribute("data-filter-key");
          var val = sel.value;
          if (val && val !== "all") {
            var itemVal = (item.getAttribute("data-" + key) || "").toLowerCase().trim();
            var target = val.toLowerCase().trim();
            var parts = itemVal.split("/").map(function (p) { return p.trim(); });
            if (itemVal !== target && parts.indexOf(target) === -1) match = false;
          }
        });
        if (match && q) {
          var hay = window.SKIMO.foldText(item.getAttribute("data-search") || item.textContent);
          if (hay.indexOf(q) === -1) match = false;
        }
        item.hidden = !match;
        if (match) visible += 1;
      });
      if (emptyMsg) emptyMsg.hidden = visible > 0;
    }

    // Hydrate select filters from URL query parameters (e.g. ?continent=europe&classification=emerging)
    try {
      var urlParams = new URLSearchParams(window.location.search);
      var hadParam = false;
      selects.forEach(function (sel) {
        var key = sel.getAttribute("data-filter-key");
        var paramVal = key ? urlParams.get(key) : null;
        if (paramVal) {
          var lower = paramVal.toLowerCase();
          var matched = Array.prototype.some.call(sel.options, function (o) {
            return o.value.toLowerCase() === lower;
          });
          if (matched) {
            sel.value = lower;
            hadParam = true;
          }
        }
      });
      if (urlParams.get("q") && textInput) {
        textInput.value = urlParams.get("q");
        hadParam = true;
      }
      if (hadParam) runFilter();
    } catch (e) {}

    selects.forEach(function (sel) {
      sel.addEventListener("change", runFilter);
    });
    if (textInput) {
      textInput.addEventListener("input", runFilter);
    }
    pills.forEach(function (pill) {
      pill.addEventListener("click", function () {
        activePill = pill.getAttribute("data-filter-pill") || "all";
        pills.forEach(function (p) {
          p.setAttribute("aria-pressed", p === pill ? "true" : "false");
        });
        runFilter();
      });
    });
    keyedPills.forEach(function (pill) {
      pill.addEventListener("click", function () {
        var k = pill.getAttribute("data-filter-pill-key");
        var v = pill.getAttribute("data-filter-pill-value") || "all";
        if (k) activeKeyed[k] = v;
        keyedPills.forEach(function (p) {
          if (p.getAttribute("data-filter-pill-key") === k) {
            p.setAttribute("aria-pressed", p === pill ? "true" : "false");
          }
        });
        runFilter();
      });
    });
    if (resetBtn) {
      resetBtn.addEventListener("click", function () {
        selects.forEach(function (sel) {
          sel.value = "all";
        });
        if (textInput) textInput.value = "";
        activePill = "all";
        activeKeyed = {};
        pills.forEach(function (p) {
          p.setAttribute("aria-pressed", p.getAttribute("data-filter-pill") === "all" ? "true" : "false");
        });
        keyedPills.forEach(function (p) {
          p.setAttribute("aria-pressed", p.getAttribute("data-filter-pill-value") === "all" ? "true" : "false");
        });
        runFilter();
      });
    }
  });

  // 8. Honest static form handler (contact form integration point)
  document.querySelectorAll("[data-static-form]").forEach(function (form) {
    form.addEventListener("submit", function (event) {
      var configured = form.getAttribute("data-configured") === "true";
      var status = form.querySelector("[data-form-status]");
      var invalid = !form.checkValidity();
      if (invalid) {
        event.preventDefault();
        if (status) {
          status.hidden = false;
          status.className = "form-status form-status--error";
          status.textContent = form.getAttribute("data-error-msg") || "Please check the required fields.";
        }
        return;
      }
      if (!configured) {
        event.preventDefault();
        if (status) {
          status.hidden = false;
          status.className = "form-status";
          status.textContent = form.getAttribute("data-unconfigured-msg") || "No backend configured.";
        }
      }
    });
  });

  // 9. Multilingual GDPR Newsletter Form handler (language-segmented, double opt-in, zero static storage)
  document.querySelectorAll("[data-newsletter-form]").forEach(function (form) {
    form.addEventListener("submit", function (event) {
      var configured = form.getAttribute("data-configured") === "true";
      var status = form.querySelector("[data-form-status]");
      var emailInput = form.querySelector("input[name='email']");
      var consentInput = form.querySelector("input[name='gdpr_consent']");
      var honeypot = form.querySelector("input[name='website_url']");

      function showStatus(msg, variant) {
        if (!status) return;
        status.hidden = false;
        status.className = "form-status" + (variant ? " form-status--" + variant : "");
        status.textContent = msg;
      }

      // Silently ignore bot submissions that fill the hidden honeypot
      if (honeypot && honeypot.value.trim() !== "") {
        event.preventDefault();
        return;
      }

      if (!emailInput || !emailInput.value.trim() || !emailInput.checkValidity()) {
        event.preventDefault();
        showStatus(form.getAttribute("data-msg-email") || "Please enter a valid email address.", "error");
        if (emailInput) emailInput.focus();
        return;
      }

      if (!consentInput || !consentInput.checked) {
        event.preventDefault();
        showStatus(form.getAttribute("data-msg-consent") || "Please confirm GDPR consent.", "error");
        if (consentInput) consentInput.focus();
        return;
      }

      if (!configured) {
        event.preventDefault();
        showStatus(form.getAttribute("data-msg-unconfigured") || "Newsletter service is not connected yet.", "info");
        return;
      }

      // Configured external provider: submit asynchronously with localized double opt-in feedback
      var provider = (form.getAttribute("data-provider") || "").toLowerCase();
      var action = form.getAttribute("action");
      if (action && action !== "#" && typeof window.fetch === "function" && provider !== "form-post") {
        event.preventDefault();
        var submitBtn = form.querySelector("button[type='submit']");
        if (submitBtn) submitBtn.disabled = true;
        showStatus(form.getAttribute("data-msg-submitting") || "Submitting...", "info");

        var formData = new FormData(form);
        formData.delete("website_url");
        fetch(action, {
          method: "POST",
          body: formData,
          headers: { Accept: "application/json" }
        })
          .then(function (resp) {
            if (!resp.ok) throw new Error("HTTP " + resp.status);
            form.reset();
            showStatus(form.getAttribute("data-msg-success") || "Check your inbox to confirm double opt-in.", "success");
          })
          .catch(function () {
            showStatus(form.getAttribute("data-msg-network") || "Subscription could not be completed.", "error");
          })
          .finally(function () {
            if (submitBtn) submitBtn.disabled = false;
          });
      }
    });
  });

  // 10. Footer chat button. The destination is kept encoded so scrapers cannot read it
  // as plain text; this is obfuscation only, since any client that runs the script can decode it.
  document.querySelectorAll("[data-chat-open]").forEach(function (btn) {
    var encoded = [
      59, 4, 121, 90, 52, 94, 46, 49, 76, 57, 91, 127, 74,
      99, 80, 62, 26, 113, 111, 77, 33, 1, 97, 91, 57, 28
    ];
    btn.hidden = false;
    btn.addEventListener("click", function () {
      var target = encoded.map(function (code, i) {
        return String.fromCharCode(code ^ ((i * 29 + 83) & 127));
      }).join("");
      window.open(target, "_blank", "noopener,noreferrer");
    });
  });
})();
