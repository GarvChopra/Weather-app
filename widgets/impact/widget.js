/**
 * Impact Widget
 * -------------
 * Role-adaptive. Gov: infrastructure. NGO: humanitarian.
 *
 * Usage:
 *   <div data-ap-widget="impact" data-role="gov" id="ap-impact"></div>
 */
(function () {
  'use strict';

  function ImpactWidget(element, options) {
    this.el      = typeof element === 'string' ? document.getElementById(element) : element;
    this.role    = (options && options.role)    || this.el.dataset.role    || 'gov';
    this.apiBase = (options && options.apiBase) || this.el.dataset.apiBase || '';
  }

  ImpactWidget.prototype.render = function () {
    var self = this;
    this.el.innerHTML = '<div class="ap-loading">Loading impact data…</div>';

    var params = new URLSearchParams({ role: this.role });
    fetch(this.apiBase + '/api/weather/briefing?' + params.toString())
      .then(function (r) { return r.json(); })
      .then(function (data) {
        if (data.error) throw new Error(data.error);
        var impact = (data.briefing && data.briefing.impact) || {};
        self.el.innerHTML = self.role === 'gov'
          ? self._govHtml(impact)
          : self._ngoHtml(impact);
      })
      .catch(function (err) {
        self.el.innerHTML = '<div class="ap-error">Impact data unavailable: ' + err.message + '</div>';
      });
  };

  ImpactWidget.prototype._govHtml = function (impact) {
    var stats = [
      { value: impact.roads_affected    || 0, label: 'Roads affected' },
      { value: impact.hospitals_at_risk || 0, label: 'Hospitals at risk' },
      { value: impact.substations_at_risk || 0, label: 'Substations at risk' },
      { value: impact.high_risk_areas   || 0, label: 'High-risk areas' },
    ];
    var depts = (impact.departments_needed || [])
      .map(function (d) { return '<span style="display:inline-block;padding:2px 8px;background:#E6F1FB;color:#0C447C;border-radius:8px;font-size:12px;margin:2px">' + d + '</span>'; })
      .join(' ');
    return [
      '<div class="ap-card">',
      '  <p class="ap-widget-title">Infrastructure impact</p>',
      '  <div class="ap-grid-2">',
      stats.map(function (s) {
        return '  <div class="ap-stat"><div class="ap-stat__value">' + s.value + '</div><div class="ap-stat__label">' + s.label + '</div></div>';
      }).join('
'),
      '  </div>',
      depts ? '  <div style="margin-top:12px"><p class="ap-label" style="margin-bottom:6px">Departments needed</p>' + depts + '</div>' : '',
      '</div>',
    ].join('
');
  };

  ImpactWidget.prototype._ngoHtml = function (impact) {
    var r = impact.resources || {};
    var stats = [
      { value: (impact.families_at_risk || 0).toLocaleString(), label: 'Families at risk' },
      { value: impact.communities_affected || 0, label: 'Communities' },
      { value: impact.shelters_needed  || 0, label: 'Shelters needed' },
      { value: impact.volunteers_needed|| 0, label: 'Volunteers needed' },
    ];
    var resources = [
      { label: 'Food kits',    value: (r.food_kits    || 0).toLocaleString() },
      { label: 'Water',        value: (r.water_liters || 0).toLocaleString() + 'L' },
      { label: 'Medicine',     value: (r.medicine_kits|| 0).toLocaleString() + ' kits' },
      { label: 'Blankets',     value: (r.blankets     || 0).toLocaleString() },
    ];
    return [
      '<div class="ap-card">',
      '  <p class="ap-widget-title">Humanitarian impact</p>',
      '  <div class="ap-grid-2">',
      stats.map(function (s) {
        return '  <div class="ap-stat"><div class="ap-stat__value">' + s.value + '</div><div class="ap-stat__label">' + s.label + '</div></div>';
      }).join('
'),
      '  </div>',
      '  <div style="margin-top:12px"><p class="ap-label" style="margin-bottom:6px">Resource estimates</p>',
      resources.map(function (r) {
        return '  <div class="ap-row"><span class="ap-label">' + r.label + '</span><span class="ap-value">' + r.value + '</span></div>';
      }).join('
'),
      '  </div>',
      '</div>',
    ].join('
');
  };

  ImpactWidget.prototype.autoRefresh = function (ms) {
    var self = this;
    this.render();
    setInterval(function () { self.render(); }, ms || 300000);
  };

  window.AP = window.AP || {};
  window.AP.ImpactWidget = ImpactWidget;
})();
