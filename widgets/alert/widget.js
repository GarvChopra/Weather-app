/**
 * Alert Widget
 * ------------
 * Forecast → Watch → Warning → Emergency progression.
 * Only shows alerts that require action.
 *
 * Usage:
 *   <div data-ap-widget="alert" data-role="gov" id="ap-alert"></div>
 */
(function () {
  'use strict';

  var LEVEL_ORDER = ['Forecast', 'Watch', 'Warning', 'Emergency'];
  var LEVEL_DESC  = {
    'Forecast':  'Conditions developing. Monitor closely.',
    'Watch':     'Conditions building. Prepare teams.',
    'Warning':   'Imminent threat. Deploy now.',
    'Emergency': 'Active disaster. All hands on deck.',
  };

  function AlertWidget(element, options) {
    this.el      = typeof element === 'string' ? document.getElementById(element) : element;
    this.role    = (options && options.role)    || this.el.dataset.role    || 'gov';
    this.apiBase = (options && options.apiBase) || this.el.dataset.apiBase || '';
  }

  AlertWidget.prototype.render = function () {
    var self = this;
    this.el.innerHTML = '<div class="ap-loading">Loading alerts…</div>';
    var params = new URLSearchParams({ role: this.role });
    fetch(this.apiBase + '/api/weather/briefing?' + params.toString())
      .then(function (r) { return r.json(); })
      .then(function (data) {
        if (data.error) throw new Error(data.error);
        var b = data.briefing || {};
        self.el.innerHTML = self._html(b);
      })
      .catch(function () {
        self.el.innerHTML = '<div class="ap-error">Alert data unavailable</div>';
      });
  };

  AlertWidget.prototype._html = function (b) {
    var level = b.alert_level || 'Forecast';
    var lvl   = level.toLowerCase();
    var idx   = LEVEL_ORDER.indexOf(level);

    var steps = LEVEL_ORDER.map(function (l, i) {
      var active  = i <= idx;
      var current = i === idx;
      return [
        '<div style="flex:1;text-align:center">',
        '  <div style="width:10px;height:10px;border-radius:50%;margin:0 auto 4px;',
        current ? 'background:#E24B4A' : active ? 'background:#d3d1c7' : 'background:#f1f0ee',
        '"></div>',
        '  <div style="font-size:11px;color:' + (current ? '#E24B4A' : '#898781') + ';font-weight:' + (current ? '500' : '400') + '">' + l + '</div>',
        '</div>',
      ].join('');
    }).join('');

    return [
      '<div class="ap-card">',
      '  <p class="ap-widget-title">Alert status</p>',
      '  <div style="display:flex;align-items:center;gap:0;margin-bottom:12px">' + steps + '</div>',
      '  <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:8px">',
      '    <span class="ap-alert-badge ap-alert-badge--' + lvl + '">' + level + '</span>',
      '    <span class="ap-muted">' + (b.confidence || 0) + '% confidence</span>',
      '  </div>',
      '  <p style="font-size:13px;color:#52514e;margin:0">' + (LEVEL_DESC[level] || '') + '</p>',
      b.priority_area ? '  <p class="ap-muted" style="margin-top:6px">Area: ' + b.priority_area + '</p>' : '',
      '</div>',
    ].join('
');
  };

  AlertWidget.prototype.autoRefresh = function (ms) {
    var self = this;
    this.render();
    setInterval(function () { self.render(); }, ms || 300000);
  };

  window.AP = window.AP || {};
  window.AP.AlertWidget = AlertWidget;
})();
