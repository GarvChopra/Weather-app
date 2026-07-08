/**
 * AI Briefing Widget
 * ------------------
 * The first widget every user sees.
 * Calls /api/weather/briefing?role= and renders the daily brief.
 *
 * Usage:
 *   <div data-ap-widget="briefing" data-role="gov" id="ap-briefing"></div>
 */
(function () {
  'use strict';

  function BriefingWidget(element, options) {
    this.el      = typeof element === 'string' ? document.getElementById(element) : element;
    this.role    = (options && options.role)    || this.el.dataset.role    || 'gov';
    this.apiBase = (options && options.apiBase) || this.el.dataset.apiBase || '';
  }

  BriefingWidget.prototype.render = function () {
    var self = this;
    this.el.innerHTML = '<div class="ap-loading">Loading briefing…</div>';

    var params = new URLSearchParams({ role: this.role });
    var lat = this.el.dataset.lat || (window.AP_CONFIG && window.AP_CONFIG.lat);
    var lng = this.el.dataset.lng || (window.AP_CONFIG && window.AP_CONFIG.lng);
    if (lat) params.set('lat', lat);
    if (lng) params.set('lng', lng);

    fetch(this.apiBase + '/api/weather/briefing?' + params.toString())
      .then(function (r) { return r.json(); })
      .then(function (data) {
        if (data.error) throw new Error(data.error);
        self.el.innerHTML = self._html(data);
      })
      .catch(function (err) {
        self.el.innerHTML = '<div class="ap-error">Unable to load briefing: ' + err.message + '</div>';
      });
  };

  BriefingWidget.prototype._html = function (data) {
    var b       = data.briefing || {};
    var level   = (b.alert_level || 'Forecast').toLowerCase();
    var actions = (b.actions || []).slice(0, 3)
      .map(function (a) { return '<li class="ap-action-item">' + a + '</li>'; })
      .join('');

    return [
      '<div class="ap-card ap-briefing ap-briefing--' + level + '">',
      '  <p class="ap-widget-title">Today's briefing</p>',
      '  <div class="ap-row">',
      '    <span class="ap-label">Alert level</span>',
      '    <span class="ap-alert-badge ap-alert-badge--' + level + '">' + (b.alert_level || 'Forecast') + '</span>',
      '  </div>',
      '  <div class="ap-row">',
      '    <span class="ap-label">Highest risk area</span>',
      '    <span class="ap-value">' + (b.priority_area || '—') + '</span>',
      '  </div>',
      '  <div class="ap-row">',
      '    <span class="ap-label">Preparation window</span>',
      '    <span class="ap-value">' + (b.preparation_hours || '—') + 'h remaining</span>',
      '  </div>',
      '  <div class="ap-row">',
      '    <span class="ap-label">Confidence</span>',
      '    <span class="ap-value">' + (b.confidence || 0) + '%</span>',
      '  </div>',
      '  <div style="margin-top:12px">',
      '    <p class="ap-label" style="margin-bottom:4px">Recommended actions</p>',
      '    <ul class="ap-action-list">' + actions + '</ul>',
      '  </div>',
      '</div>',
    ].join('
');
  };

  BriefingWidget.prototype.autoRefresh = function (ms) {
    var self = this;
    this.render();
    setInterval(function () { self.render(); }, ms || 300000);
  };

  window.AP = window.AP || {};
  window.AP.BriefingWidget = BriefingWidget;
})();
