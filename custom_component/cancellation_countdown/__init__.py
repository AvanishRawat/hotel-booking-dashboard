"""Cancellation Countdown: a custom Dash component for Chart 4.

The chart is drawn in the browser with D3 by cancellation_countdown.js (a
small React component). This package only tells Dash where that JavaScript
file is and which properties the component has.
"""
from .CancellationCountdown import CancellationCountdown  # noqa: F401

__version__ = "1.0.0"   # Dash adds this to the JS file's URL for caching

# Files Dash serves to the browser for this component. D3 itself is loaded
# from a CDN in app.py (external_scripts).
_js_dist = [
    {
        "relative_package_path": "cancellation_countdown.js",
        "namespace": "cancellation_countdown",
    }
]
_css_dist = []
