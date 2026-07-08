/**
 * Preparedness Widget  (NGO only)
 * --------------------------------
 * Shows shelter, volunteer, food, medicine readiness scores.
 * NGO ops managers fill in "what we have" and see gaps vs "what we need".
 *
 * Usage:
 *   <div data-ap-widget="preparedness" data-role="ngo" id="ap-prep"></div>
 */
(function () {
  'use strict';

  function PreparednessWidget(element, options) {
    this.el      = typeof element === 'string' ? document.getElementById(element) : element;
    this.role    = (options && options.role)    || 'ngo';
    this.apiBase = (options && options.apiBase) || this.el.dataset.apiBase || '';
    // NGO-supplied current stock (can be updated via setStock())
    this._stock  = {
      shelters_ready:       0,
      volunteers_on_call:   0,
      food_kits_stocked:    0,
      medicine_kits_stocked: 0,
    };
  }

  PreparednessWidget.prototype.setStock = function (stock) {
    Object.assign(this._stock, stock);
    this._renderWithNeeds(this._lastNeeds);
  };

  PreparednessWidget.prototype.render = function () {
    var self = this;
    this.el.innerHTML = '<div class="ap-loading">Loading preparedness…</div>';
    fetch(this.apiBase + '/api/weather/briefing?role=ngo')
      .then(function (r) { return r.json(); })
      .then(function (data) {
        var impact = (data.briefing && data.briefing.impact) || {};
        self._lastNeeds = {
          shelters_needed:      impact.shelters_needed   || 1,
          volunteers_needed:    impact.volunteers_needed || 1,
          food_kits_needed:     (impact.resources && impact.resources.food_kits) || 1,
          medicine_kits_needed: (impact.resources && impact.resources.medicine_kits) || 1,
        };
        self._renderWithNeeds(self._lastNeeds);
      })
      .catch(function () {
        self.el.innerHTML = '<div class="ap-error">Preparedness data unavailable</div>';
      });
  };

  PreparednessWidget.prototype._renderWithNeeds = function (needs) {
    if (!needs) return;
    var s = this._stock;
    var comps = [
      { key:'shelters',   label:'Shelters',   have:s.shelters_ready,        need:needs.shelters_needed },
      { key:'volunteers', label:'Volunteers', have:s.volunteers_on_call,    need:needs.volunteers_needed },
      { key:'food',       label:'Food kits',  have:s.food_kits_stocked,     need:needs.food_kits_needed },
      { key:'medicine',   label:'Medicine',   have:s.medicine_kits_stocked, need:needs.medicine_kits_needed },
    ];

    var weights = { shelters:0.35, volunteers:0.30, food:0.20, medicine:0.15 };
    var overall = 0;
    var rows = comps.map(function (c) {
      var pct = Math.min(100, Math.round(c.have / c.need * 100));
      overall += pct * (weights[c.key] || 0);
      var fillClass = pct >= 80 ? 'good' : pct >= 50 ? 'medium' : 'poor';
      return [
        '<div class="ap-row" style="flex-direction:column;align-items:stretch;gap:4px">',
        '  <div style="display:flex;justify-content:space-between">',
        '    <span class="ap-label">' + c.label + '</span>',
        '    <span class="ap-muted">' + c.have + ' / ' + c.need + '</span>',
        '  </div>',
        '  <div class="ap-progress-track">',
        '    <div class="ap-progress-fill ap-progress-fill--' + fillClass + '" style="width:' + pct + '%"></div>',
        '  </div>',
        '</div>',
      ].join('');
    }).join('
');

    overall = Math.round(overall);
    var statusLabel = overall >= 90 ? 'Fully prepared'
                    : overall >= 75 ? 'Mostly ready'
                    : overall >= 50 ? 'Partially ready'
                    : 'Action required';

    this.el.innerHTML = [
      '<div class="ap-card">',
      '  <div style="display:flex;justify-content:space-between;margin-bottom:12px">',
      '    <p class="ap-widget-title" style="margin:0">Preparedness</p>',
      '    <span class="ap-value">' + overall + '%</span>',
      '  </div>',
      '  <p class="ap-muted" style="margin-bottom:10px">' + statusLabel + '</p>',
      rows,
      '</div>',
    ].join('
');
  };

  window.AP = window.AP || {};
  window.AP.PreparednessWidget = PreparednessWidget;
})();
