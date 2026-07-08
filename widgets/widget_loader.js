/**
 * AreaPulse Widget Auto-Loader
 *
 * Scans the page for [data-ap-widget] elements and initialises
 * the matching widget class from the AP global namespace.
 *
 * Include this once per page AFTER all widget scripts.
 */
(function () {
  'use strict';

  var WIDGET_MAP = {
    'briefing':     'BriefingWidget',
    'impact':       'ImpactWidget',
    'action':       'ActionWidget',
    'alert':        'AlertWidget',
    'preparedness': 'PreparednessWidget',
    'hazard-map':   'HazardMapWidget',
  };

  function init() {
    window.AP = window.AP || {};

    var elements = document.querySelectorAll('[data-ap-widget]');
    elements.forEach(function (el) {
      var name  = el.dataset.apWidget;
      var klass = WIDGET_MAP[name];
      if (!klass || !window.AP[klass]) {
        console.warn('[AreaPulse] Widget not loaded: ' + name);
        return;
      }
      var widget = new window.AP[klass](el, {
        role:    el.dataset.role    || 'gov',
        apiBase: el.dataset.apiBase || '',
      });
      widget.render();
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
