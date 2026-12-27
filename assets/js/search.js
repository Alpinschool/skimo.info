(function () {
  "use strict";

  var app = document.querySelector("[data-search-app]");
  if (!app) return;

  var foldText = window.SKIMO.foldText;
  var localizeDigits = window.SKIMO.localizeDigits;

  var input = app.querySelector("[data-search-input]");
  var scopeSelect = app.querySelector("[data-search-scope]");
  var typeSelect = app.querySelector("[data-search-type]");
  var categorySelect = app.querySelector("[data-search-category]");
  var tagSelect = app.querySelector("[data-search-tag]");
  var countrySelect = app.querySelector("[data-search-country]");
  var rangeSelect = app.querySelector("[data-search-range]");
  var equipmentSelect = app.querySelector("[data-search-equipment]");
  var difficultySelect = app.querySelector("[data-search-difficulty]");
  var sortSelect = app.querySelector("[data-search-sort]");
  var resetBtn = app.querySelector("[data-search-reset]");
  var resultsEl = app.querySelector("[data-search-results]");
  var statusEl = app.querySelector("[data-search-status]");
  var chipsEl = app.querySelector("[data-search-chips]");

  var currentLang = app.getAttribute("data-current-lang") || "en";
  var langUrl = app.getAttribute("data-index-lang");
  var allUrl = app.getAttribute("data-index-all");
  var noResultsText = app.getAttribute("data-no-results") || "No results.";
  var countLabel = app.getAttribute("data-count-label") || "results";
  var loadingText = app.getAttribute("data-loading-text") || "Loading...";
  var allLabel = app.getAttribute("data-all-label") || "All";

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

  // Editions with their own digits also use their own calendar for displayed dates.
  function localizeDate(iso) {
    if (localizeDigits(1) === "1") return iso;
    return new Date(iso + "T00:00:00Z").toLocaleDateString(currentLang, {
      timeZone: "UTC",
      year: "numeric",
      month: "long",
      day: "numeric"
    });
  }

  function populateFacet(selectEl, entries, preserveValue) {
    if (!selectEl) return;
    var prev = preserveValue !== undefined ? preserveValue : selectEl.value;
    selectEl.innerHTML = "";
    var allOpt = document.createElement("option");
    allOpt.value = "all";
    allOpt.textContent = allLabel;
    selectEl.appendChild(allOpt);

    entries
      .sort(function (a, b) {
        return a.label.localeCompare(b.label);
      })
      .forEach(function (entry) {
        var opt = document.createElement("option");
        opt.value = entry.value;
        opt.textContent = entry.label;
        selectEl.appendChild(opt);
      });

    if (prev && Array.prototype.some.call(selectEl.options, function (o) { return o.value === prev; })) {
      selectEl.value = prev;
    } else {
      selectEl.value = "all";
    }
  }

  function hydrateFacets(items, initialParams) {
    var cats = {};
    var tags = {};
    var countries = {};
    var ranges = {};
    var equips = {};

    items.forEach(function (item) {
      if (item.category) {
        cats[item.category] = item.category_label || item.category;
      }
      var tagList = Array.isArray(item.tags) ? item.tags : String(item.tags || "").split(/\s+/);
      tagList.forEach(function (t) {
        var clean = String(t || "").trim();
        if (clean) tags[clean.toLowerCase()] = clean;
      });
      if (item.country) {
        item.country.split("/").forEach(function (c) {
          var clean = c.trim();
          if (clean) countries[clean.toLowerCase()] = clean;
        });
      }
      if (item.mountain_range) {
        ranges[item.mountain_range.toLowerCase()] = item.mountain_range;
      }
      if (item.equipment_type) {
        equips[item.equipment_type] = item.equipment_label || item.equipment_type;
      }
    });

    function toEntries(map) {
      return Object.keys(map).map(function (k) {
        return { value: k, label: map[k] };
      });
    }

    populateFacet(categorySelect, toEntries(cats), initialParams ? initialParams.category : undefined);
    populateFacet(tagSelect, toEntries(tags), initialParams ? initialParams.tag : undefined);
    populateFacet(countrySelect, toEntries(countries), initialParams ? initialParams.country : undefined);
    populateFacet(rangeSelect, toEntries(ranges), initialParams ? initialParams.range : undefined);
    populateFacet(equipmentSelect, toEntries(equips), initialParams ? initialParams.equipment : undefined);
  }

  function scoreItem(item, tokens) {
    var title = foldText(item.title || "");
    var summary = foldText(item.summary || "");
    var tagsStr = foldText(Array.isArray(item.tags) ? item.tags.join(" ") : item.tags || "") + " " + foldText(item.latin_terms || "");
    var discStr = foldText((Array.isArray(item.disciplines) ? item.disciplines.join(" ") : "") + " " + (item.primary_activity || "") + " " + (item.primary_activity_label || ""));
    var geoStr = foldText((item.continent_label || "") + " " + (item.classification_label || "") + " " + (item.country || "") + " " + (item.mountain_range || ""));
    var catStr = foldText((item.category || "") + " " + (item.category_label || "") + " " + (item.equipment_label || ""));
    var content = foldText(item.content || "");
    var score = 0;

    for (var i = 0; i < tokens.length; i++) {
      var tok = tokens[i];
      var hit = false;
      if (title.indexOf(tok) !== -1) {
        score += 12;
        hit = true;
      }
      if (geoStr.indexOf(tok) !== -1) {
        score += 8;
        hit = true;
      }
      if (tagsStr.indexOf(tok) !== -1 || catStr.indexOf(tok) !== -1 || discStr.indexOf(tok) !== -1) {
        score += 6;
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
    if (item.featured) score += 2;
    if (item.editor_pick) score += 1;
    return score;
  }

  function getScopedUrl(scope) {
    if (scope === "lang") return langUrl;
    return allUrl;
  }

  function filterByScope(items, scope) {
    if (scope === "all") return items;
    var target = scope === "lang" ? currentLang : scope;
    return items.filter(function (item) {
      return item.lang === target;
    });
  }

  function renderChips() {
    if (!chipsEl) return;
    var chips = [];
    var pairs = [
      [typeSelect, "type"],
      [categorySelect, "category"],
      [tagSelect, "tag"],
      [countrySelect, "country"],
      [rangeSelect, "range"],
      [equipmentSelect, "equipment"],
      [difficultySelect, "difficulty"]
    ];
    pairs.forEach(function (pair) {
      var sel = pair[0];
      if (sel && sel.value && sel.value !== "all") {
        var opt = sel.options[sel.selectedIndex];
        chips.push({
          key: pair[1],
          label: opt ? opt.textContent : sel.value
        });
      }
    });
    if (chips.length === 0) {
      chipsEl.innerHTML = "";
      return;
    }
    chipsEl.innerHTML = chips
      .map(function (c) {
        return (
          "<button type='button' class='tag-pill' data-clear-facet='" +
          escapeHtml(c.key) +
          "'>" +
          escapeHtml(c.label) +
          " &times;</button>"
        );
      })
      .join("");
    chipsEl.querySelectorAll("[data-clear-facet]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var k = btn.getAttribute("data-clear-facet");
        var map = {
          type: typeSelect,
          category: categorySelect,
          tag: tagSelect,
          country: countrySelect,
          range: rangeSelect,
          equipment: equipmentSelect,
          difficulty: difficultySelect
        };
        if (map[k]) {
          map[k].value = "all";
          render(false);
        }
      });
    });
  }

  var lastScope = null;

  function render(rehydrateFacets, initialParams) {
    var scope = scopeSelect ? scopeSelect.value : "lang";
    var indexUrl = getScopedUrl(scope);

    loadIndex(indexUrl).then(function (rawItems) {
      var scopedItems = filterByScope(rawItems, scope);
      if (rehydrateFacets || scope !== lastScope) {
        hydrateFacets(scopedItems, initialParams);
        lastScope = scope;
      }

      var typeFilter = typeSelect ? typeSelect.value : "all";
      var catFilter = categorySelect ? categorySelect.value : "all";
      var tagFilter = tagSelect ? tagSelect.value : "all";
      var countryFilter = countrySelect ? countrySelect.value : "all";
      var rangeFilter = rangeSelect ? rangeSelect.value : "all";
      var equipFilter = equipmentSelect ? equipmentSelect.value : "all";
      var diffFilter = difficultySelect ? difficultySelect.value : "all";
      var sortBy = sortSelect ? sortSelect.value : "relevance";
      var q = foldText(input ? input.value : "").trim();

      var filtered = scopedItems.filter(function (item) {
        if (typeFilter !== "all" && item.type !== typeFilter) return false;
        if (catFilter !== "all" && item.category !== catFilter) return false;
        if (tagFilter !== "all") {
          var itemTags = (Array.isArray(item.tags) ? item.tags : String(item.tags || "").split(/\s+/)).map(function (t) {
            return String(t).toLowerCase();
          });
          if (itemTags.indexOf(tagFilter.toLowerCase()) === -1) return false;
        }
        if (countryFilter !== "all") {
          if ((item.country || "").toLowerCase().indexOf(countryFilter.toLowerCase()) === -1) return false;
        }
        if (rangeFilter !== "all") {
          if ((item.mountain_range || "").toLowerCase() !== rangeFilter.toLowerCase()) return false;
        }
        if (equipFilter !== "all" && item.equipment_type !== equipFilter) return false;
        if (diffFilter !== "all" && item.difficulty_level !== diffFilter) return false;
        return true;
      });

      var scored;
      if (!q) {
        scored = filtered.map(function (item) {
          return { item: item, score: (item.featured ? 2 : 0) + (item.editor_pick ? 1 : 0) };
        });
      } else {
        var tokens = q.split(/\s+/).filter(Boolean);
        scored = filtered
          .map(function (item) {
            return { item: item, score: scoreItem(item, tokens) };
          })
          .filter(function (entry) {
            return entry.score > 0;
          });
      }

      if (sortBy === "recent") {
        scored.sort(function (a, b) {
          return String(b.item.date || "").localeCompare(String(a.item.date || ""));
        });
      } else if (sortBy === "title") {
        scored.sort(function (a, b) {
          return String(a.item.title || "").localeCompare(String(b.item.title || ""));
        });
      } else {
        scored.sort(function (a, b) {
          if (b.score !== a.score) return b.score - a.score;
          return String(b.item.date || "").localeCompare(String(a.item.date || ""));
        });
      }

      var totalMatched = scored.length;
      var matches = scored.map(function (e) { return e.item; }).slice(0, 50);

      renderChips();
      if (statusEl) {
        statusEl.textContent = window.SKIMO.countText(totalMatched, countLabel);
      }
      if (!resultsEl) return;

      if (matches.length === 0) {
        resultsEl.innerHTML = "<p class='callout'>" + escapeHtml(noResultsText) + "</p>";
        return;
      }

      resultsEl.innerHTML = matches
        .map(function (item) {
          var metaParts = [
            "<span class='badge'>" + escapeHtml(item.type_label || item.type) + "</span>",
            "<span class='badge badge--neutral'>" + escapeHtml((item.lang || "").toUpperCase()) + "</span>"
          ];
          if (item.category_label) metaParts.push("<span>" + escapeHtml(item.category_label) + "</span>");
          if (item.country) metaParts.push("<span>" + escapeHtml(item.country) + "</span>");
          if (item.mountain_range) metaParts.push("<span>" + escapeHtml(item.mountain_range) + "</span>");
          if (item.difficulty_label) metaParts.push("<span class='badge badge--orange'>" + escapeHtml(item.difficulty_label) + "</span>");
          if (item.date) metaParts.push("<span class='tabular'>" + escapeHtml(localizeDate(item.date)) + "</span>");

          var tagsHtml = "";
          if (Array.isArray(item.tags) && item.tags.length > 0) {
            tagsHtml =
              "<div class='search-result__tags'>" +
              item.tags
                .slice(0, 4)
                .map(function (tg) {
                  return (
                    "<button type='button' class='tag-pill' data-pick-tag='" +
                    escapeHtml(String(tg).toLowerCase()) +
                    "'>" +
                    escapeHtml(tg) +
                    "</button>"
                  );
                })
                .join("") +
              "</div>";
          }

          return (
            "<article class='search-result'>" +
            "<div class='card__meta'>" +
            metaParts.join("") +
            "</div>" +
            "<h3><a href='" +
            escapeHtml(item.url) +
            "'>" +
            escapeHtml(item.title) +
            "</a></h3>" +
            "<p>" +
            escapeHtml(item.summary || "") +
            "</p>" +
            tagsHtml +
            "</article>"
          );
        })
        .join("");

      resultsEl.querySelectorAll("[data-pick-tag]").forEach(function (btn) {
        btn.addEventListener("click", function () {
          var tg = btn.getAttribute("data-pick-tag");
          if (tagSelect && tg) {
            tagSelect.value = tg;
            render(false);
          }
        });
      });
    });
  }

  var params = new URLSearchParams(window.location.search);
  var initial = {
    category: params.get("category") || "all",
    tag: params.get("tag") || "all",
    country: params.get("country") || "all",
    range: params.get("range") || "all",
    equipment: params.get("equipment") || "all"
  };

  if (params.get("q") && input) input.value = params.get("q");
  if (params.get("scope") && scopeSelect) scopeSelect.value = params.get("scope");
  if (params.get("type") && typeSelect) typeSelect.value = params.get("type");
  if (params.get("difficulty") && difficultySelect) difficultySelect.value = params.get("difficulty");
  if (params.get("sort") && sortSelect) sortSelect.value = params.get("sort");

  if (input) input.addEventListener("input", function () { render(false); });
  if (scopeSelect) scopeSelect.addEventListener("change", function () { render(true); });
  [typeSelect, categorySelect, tagSelect, countrySelect, rangeSelect, equipmentSelect, difficultySelect, sortSelect].forEach(function (el) {
    if (el) el.addEventListener("change", function () { render(false); });
  });

  if (resetBtn) {
    resetBtn.addEventListener("click", function () {
      if (input) input.value = "";
      if (scopeSelect) scopeSelect.value = "lang";
      [typeSelect, categorySelect, tagSelect, countrySelect, rangeSelect, equipmentSelect, difficultySelect].forEach(function (el) {
        if (el) el.value = "all";
      });
      if (sortSelect) sortSelect.value = "relevance";
      render(true);
    });
  }

  render(true, initial);
})();
