/*
 * Cancellation Countdown: custom Dash component for Chart 4, drawn with D3.
 *
 * Marks: one filled area per row (booking group).
 * Channels: horizontal position = days before arrival (counting down to 0),
 *           height within the row = share of that group's cancellations in
 *           each 14-day window, vertical position (row) = group.
 * Interaction: hover shows a tooltip for the window under the mouse;
 *              clicking a row sends {value, t} to Dash as `clickedRow`.
 *
 * Dash renders React components it finds at window[namespace][type], so this
 * file registers window.cancellation_countdown.CancellationCountdown.
 * React is provided by Dash; D3 is loaded from a CDN in app.py.
 */
(function () {
    "use strict";
    var React = window.React;

    var RED = "#cb181d";
    var GREY = "#d1d5db";
    var INK = "#1f2937";
    var MUTED = "#6b7280";
    var GRID = "#e5e7eb";
    var ROW_HEIGHT = 70;
    var MARGIN = {top: 8, right: 16, bottom: 62, left: 120};

    function draw(el, props) {
        var d3 = window.d3;
        var data = props.data;
        var root = d3.select(el);
        root.selectAll("*").remove();
        if (!d3 || !data) {
            return;
        }

        var width = Math.max(el.clientWidth, 320);
        var title = root.append("div")
            .style("font-size", "15px").style("color", INK)
            .style("margin", "4px 0 0 4px").text(data.title);
        if (!data.rows || data.rows.length === 0) {
            title.style("color", MUTED);
            return;
        }

        var rows = data.rows;
        var innerWidth = width - MARGIN.left - MARGIN.right;
        var height = MARGIN.top + rows.length * ROW_HEIGHT + MARGIN.bottom;
        var selected = props.selected;

        var svg = root.append("svg")
            .attr("width", width).attr("height", height)
            .style("display", "block").style("overflow", "visible");

        // Countdown axis: a year before arrival on the left, arrival day (0)
        // on the right
        var x = d3.scaleLinear()
            .domain([data.maxDays + 1, 0])
            .range([MARGIN.left, MARGIN.left + innerWidth]);

        // Vertical grid lines every 20 days like the Tableau draft, or fewer
        // when the chart is narrow so the numbers don't run together
        var step = innerWidth < 450 ? 60 : (innerWidth < 750 ? 40 : 20);
        var ticks = d3.range(360, -1, -step);
        svg.append("g").selectAll("line").data(ticks).join("line")
            .attr("x1", x).attr("x2", x)
            .attr("y1", MARGIN.top).attr("y2", height - MARGIN.bottom)
            .attr("stroke", GRID);

        var axis = svg.append("g")
            .attr("transform", "translate(0," + (height - MARGIN.bottom) + ")")
            .call(d3.axisBottom(x).tickValues(ticks).tickSize(0).tickPadding(8));
        axis.select(".domain").remove();
        axis.selectAll("text").attr("fill", MUTED).style("font-size", "11px");
        svg.append("text")
            .attr("x", MARGIN.left + innerWidth / 2)
            .attr("y", height - MARGIN.bottom + 40)
            .attr("text-anchor", "middle").attr("fill", INK)
            .style("font-size", "12px")
            .text("Days before arrival (0 = arrival day)");

        // Tooltip (an HTML box that follows the mouse)
        var tooltip = root.append("div")
            .style("position", "absolute").style("pointer-events", "none")
            .style("background", "white").style("border", "1px solid " + GRID)
            .style("border-radius", "6px").style("padding", "6px 8px")
            .style("font-size", "12px").style("color", INK)
            .style("box-shadow", "0 2px 6px rgba(0,0,0,0.08)")
            .style("display", "none");
        var guide = svg.append("line")
            .attr("y1", MARGIN.top).attr("y2", height - MARGIN.bottom)
            .attr("stroke", MUTED).attr("stroke-dasharray", "3,3")
            .style("display", "none");

        rows.forEach(function (row, i) {
            var top = MARGIN.top + i * ROW_HEIGHT;
            var isOn = !selected || selected === row.value;
            var color = isOn ? RED : GREY;

            // Each row has its own height scale, so every group's shape is
            // visible even when it has few cancellations
            var peak = d3.max(row.bins, function (b) { return b.share; }) || 1;
            var y = d3.scaleLinear().domain([0, peak])
                .range([top + ROW_HEIGHT - 1, top + 8]);
            var mid = function (b) { return (b.start + b.end) / 2; };

            var g = svg.append("g").style("cursor", "pointer");
            g.append("path")
                .datum(row.bins)
                .attr("fill", color).attr("fill-opacity", 0.65)
                .attr("stroke", color).attr("stroke-width", 1.2)
                .attr("d", d3.area()
                    .x(function (b) { return x(mid(b)); })
                    .y0(top + ROW_HEIGHT - 1)
                    .y1(function (b) { return y(b.share); })
                    .curve(d3.curveMonotoneX));
            g.append("line")      // row separator
                .attr("x1", 0).attr("x2", MARGIN.left + innerWidth)
                .attr("y1", top + ROW_HEIGHT).attr("y2", top + ROW_HEIGHT)
                .attr("stroke", "#c7c9cf");
            g.append("text")
                .attr("x", 8).attr("y", top + ROW_HEIGHT / 2)
                .attr("dominant-baseline", "middle")
                .attr("fill", isOn ? INK : MUTED).style("font-size", "12px")
                .text(row.name);

            // Invisible box over the whole row: hover and click target
            g.append("rect")
                .attr("x", 0).attr("y", top)
                .attr("width", MARGIN.left + innerWidth).attr("height", ROW_HEIGHT)
                .attr("fill", "transparent")
                .on("mousemove", function (event) {
                    var pos = d3.pointer(event, el);
                    var days = x.invert(d3.pointer(event, svg.node())[0]);
                    var bin = row.bins.find(function (b) {
                        return days >= b.start && days <= b.end + 1;
                    });
                    if (!bin) {
                        tooltip.style("display", "none");
                        guide.style("display", "none");
                        return;
                    }
                    guide.attr("x1", x(mid(bin))).attr("x2", x(mid(bin)))
                        .style("display", null);
                    tooltip.style("display", null)
                        .style("left", (pos[0] + 14) + "px")
                        .style("top", (pos[1] - 10) + "px")
                        .html("<b>" + row.name + "</b><br>" +
                              bin.start + "–" + bin.end + " days before arrival<br>" +
                              "<b>" + d3.format(".0%")(bin.share) + "</b> of this group's " +
                              "cancellations (" + d3.format(",")(bin.count) + ")<br>" +
                              "Median: " + Math.round(row.median) +
                              " days before arrival<br>" +
                              "<i>Click to filter the other charts</i>");
                })
                .on("mouseleave", function () {
                    tooltip.style("display", "none");
                    guide.style("display", "none");
                })
                .on("click", function () {
                    if (props.setProps) {
                        props.setProps({clickedRow: {value: row.value, t: Date.now()}});
                    }
                });
        });

        if (data.note) {
            svg.append("text")
                .attr("x", 4).attr("y", height - 4)
                .attr("fill", MUTED).style("font-size", "11px")
                .text(data.note);
        }
    }

    function CancellationCountdown(props) {
        var ref = React.useRef(null);

        // Redraw when the data or the highlighted row changes
        React.useEffect(function () {
            draw(ref.current, props);
        }, [props.data, props.selected]);

        // Redraw when the card changes width
        React.useEffect(function () {
            if (!window.ResizeObserver) {
                return undefined;
            }
            var lastWidth = 0;
            var observer = new ResizeObserver(function () {
                var w = ref.current ? ref.current.clientWidth : 0;
                if (w && w !== lastWidth) {
                    lastWidth = w;
                    draw(ref.current, props);
                }
            });
            observer.observe(ref.current);
            return function () { observer.disconnect(); };
        }, [props.data, props.selected]);

        return React.createElement("div", {
            id: props.id,
            ref: ref,
            className: "countdown",
            style: {position: "relative", width: "100%"}
        });
    }

    window.cancellation_countdown = {
        CancellationCountdown: CancellationCountdown
    };
})();
