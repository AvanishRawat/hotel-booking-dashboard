"""Python side of the CancellationCountdown component (same layout as the
classes Dash generates for its own components)."""
from dash.development.base_component import Component, _explicitize_args


class CancellationCountdown(Component):
    """Chart 4: one row per booking group showing when its cancellations
    happen, counting down to arrival day. Drawn with D3 in the browser.

    Keyword arguments:

    - id (string; optional): ID used in Dash callbacks.
    - data (dict; optional): {"title", "note", "maxDays", "rows": [{"value",
      "name", "median", "canceled", "bins": [{"start", "end", "count",
      "share"}]}]}, built by charts/chart4.py.
    - selected (string; optional): value of the row to highlight; the other
      rows turn grey.
    - clickedRow (dict; optional): set by the component when a row is
      clicked: {"value": <row value>, "t": <click time>}.
    """

    _children_props = []
    _base_nodes = ["children"]
    _namespace = "cancellation_countdown"
    _type = "CancellationCountdown"

    @_explicitize_args
    def __init__(self, id=Component.UNDEFINED, data=Component.UNDEFINED,
                 selected=Component.UNDEFINED, clickedRow=Component.UNDEFINED,
                 **kwargs):
        self._prop_names = ["id", "data", "selected", "clickedRow"]
        self._valid_wildcard_attributes = []
        self.available_properties = ["id", "data", "selected", "clickedRow"]
        self.available_wildcard_properties = []
        _explicit_args = kwargs.pop("_explicit_args")
        _locals = locals()
        _locals.update(kwargs)
        args = {k: _locals[k] for k in _explicit_args}
        super(CancellationCountdown, self).__init__(**args)
