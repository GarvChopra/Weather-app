/**
 * Hazard Map Widget
 * -----------------
 * Interactive Leaflet map with risk-coloured area circles.
 * Leaflet must be loaded before this widget.
 *
 * Usage:
 *   <link  rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css">
 *   <script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js"></script>
 *   <div data-ap-widget="hazard-map" data-role="gov"
 *        id="ap-map" style="height:360px"></div>
 */
(function () {
  'use strict';

  var ALERT_COLORS = {
    'Emergency': '#E24B4A',
    'Warning':   '#EDA100',
    'Watch':     '#378ADD',
    'Forecast':  '#B4B2A9',
  };

  function getAlertLevel(score) {
    if (score >= 75) return 'Emergency';
    if (score >= 50) return 'Warning';
    if (score >= 25) return 'Watch';
    return 'Forecast';
  }

  function HazardMapWidget(element, options) {
    this.el      = typeof element === 'string' ? document.getElementById(element) : element;
    this.role    = (options && options.role)    || this.el.dataset.role    || 'gov';
    this.apiBase = (options && options.apiBase) || this.el.dataset.apiBase || '';
    this._map    = null;
    this._circles = [];
  }

  HazardMapWidget.prototype.render = function () {
    if (typeof L === 'undefined') {
      this.el.innerHTML = '<div class="ap-error">Leaflet not loaded. Add Leaflet CSS and JS before this widget.</div>';
      return;
    }

    var self = this;

    // Init map once
    if (!this._map) {
      this._map = L.map(this.el, { zoomControl: true }).setView([28.6139, 77.2090], 11);
      L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap contributors',
        opacity: 0.7,
      }).addTo(this._map);
    }

    fetch(this.apiBase + '/api/weather/briefing?role=' + this.role)
      .then(function (r) { return r.json(); })
      .then(function (data) {
        var areas = (data.briefing && data.briefing.areas) || [];
        self._renderAreas(areas);
      })
      .catch(function (err) {
        console.warn('[AreaPulse HazardMap] ' + err.message);
      });
  };

  HazardMapWidget.prototype._renderAreas = function (areas) {
    var self = this;

    // Remove old circles
    this._circles.forEach(function (c) { c.remove(); });
    this._circles = [];

    areas.forEach(function (area) {
      if (!area.lat || !area.lng) return;
      var level  = getAlertLevel(area.risk || 0);
      var color  = ALERT_COLORS[level];
      var radius = 600 + (area.risk || 0) * 8;

      var circle = L.circle([area.lat, area.lng], {
        radius:      radius,
        color:       color,
        fillColor:   color,
        fillOpacity: 0.35,
        weight:      1,
      }).addTo(self._map);

      circle.bindPopup([
        '<b>' + area.area + '</b>',
        'Risk: ' + (area.risk || 0) + '/100',
        'Alert: ' + level,
        area.time_to_impact_mins < 999
          ? 'Impact in: ' + Math.round(area.time_to_impact_mins) + ' min'
          : '',
      ].filter(Boolean).join('<br>'));

      self._circles.push(circle);
    });
  };

  HazardMapWidget.prototype.autoRefresh = function (ms) {
    var self = this;
    this.render();
    setInterval(function () { self.render(); }, ms || 300000);
  };

  window.AP = window.AP || {};
  window.AP.HazardMapWidget = HazardMapWidget;
})();
