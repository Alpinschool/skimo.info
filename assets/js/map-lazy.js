(function () {
  "use strict";

  var minimaps = Array.prototype.slice.call(document.querySelectorAll("[data-skimo-minimap]"));
  if (!minimaps.length) return;

  var currentScript =
    document.currentScript || document.querySelector("script[data-leaflet-js][data-map-js]");
  if (!currentScript) return;

  var leafletCssUrl = currentScript.getAttribute("data-leaflet-css");
  var leafletJsUrl = currentScript.getAttribute("data-leaflet-js");
  var mapJsUrl = currentScript.getAttribute("data-map-js");
  if (!leafletJsUrl || !mapJsUrl) return;

  var bundlePromise = null;

  function loadStylesheet(href) {
    if (!href) return Promise.resolve();
    if (document.querySelector('link[rel="stylesheet"][href="' + href + '"]')) {
      return Promise.resolve();
    }
    return new Promise(function (resolve) {
      var link = document.createElement("link");
      link.rel = "stylesheet";
      link.href = href;
      link.onload = resolve;
      link.onerror = resolve;
      document.head.appendChild(link);
    });
  }

  function loadScript(src) {
    return new Promise(function (resolve, reject) {
      var existing = document.querySelector('script[src="' + src + '"]');
      if (existing && existing.getAttribute("data-loaded") === "true") {
        resolve();
        return;
      }
      var script = document.createElement("script");
      script.src = src;
      script.defer = true;
      script.onload = function () {
        script.setAttribute("data-loaded", "true");
        resolve();
      };
      script.onerror = function () {
        reject(new Error("Failed to load " + src));
      };
      document.head.appendChild(script);
    });
  }

  function loadLeafletBundle() {
    if (bundlePromise) return bundlePromise;
    var cssReady = loadStylesheet(leafletCssUrl);
    var jsReady =
      typeof window.L !== "undefined" ? Promise.resolve() : loadScript(leafletJsUrl);

    bundlePromise = Promise.all([cssReady, jsReady])
      .then(function () {
        if (window.SkimoMap && typeof window.SkimoMap.initMinimap === "function") {
          return;
        }
        return loadScript(mapJsUrl);
      })
      .catch(function (err) {
        bundlePromise = null;
        throw err;
      });

    return bundlePromise;
  }

  function activateMinimap(el) {
    if (
      !el ||
      el.getAttribute("data-map-initialized") === "true" ||
      el.getAttribute("data-map-loading") === "true"
    ) {
      return;
    }
    el.setAttribute("data-map-loading", "true");
    el.setAttribute("aria-busy", "true");

    loadLeafletBundle()
      .then(function () {
        if (window.SkimoMap && typeof window.SkimoMap.initMinimap === "function") {
          window.SkimoMap.initMinimap(el);
        }
      })
      .catch(function () {
        el.removeAttribute("data-map-loading");
        el.removeAttribute("aria-busy");
      });
  }

  if ("IntersectionObserver" in window) {
    var observer = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            observer.unobserve(entry.target);
            activateMinimap(entry.target);
          }
        });
      },
      { rootMargin: "250px 0px", threshold: 0.01 }
    );

    minimaps.forEach(function (el) {
      observer.observe(el);
      el.addEventListener(
        "click",
        function () {
          observer.unobserve(el);
          activateMinimap(el);
        },
        { once: true }
      );
    });
  } else {
    minimaps.forEach(activateMinimap);
  }
})();
