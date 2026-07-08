# AreaPulse Widget Library

6 self-contained widgets. Each calls `/api/weather/briefing?role=`
and renders the result. No framework required. Drop into any portal.

## Usage

```html
<!-- 1. Add the container div with data attributes -->
<div data-ap-widget="briefing" data-role="gov" id="ap-briefing"></div>

<!-- 2. Load shared styles and the auto-loader -->
<link rel="stylesheet" href="/widgets/styles/base.css">
<script src="/widgets/widget_loader.js"></script>
```

The loader auto-discovers all `[data-ap-widget]` elements on the page
and initialises the matching widget class.

## Widgets

| Widget       | data-ap-widget   | role support      |
|--------------|------------------|-------------------|
| AI Briefing  | briefing         | gov, ngo          |
| Impact       | impact           | gov, ngo          |
| Action       | action           | gov, ngo          |
| Alert        | alert            | gov, ngo          |
| Preparedness | preparedness     | ngo only          |
| Hazard Map   | hazard-map       | gov, ngo          |

## Manual control

```javascript
const widget = new window.AP.BriefingWidget(
  document.getElementById('my-div'),
  { role: 'ngo', apiBase: 'https://your-api.example.com' }
);
widget.render();
widget.autoRefresh(300_000); // refresh every 5 min
```

## Styling

Widgets use the `.ap-` CSS namespace so they never clash with
your portal's existing styles. Override in your own stylesheet:

```css
.ap-briefing { border-radius: 16px; }
.ap-alert-badge--emergency { background: #dc2626; }
```
