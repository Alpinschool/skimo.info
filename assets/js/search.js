(function () {
  "use strict";

  var app = document.querySelector("[data-search-app]");
  if (!app) return;

  var input = app.querySelector("[data-search-input]");
  var scopeSelect = app.querySelector("[data-search-scope]");
  var typeSelect = app.querySelector("[data-search-type]");
  var resultsEl = app.querySelector("[data-search-results]");
  var statusEl = app.querySelector("[data-search-status]");

  var langUrl = app.getAttribute("data-index-lang");
  var allUrl = app.getAttribute("data-index-all");
  var noResultsText = app.getAttribute("data-no-results") || "No results.";
  var countLabel = app.getAttribute("data-count-label") || "results";
  var loadingText = app.getAttribute("data-loading-text") || "Loading...";

  var cache = {};

  function loadIndex(url) {
    if (cache[url]) return Promise.resolve(cache[url]);
    if (statusEl) statusEl.textContent = loadingText;
    return fetch(url)
      .then(function (r) {
        return r.json();
      })
      .then(function (data) {
        cache[url] = Array.isArray(data) ? data : [];
        return cache[url];
      })
      .catch(function () {
        return [];
      });
  }

  function escapeHtml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function scoreItem(item, tokens) {
    var title = (item.title || "").toLowerCase();
    var summary = (item.summary || "").toLowerCase();
    var tags = (item.tags || "").toLowerCase();
    var content = (item.content || "").toLowerCase();
    var score = 0;
    for (var i = 0; i < tokens.length; i++) {
      var tok = tokens[i];
      var hit = false;
      if (title.indexOf(tok) !== -1) {
        score += 10;
        hit = true;
      }
      if (tags.indexOf(tok) !== -1) {
        score += 5;
        hit = true;
      }
      if (summary.indexOf(tok) !== -1) {
        score += 4;
        hit = true;
      }
      if (content.indexOf(tok) !== -1) {
        score += 1;
        hit = true;
      }
      if (!hit) return 0;
    }
    return score;
  }

  function render() {
    var scope = scopeSelect ? scopeSelect.value : "lang";
    var typeFilter = typeSelect ? typeSelect.value : "all";
    var q = (input ? input.value : "").trim().toLowerCase();
    var indexUrl = scope === "all" ? allUrl : langUrl;

    loadIndex(indexUrl).then(function (items) {
      var filtered = items.filter(function (item) {
        if (typeFilter !== "all" && item.type !== typeFilter) return false;
        return true;
      });

      var matches;
      if (!q) {
        matches = filtered.slice(0, 30);
      } else {
        var tokens = q.split(/\s+/).filter(Boolean);
        matches = filtered
          .map(function (item) {
            return { item: item, score: scoreItem(item, tokens) };
          })
          .filter(function (entry) {
            return entry.score > 0;
          })
          .sort(function (a, b) {
            return b.score - a.score;
          })
          .map(function (entry) {
            return entry.item;
          })
          .slice(0, 40);
      }

      if (statusEl) {
        statusEl.textContent = matches.length + " " + countLabel;
      }
      if (!resultsEl) return;

      if (matches.length === 0) {
        resultsEl.innerHTML = "<p class=\"callout\">" + escapeHtml(noResultsText) + "</p>";
        return;
      }

      resultsEl.innerHTML = matches
        .map(function (item) {
          var meta =
            "<div class=\"card__meta\">" +
            "<span class=\"badge\">" + escapeHtml(item.type_label || item.type) + "</span>" +
            "<span class=\"badge badge--neutral\">" + escapeHtml((item.lang || "").toUpperCase()) + "</span>" +
            (item.category ? "<span>" + escapeHtml(item.category) + "</span>" : "") +
            "</div>";
          return (
            "<article class=\"search-result\">" +
            meta +
            "<h3><a href=\"" + escapeHtml(item.url) + "\">" + escapeHtml(item.title) + "</a></h3>" +
            "<p>" + escapeHtml(item.summary || "") + "</p>" +
            "</article>"
          );
        })
        .join("");
    });
  }

  var params = new URLSearchParams(window.location.search);
  if (params.get("q") && input) {
    input.value = params.get("q");
  }
  if (params.get("scope") && scopeSelect) {
    scopeSelect.value = params.get("scope");
  }

  if (input) input.addEventListener("input", render);
  if (scopeSelect) scopeSelect.addEventListener("change", render);
  if (typeSelect) typeSelect.addEventListener("change", render);

  render();
})();
