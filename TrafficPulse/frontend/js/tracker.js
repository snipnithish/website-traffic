/**
 * TrafficPulse tracker.js — full implementation in task 6.2
 *
 * Reads website_id from this script's own src query parameter,
 * collects visit metadata, and POSTs to /api/track on page unload.
 */
(function () {
  "use strict";

  // Locate this script element to read the website_id query param
  var scriptEl = document.currentScript ||
    (function () {
      var scripts = document.getElementsByTagName("script");
      return scripts[scripts.length - 1];
    }());

  var src = (scriptEl && scriptEl.src) || "";
  var websiteId = new URL(src, location.href).searchParams.get("id") || "";

  if (!websiteId) {
    return; // Nothing to track without a website ID
  }

  // Placeholder — full data collection implemented in task 6.2
  window.addEventListener("beforeunload", function () {
    // stub
  });
}());
