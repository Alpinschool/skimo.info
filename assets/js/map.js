(function () {
  "use strict";

  if (typeof window.L === "undefined") return;
  var L = window.L;
  var localizeDigits = window.SKIMO.localizeDigits;
  var forwardArrow = document.documentElement.dir === "rtl" ? "&larr;" : "&rarr;";

  function escapeHtml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function formatCoords(lat, lng) {
    var latDir = lat >= 0 ? "N" : "S";
    var lngDir = lng >= 0 ? "E" : "W";
    return Math.abs(lat).toFixed(4) + "\u00b0 " + latDir + ", " + Math.abs(lng).toFixed(4) + "\u00b0 " + lngDir;
  }

  function makePinIcon(type) {
    var isRoute = type === "route";
    var cls = isRoute ? "skimo-pin skimo-pin--route" : "skimo-pin skimo-pin--destination";
    var fill = isRoute ? "#b84414" : "#0e5470";
    var inner = isRoute
      ? "<path d='M12 7l4 9H8l4-9z' fill='#ffffff'/>"
      : "<circle cx='12' cy='11' r='3.6' fill='#ffffff'/>";
    var svg =
      "<svg xmlns='http://www.w3.org/2000/svg' width='28' height='36' viewBox='0 0 24 32' aria-hidden='true'>" +
      "<path d='M12 1C6.2 1 1.5 5.7 1.5 11.5c0 7.7 10.5 19.5 10.5 19.5s10.5-11.8 10.5-19.5C22.5 5.7 17.8 1 12 1z' fill='" +
      fill +
      "' stroke='#ffffff' stroke-width='1.5'/>" +
      inner +
      "</svg>";
    return L.divIcon({
      className: cls,
      html: svg,
      iconSize: [28, 36],
      iconAnchor: [14, 35],
      popupAnchor: [0, -32]
    });
  }

  function createTileLayers(osmUrl, topoUrl) {
    var osm = L.tileLayer(osmUrl || "https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 18,
      attribution: "&copy; <a href='https://www.openstreetmap.org/copyright' rel='noopener'>OpenStreetMap</a> contributors"
    });
    var topo = L.tileLayer(topoUrl || "https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png", {
      maxZoom: 17,
      attribution:
        "Map data: &copy; <a href='https://www.openstreetmap.org/copyright' rel='noopener'>OpenStreetMap</a> contributors, SRTM | Map style: &copy; <a href='https://opentopomap.org' rel='noopener'>OpenTopoMap</a> (CC-BY-SA)"
    });
    return { osm: osm, topo: topo };
  }

  // 1. Full Global Destination & Route Map
  var app = document.querySelector("[data-skimo-map]");
  if (app) {
    var canvas = app.querySelector("[data-map-canvas]");
    var listEl = app.querySelector("[data-map-list]");
    var statusEl = app.querySelector("[data-map-status]");
    var typeSelect = app.querySelector("[data-map-filter='type']");
    var continentSelect = app.querySelector("[data-map-filter='continent']");
    var classSelect = app.querySelector("[data-map-filter='classification']");
    var countrySelect = app.querySelector("[data-map-filter='country']");
    var rangeSelect = app.querySelector("[data-map-filter='range']");
    var diffSelect = app.querySelector("[data-map-filter='difficulty']");
    var searchInput = app.querySelector("[data-map-search]");
    var gpxCheckbox = app.querySelector("[data-map-gpx-only]");
    var fitBtn = app.querySelector("[data-map-fit]");
    var resetBtn = app.querySelector("[data-map-reset]");
    var baseButtons = Array.prototype.slice.call(app.querySelectorAll("[data-map-baselayer]"));

    var labels = {
      destination: app.getAttribute("data-label-destination") || "Destination",
      route: app.getAttribute("data-label-route") || "Route",
      elevation: app.getAttribute("data-label-elevation") || "Elevation",
      vertical: app.getAttribute("data-label-vertical") || "Vertical Gain",
      difficulty: app.getAttribute("data-label-difficulty") || "Difficulty",
      season: app.getAttribute("data-label-season") || "Season",
      coords: app.getAttribute("data-label-coords") || "Coordinates",
      source: app.getAttribute("data-label-source") || "Source",
      open: app.getAttribute("data-label-open") || "Open profile",
      gpx: app.getAttribute("data-label-gpx") || "Download verified GPX",
      noGpx: app.getAttribute("data-label-no-gpx") || "No verified GPX attached",
      count: app.getAttribute("data-label-count") || "locations shown",
      empty: app.getAttribute("data-label-empty") || "No locations match the selected filters."
    };

    var map = L.map(canvas, {
      center: [28.0, 15.0],
      zoom: 2,
      minZoom: 2,
      scrollWheelZoom: true
    });

    var layers = createTileLayers(app.getAttribute("data-osm-url"), app.getAttribute("data-topo-url"));
    var activeBase = "osm";
    layers.osm.addTo(map);

    baseButtons.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var next = btn.getAttribute("data-map-baselayer");
        if (!next || next === activeBase || !layers[next]) return;
        map.removeLayer(layers[activeBase]);
        layers[next].addTo(map);
        activeBase = next;
        baseButtons.forEach(function (b) {
          b.setAttribute("aria-pressed", b === btn ? "true" : "false");
        });
      });
    });

    var markerLayer = L.layerGroup().addTo(map);
    var allItems = [];
    var markersById = {};
    var activeVisibleMarkers = [];

    function buildPopupHtml(item) {
      var badgeClass = item.type === "route" ? "badge badge--orange" : "badge";
      var clsBadge = item.classification_label
        ? " <span class='badge " + escapeHtml(item.classification_badge || "badge--neutral") + "'>" + escapeHtml(item.classification_label) + "</span>"
        : "";
      var actBadge = item.primary_activity_label
        ? " <span class='badge " + escapeHtml(item.primary_activity_badge || "badge--teal") + "'>" + escapeHtml(item.primary_activity_label) + "</span>"
        : "";
      var gpxHtml = "";
      if (item.type === "route") {
        if (item.gpx_verified && item.gpx_file) {
          gpxHtml =
            "<p class='map-popup__gpx'><a class='btn btn--outline btn--sm' href='" +
            escapeHtml(item.gpx_file) +
            "' download>" +
            escapeHtml(labels.gpx) +
            "</a></p>";
        } else {
          gpxHtml = "<p class='map-popup__note'>" + escapeHtml(labels.noGpx) + "</p>";
        }
      }
      var metaRows = [];
      if (item.elevation) metaRows.push("<strong>" + escapeHtml(labels.elevation) + ":</strong> " + escapeHtml(item.elevation));
      if (item.vertical_gain) metaRows.push("<strong>" + escapeHtml(labels.vertical) + ":</strong> " + escapeHtml(item.vertical_gain));
      if (item.difficulty) metaRows.push("<strong>" + escapeHtml(labels.difficulty) + ":</strong> " + escapeHtml(item.difficulty));
      if (item.season) metaRows.push("<strong>" + escapeHtml(labels.season) + ":</strong> " + escapeHtml(item.season));
      metaRows.push(
        "<strong>" +
          escapeHtml(labels.coords) +
          ":</strong> <span class='tabular'>" +
          escapeHtml(formatCoords(item.latitude, item.longitude)) +
          "</span>"
      );
      if (item.coordinates_source) {
        metaRows.push("<strong>" + escapeHtml(labels.source) + ":</strong> " + escapeHtml(item.coordinates_source));
      }

      return (
        "<div class='map-popup'>" +
        "<div class='map-popup__head'><span class='" +
        badgeClass +
        "'>" +
        escapeHtml(item.type_label || (item.type === "route" ? labels.route : labels.destination)) +
        "</span>" +
        clsBadge +
        actBadge +
        " <span>" +
        escapeHtml(item.country) +
        "</span></div>" +
        "<h3 class='map-popup__title'><a href='" +
        escapeHtml(item.url) +
        "'>" +
        escapeHtml(item.title) +
        "</a></h3>" +
        (item.mountain_range ? "<p class='map-popup__range'>" + escapeHtml(item.mountain_range) + "</p>" : "") +
        "<ul class='map-popup__meta'><li>" +
        metaRows.join("</li><li>") +
        "</li></ul>" +
        gpxHtml +
        "<div class='map-popup__actions'><a class='btn btn--primary btn--sm' href='" +
        escapeHtml(item.url) +
        "'>" +
        escapeHtml(labels.open) +
        " " + forwardArrow + "</a></div>" +
        "</div>"
      );
    }

    function populateSelect(selectEl, values) {
      if (!selectEl) return;
      var firstOpt = selectEl.options[0];
      selectEl.innerHTML = "";
      if (firstOpt) selectEl.appendChild(firstOpt);
      values.sort(function (a, b) {
        return a.localeCompare(b);
      });
      values.forEach(function (val) {
        var opt = document.createElement("option");
        opt.value = val;
        opt.textContent = val;
        selectEl.appendChild(opt);
      });
    }

    function fitVisible() {
      if (activeVisibleMarkers.length === 0) return;
      var group = L.featureGroup(activeVisibleMarkers);
      map.fitBounds(group.getBounds().pad(0.18), { maxZoom: 11 });
    }

    function render(shouldFit) {
      var typeVal = typeSelect ? typeSelect.value : "all";
      var continentVal = continentSelect ? continentSelect.value : "all";
      var classVal = classSelect ? classSelect.value : "all";
      var countryVal = countrySelect ? countrySelect.value : "all";
      var rangeVal = rangeSelect ? rangeSelect.value : "all";
      var diffVal = diffSelect ? diffSelect.value : "all";
      var gpxOnly = gpxCheckbox ? gpxCheckbox.checked : false;
      var q = searchInput ? searchInput.value.trim().toLowerCase() : "";

      var filtered = allItems.filter(function (item) {
        if (typeVal !== "all" && item.type !== typeVal) return false;
        if (continentVal !== "all" && (item.continent || "").toLowerCase() !== continentVal.toLowerCase()) return false;
        if (classVal !== "all" && (item.classification || "").toLowerCase() !== classVal.toLowerCase()) return false;
        if (countryVal !== "all") {
          var targetCountry = countryVal.toLowerCase();
          var countryTokens = String(item.country || "")
            .split("/")
            .map(function (p) { return p.trim().toLowerCase(); });
          if (countryTokens.indexOf(targetCountry) === -1) return false;
        }
        if (rangeVal !== "all" && item.mountain_range.toLowerCase() !== rangeVal.toLowerCase()) return false;
        if (diffVal !== "all" && item.difficulty_level !== diffVal) return false;
        if (gpxOnly && !(item.gpx_verified && item.gpx_file)) return false;
        if (q) {
          var hay = (
            item.title +
            " " +
            (item.continent_label || "") +
            " " +
            (item.classification_label || "") +
            " " +
            item.country +
            " " +
            item.mountain_range +
            " " +
            item.region +
            " " +
            item.summary +
            " " +
            item.difficulty
          ).toLowerCase();
          if (hay.indexOf(q) === -1) return false;
        }
        return true;
      });

      markerLayer.clearLayers();
      markersById = {};
      activeVisibleMarkers = [];

      filtered.forEach(function (item) {
        var marker = L.marker([item.latitude, item.longitude], {
          icon: makePinIcon(item.type),
          title: item.title,
          alt: item.title
        });
        marker.bindPopup(buildPopupHtml(item), { maxWidth: 320 });
        marker.addTo(markerLayer);
        markersById[item.id] = marker;
        activeVisibleMarkers.push(marker);
      });

      if (statusEl) {
        statusEl.textContent = localizeDigits(filtered.length) + " " + labels.count;
      }

      if (listEl) {
        if (filtered.length === 0) {
          listEl.innerHTML = "<p class='callout'>" + escapeHtml(labels.empty) + "</p>";
        } else {
          listEl.innerHTML = filtered
            .map(function (item) {
              var badgeClass = item.type === "route" ? "badge badge--orange" : "badge";
              var clsBadge = item.classification_label
                ? "<span class='badge " + escapeHtml(item.classification_badge || "badge--neutral") + "'>" + escapeHtml(item.classification_label) + "</span>"
                : "";
              var actBadge = item.primary_activity_label
                ? "<span class='badge " + escapeHtml(item.primary_activity_badge || "badge--teal") + "'>" + escapeHtml(item.primary_activity_label) + "</span>"
                : "";
              var gpxTag =
                item.type === "route"
                  ? item.gpx_verified && item.gpx_file
                    ? "<a class='badge' href='" + escapeHtml(item.gpx_file) + "' download>GPX</a>"
                    : ""
                  : "";
              return (
                "<article class='map-list-item' data-map-item-id='" +
                escapeHtml(item.id) +
                "'>" +
                "<div class='card__meta'>" +
                "<span class='" +
                badgeClass +
                "'>" +
                escapeHtml(item.type_label) +
                "</span>" +
                clsBadge +
                actBadge +
                "<span>" +
                escapeHtml(item.country) +
                "</span>" +
                gpxTag +
                "</div>" +
                "<h3><button type='button' class='map-list-item__focus' data-focus-id='" +
                escapeHtml(item.id) +
                "'>" +
                escapeHtml(item.title) +
                "</button></h3>" +
                "<p class='map-list-item__meta'>" +
                escapeHtml(item.mountain_range) +
                (item.elevation ? " &middot; " + escapeHtml(item.elevation) : "") +
                "</p>" +
                "<p class='map-list-item__coords tabular'>" +
                escapeHtml(formatCoords(item.latitude, item.longitude)) +
                "</p>" +
                "<div class='map-list-item__actions'>" +
                "<a href='" +
                escapeHtml(item.url) +
                "'>" +
                escapeHtml(labels.open) +
                " " + forwardArrow + "</a>" +
                "</div>" +
                "</article>"
              );
            })
            .join("");

          listEl.querySelectorAll("[data-focus-id]").forEach(function (btn) {
            btn.addEventListener("click", function () {
              var id = btn.getAttribute("data-focus-id");
              var m = markersById[id];
              if (m) {
                map.setView(m.getLatLng(), Math.max(map.getZoom(), 9), { animate: true });
                m.openPopup();
              }
            });
          });
        }
      }

      if (shouldFit && activeVisibleMarkers.length > 0) {
        fitVisible();
      }
    }

    var mapUrl = app.getAttribute("data-map-url");
    fetch(mapUrl)
      .then(function (r) {
        return r.json();
      })
      .then(function (data) {
        allItems = Array.isArray(data) ? data : [];

        var countries = [];
        var ranges = [];
        allItems.forEach(function (item) {
          if (item.country) {
            item.country.split("/").forEach(function (part) {
              var c = part.trim();
              if (c && countries.indexOf(c) === -1) countries.push(c);
            });
          }
          if (item.mountain_range && ranges.indexOf(item.mountain_range) === -1) {
            ranges.push(item.mountain_range);
          }
        });
        populateSelect(countrySelect, countries);
        populateSelect(rangeSelect, ranges);

        var params = new URLSearchParams(window.location.search);
        if (params.get("type") && typeSelect) typeSelect.value = params.get("type");
        if (params.get("continent") && continentSelect) continentSelect.value = params.get("continent");
        if (params.get("classification") && classSelect) classSelect.value = params.get("classification");
        if (params.get("country") && countrySelect) countrySelect.value = params.get("country");
        if (params.get("range") && rangeSelect) rangeSelect.value = params.get("range");
        if (params.get("difficulty") && diffSelect) diffSelect.value = params.get("difficulty");
        if (params.get("q") && searchInput) searchInput.value = params.get("q");

        render(true);

        var focusId = params.get("focus");
        if (focusId && markersById[focusId]) {
          var m = markersById[focusId];
          map.setView(m.getLatLng(), 9);
          m.openPopup();
        }
      })
      .catch(function () {
        if (statusEl) statusEl.textContent = labels.empty;
      });

    [typeSelect, continentSelect, classSelect, countrySelect, rangeSelect, diffSelect].forEach(function (sel) {
      if (sel) sel.addEventListener("change", function () { render(true); });
    });
    if (searchInput) searchInput.addEventListener("input", function () { render(false); });
    if (gpxCheckbox) gpxCheckbox.addEventListener("change", function () { render(true); });
    if (fitBtn) fitBtn.addEventListener("click", fitVisible);
    if (resetBtn) {
      resetBtn.addEventListener("click", function () {
        if (typeSelect) typeSelect.value = "all";
        if (continentSelect) continentSelect.value = "all";
        if (classSelect) classSelect.value = "all";
        if (countrySelect) countrySelect.value = "all";
        if (rangeSelect) rangeSelect.value = "all";
        if (diffSelect) diffSelect.value = "all";
        if (searchInput) searchInput.value = "";
        if (gpxCheckbox) gpxCheckbox.checked = false;
        render(true);
      });
    }
  }

  // 2. Embedded Mini-Map on Destination & Route detail pages
  function initMinimap(el) {
    if (!el || el.getAttribute("data-map-initialized") === "true") return;
    var lat = parseFloat(el.getAttribute("data-lat"));
    var lng = parseFloat(el.getAttribute("data-lng"));
    if (isNaN(lat) || isNaN(lng)) return;

    el.setAttribute("data-map-initialized", "true");
    el.removeAttribute("aria-busy");

    var placeholder = el.querySelector(".minimap-placeholder");
    if (placeholder && placeholder.parentNode === el) {
      el.removeChild(placeholder);
    }

    var title = el.getAttribute("data-title") || "";
    var type = el.getAttribute("data-type") || "destination";
    var coordLabel = el.getAttribute("data-coord-label") || "";
    var osmUrl = el.getAttribute("data-osm-url");
    var topoUrl = el.getAttribute("data-topo-url");

    var mini = L.map(el, {
      center: [lat, lng],
      zoom: 9,
      scrollWheelZoom: false
    });
    var miniLayers = createTileLayers(osmUrl, topoUrl);
    miniLayers.topo.addTo(mini);
    L.control.layers({ OpenTopoMap: miniLayers.topo, OpenStreetMap: miniLayers.osm }).addTo(mini);

    var marker = L.marker([lat, lng], {
      icon: makePinIcon(type),
      title: title,
      alt: title
    }).addTo(mini);

    marker.bindPopup(
      "<div class='map-popup'><strong>" +
        escapeHtml(title) +
        "</strong>" +
        (coordLabel ? "<br><span>" + escapeHtml(coordLabel) + "</span>" : "") +
        "<br><span class='tabular'>" +
        escapeHtml(formatCoords(lat, lng)) +
        "</span></div>"
    );
  }

  window.SkimoMap = {
    initMinimap: initMinimap
  };

  document.querySelectorAll("[data-skimo-minimap]").forEach(function (el) {
    if (el.getAttribute("data-map-lazy") === "true") return;
    initMinimap(el);
  });
})();
