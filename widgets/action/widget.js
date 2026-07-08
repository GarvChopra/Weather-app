/**
 * Action Widget
 * -------------
 * Today's recommended actions for the role.
 * Checkbox list — officers can mark actions as done.
 *
 * Usage:
 *   <div data-ap-widget="action" data-role="gov" id="ap-action"></div>
 */
(function () {
  'use strict';

  function ActionWidget(element, options) {
    this.el      = typeof element === 'string' ? document.getElementById(element) : element;
    this.role    = (options && options.role)    || this.el.dataset.role    || 'gov';
    this.apiBase = (options && options.apiBase) || this.el.dataset.apiBase || '';
    this._done   = {};
  }

  ActionWidget.prototype.render = function () {
    var self = this;
    this.el.innerHTML = '<div class="ap-loading">Loading actions…</div>';
    var params = new URLSearchParams({ role: this.role });
    fetch(this.apiBase + '/api/weather/briefing?' + params.toString())
      .then(function (r) { return r.json(); })
      .then(function (data) {
        if (data.error) throw new Error(data.error);
        var b = data.briefing || {};
        self._actions = b.actions || [];
        self._priority = b.priority_area;
        self._renderActions();
      })
      .catch(function (err) {
        self.el.innerHTML = '<div class="ap-error">Actions unavailable</div>';
      });
  };

  ActionWidget.prototype._renderActions = function () {
    var self = this;
    var title = this.role === 'gov' ? 'Today's operations' : 'Today's deployment plan';
    var items = this._actions.map(function (action, i) {
      var isDone = self._done[i];
      return [
        '<li class="ap-action-item" style="' + (isDone ? 'opacity:.5;text-decoration:line-through' : '') + '"',
        '  data-idx="' + i + '" onclick="this.closest('.ap-action-widget')._widget.toggleDone(' + i + ')">',
        '  <input type="checkbox" ' + (isDone ? 'checked' : '') + ' style="flex-shrink:0;margin-top:2px" ',
        '    onchange="event.stopPropagation();this.closest('.ap-action-widget')._widget.toggleDone(' + i + ')">',
        '  ' + action,
        '</li>',
      ].join('');
    }).join('
');

    this.el.innerHTML = [
      '<div class="ap-card ap-action-widget">',
      '  <p class="ap-widget-title">' + title + '</p>',
      this._priority ? '  <p class="ap-muted" style="margin-bottom:8px">Priority: ' + this._priority + '</p>' : '',
      '  <ul class="ap-action-list">' + items + '</ul>',
      '</div>',
    ].join('
');
    this.el.querySelector('.ap-action-widget')._widget = this;
  };

  ActionWidget.prototype.toggleDone = function (idx) {
    this._done[idx] = !this._done[idx];
    this._renderActions();
  };

  ActionWidget.prototype.autoRefresh = function (ms) {
    var self = this;
    this.render();
    setInterval(function () { self.render(); }, ms || 300000);
  };

  window.AP = window.AP || {};
  window.AP.ActionWidget = ActionWidget;
})();
