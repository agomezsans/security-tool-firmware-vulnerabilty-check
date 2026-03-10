"""Main dashboard application with Dash/Plotly."""

import json
import logging
from typing import Any, Optional

import plotly.graph_objects as go
from dash import Dash, Input, Output, State, callback_context, dcc, html

from src.dashboard.components import (
    create_device_table,
    create_header,
    create_metric_card,
    create_severity_chart_placeholder,
    create_timeline_chart_placeholder,
    create_vendor_chart_placeholder,
)
from src.dashboard.theme import CARD_STYLE, COLORS, GLOBAL_CSS, SEVERITY_COLORS
from src.inventory.db_manager import DatabaseManager

logger = logging.getLogger("fvc.dashboard")


def create_dashboard_app(db_manager: DatabaseManager) -> Dash:
    """Create and configure the Dash application.

    Args:
        db_manager: Database manager for retrieving scan data.

    Returns:
        Configured Dash application instance.
    """
    app = Dash(
        __name__,
        title="FVC - Firmware Vulnerability Checker",
        update_title="FVC | Scanning...",
        suppress_callback_exceptions=True,
    )

    app.index_string = f"""
    <!DOCTYPE html>
    <html>
    <head>
        {{%metas%}}
        <title>{{%title%}}</title>
        {{%favicon%}}
        {{%css%}}
        <style>{GLOBAL_CSS}</style>
    </head>
    <body>
        {{%app_entry%}}
        <footer>{{%config%}}{{%scripts%}}{{%renderer%}}</footer>
    </body>
    </html>
    """

    app.layout = _build_layout()
    _register_callbacks(app, db_manager)

    return app


def _build_layout() -> html.Div:
    """Build the complete dashboard layout.

    Returns:
        Root Dash HTML Div component.
    """
    return html.Div(
        style={"minHeight": "100vh"},
        children=[
            dcc.Store(id="scan-data-store"),
            dcc.Interval(id="auto-refresh", interval=60_000, n_intervals=0),
            create_header(),
            html.Div(
                style={"padding": "24px 32px", "maxWidth": "1600px", "margin": "0 auto"},
                children=[
                    # Metric cards row
                    html.Div(
                        id="metrics-row",
                        style={
                            "display": "grid",
                            "gridTemplateColumns": "repeat(auto-fit, minmax(200px, 1fr))",
                            "gap": "16px",
                            "marginBottom": "24px",
                        },
                    ),
                    # Charts row
                    html.Div(
                        style={
                            "display": "grid",
                            "gridTemplateColumns": "1fr 1fr 1fr",
                            "gap": "16px",
                            "marginBottom": "24px",
                        },
                        children=[
                            html.Div(
                                style=CARD_STYLE,
                                className="card-glow",
                                children=[
                                    html.H3("Severity Distribution", style={"color": COLORS["text_primary"], "fontSize": "0.95rem", "marginBottom": "12px"}),
                                    create_severity_chart_placeholder(),
                                ],
                            ),
                            html.Div(
                                style=CARD_STYLE,
                                className="card-glow",
                                children=[
                                    html.H3("Vendor Breakdown", style={"color": COLORS["text_primary"], "fontSize": "0.95rem", "marginBottom": "12px"}),
                                    create_vendor_chart_placeholder(),
                                ],
                            ),
                            html.Div(
                                style=CARD_STYLE,
                                className="card-glow",
                                children=[
                                    html.H3("Vulnerability Trend", style={"color": COLORS["text_primary"], "fontSize": "0.95rem", "marginBottom": "12px"}),
                                    create_timeline_chart_placeholder(),
                                ],
                            ),
                        ],
                    ),
                    # Device table
                    html.Div(
                        style=CARD_STYLE,
                        className="card-glow",
                        children=[
                            html.Div(
                                style={"display": "flex", "justifyContent": "space-between", "alignItems": "center", "marginBottom": "16px"},
                                children=[
                                    html.H3("Device Scan Results", style={"color": COLORS["text_primary"], "fontSize": "0.95rem", "margin": "0"}),
                                    html.Div(id="table-status", style={"color": COLORS["text_muted"], "fontSize": "0.8rem"}),
                                ],
                            ),
                            html.Div(id="device-table-container"),
                        ],
                    ),
                    # Device detail panel
                    html.Div(id="device-detail-panel", style={"display": "none"}),
                    # Status bar
                    html.Div(
                        id="status-bar",
                        style={
                            "position": "fixed",
                            "bottom": "0",
                            "left": "0",
                            "right": "0",
                            "padding": "8px 32px",
                            "backgroundColor": "rgba(10, 14, 39, 0.95)",
                            "borderTop": f"1px solid {COLORS['border']}",
                            "display": "flex",
                            "justifyContent": "space-between",
                            "fontSize": "0.75rem",
                            "color": COLORS["text_muted"],
                        },
                        children=[
                            html.Span(id="status-text", children="Ready"),
                            html.Span(id="next-scan-text", children=""),
                        ],
                    ),
                    # Notification area
                    html.Div(id="scan-notification", style={"display": "none"}),
                ],
            ),
        ],
    )


def _register_callbacks(app: Dash, db: DatabaseManager) -> None:
    """Register all dashboard callbacks.

    Args:
        app: Dash application instance.
        db: Database manager for data retrieval.
    """

    @app.callback(
        [
            Output("scan-data-store", "data"),
            Output("status-text", "children"),
        ],
        [
            Input("auto-refresh", "n_intervals"),
            Input("btn-refresh", "n_clicks"),
        ],
    )
    def refresh_data(n_intervals: int, n_clicks: Optional[int]) -> tuple[list[dict], str]:
        """Refresh scan data from the database.

        Args:
            n_intervals: Auto-refresh interval count.
            n_clicks: Refresh button click count.

        Returns:
            Tuple of (scan data list, status message).
        """
        try:
            data = db.get_latest_scan_results()
            status = f"Last refreshed | {len(data)} devices loaded"
            return data, status
        except Exception as exc:
            logger.error("Failed to refresh data: %s", exc)
            return [], f"Error: {exc}"

    @app.callback(
        Output("metrics-row", "children"),
        Input("scan-data-store", "data"),
    )
    def update_metrics(data: Optional[list[dict]]) -> list:
        """Update metric cards based on current scan data.

        Args:
            data: List of scan result dictionaries.

        Returns:
            List of metric card components.
        """
        if not data:
            return [
                create_metric_card("Total Devices", 0, COLORS["accent_cyan"], "\U0001f4e1"),
                create_metric_card("Vulnerabilities", 0, COLORS["accent_red"], "\u26a0\ufe0f"),
                create_metric_card("Critical", 0, COLORS["accent_pink"], "\U0001f6a8"),
                create_metric_card("At Risk", 0, COLORS["accent_orange"], "\U0001f6e1\ufe0f"),
                create_metric_card("Clean", 0, COLORS["accent_green"], "\u2705"),
            ]

        total = len(data)
        total_vulns = sum(d.get("vulnerability_count", 0) for d in data)
        total_critical = sum(d.get("critical_count", 0) for d in data)
        at_risk = sum(1 for d in data if d.get("vulnerability_count", 0) > 0)
        clean = total - at_risk

        return [
            create_metric_card("Total Devices", total, COLORS["accent_cyan"], "\U0001f4e1"),
            create_metric_card("Vulnerabilities", total_vulns, COLORS["accent_red"], "\u26a0\ufe0f"),
            create_metric_card("Critical", total_critical, COLORS["accent_pink"], "\U0001f6a8"),
            create_metric_card("At Risk", at_risk, COLORS["accent_orange"], "\U0001f6e1\ufe0f"),
            create_metric_card("Clean", clean, COLORS["accent_green"], "\u2705"),
        ]

    @app.callback(
        Output("device-table-container", "children"),
        Input("scan-data-store", "data"),
    )
    def update_table(data: Optional[list[dict]]) -> Any:
        """Update the device results table.

        Args:
            data: List of scan result dictionaries.

        Returns:
            DataTable component.
        """
        return create_device_table(data or [])

    @app.callback(
        Output("severity-chart", "figure"),
        Input("scan-data-store", "data"),
    )
    def update_severity_chart(data: Optional[list[dict]]) -> go.Figure:
        """Update the severity distribution donut chart.

        Args:
            data: List of scan result dictionaries.

        Returns:
            Plotly Figure object.
        """
        fig = go.Figure()

        if data:
            severity_counts: dict[str, int] = {"Critical": 0, "High": 0, "Medium": 0, "Low": 0}
            for result in data:
                for vuln in result.get("vulnerabilities", []):
                    severity = vuln.get("severity", "unknown").capitalize()
                    if severity in severity_counts:
                        severity_counts[severity] += 1

            labels = list(severity_counts.keys())
            values = list(severity_counts.values())
            colors = [SEVERITY_COLORS.get(l.lower(), "#888") for l in labels]

            fig.add_trace(go.Pie(
                labels=labels,
                values=values,
                hole=0.65,
                marker=dict(colors=colors, line=dict(color=COLORS["bg_primary"], width=2)),
                textinfo="label+value",
                textfont=dict(color=COLORS["text_primary"], size=11),
            ))

        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            showlegend=False,
            margin=dict(l=20, r=20, t=20, b=20),
            font=dict(family="Inter, sans-serif"),
        )
        return fig

    @app.callback(
        Output("vendor-chart", "figure"),
        Input("scan-data-store", "data"),
    )
    def update_vendor_chart(data: Optional[list[dict]]) -> go.Figure:
        """Update the vendor distribution bar chart.

        Args:
            data: List of scan result dictionaries.

        Returns:
            Plotly Figure object.
        """
        fig = go.Figure()

        if data:
            devices = db.get_all_devices()
            vendor_counts: dict[str, int] = {}
            vendor_vuln_counts: dict[str, int] = {}

            for device in devices:
                v = device.vendor.value
                vendor_counts[v] = vendor_counts.get(v, 0) + 1

            for result in data:
                for device in devices:
                    if device.hostname == result.get("device_hostname"):
                        v = device.vendor.value
                        vendor_vuln_counts[v] = vendor_vuln_counts.get(v, 0) + result.get("vulnerability_count", 0)

            vendors = list(vendor_counts.keys())
            counts = [vendor_counts[v] for v in vendors]
            vuln_counts = [vendor_vuln_counts.get(v, 0) for v in vendors]

            fig.add_trace(go.Bar(
                x=vendors, y=counts, name="Devices",
                marker_color=COLORS["accent_cyan"],
                opacity=0.8,
            ))
            fig.add_trace(go.Bar(
                x=vendors, y=vuln_counts, name="Vulnerabilities",
                marker_color=COLORS["accent_red"],
                opacity=0.8,
            ))

        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            showlegend=True,
            legend=dict(font=dict(color=COLORS["text_secondary"], size=10)),
            margin=dict(l=40, r=20, t=20, b=40),
            xaxis=dict(color=COLORS["text_muted"], gridcolor=COLORS["border"]),
            yaxis=dict(color=COLORS["text_muted"], gridcolor=COLORS["border"]),
            barmode="group",
            font=dict(family="Inter, sans-serif"),
        )
        return fig

    @app.callback(
        Output("timeline-chart", "figure"),
        Input("scan-data-store", "data"),
    )
    def update_timeline_chart(data: Optional[list[dict]]) -> go.Figure:
        """Update the vulnerability trend line chart.

        Args:
            data: List of scan result dictionaries.

        Returns:
            Plotly Figure object.
        """
        fig = go.Figure()

        if data:
            timestamps = []
            vuln_counts = []
            for result in sorted(data, key=lambda x: x.get("scan_timestamp", "")):
                ts = result.get("scan_timestamp", "")
                if ts:
                    timestamps.append(ts)
                    vuln_counts.append(result.get("vulnerability_count", 0))

            if timestamps:
                fig.add_trace(go.Scatter(
                    x=timestamps, y=vuln_counts,
                    mode="lines+markers",
                    line=dict(color=COLORS["accent_cyan"], width=2),
                    marker=dict(size=6, color=COLORS["accent_purple"]),
                    fill="tozeroy",
                    fillcolor="rgba(0, 240, 255, 0.05)",
                ))

        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            showlegend=False,
            margin=dict(l=40, r=20, t=20, b=40),
            xaxis=dict(color=COLORS["text_muted"], gridcolor=COLORS["border"]),
            yaxis=dict(color=COLORS["text_muted"], gridcolor=COLORS["border"], title="Vulnerabilities"),
            font=dict(family="Inter, sans-serif"),
        )
        return fig

    @app.callback(
        Output("device-detail-panel", "children"),
        Output("device-detail-panel", "style"),
        Input("device-table", "selected_rows"),
        State("scan-data-store", "data"),
    )
    def show_device_detail(selected_rows: Optional[list[int]], data: Optional[list[dict]]) -> tuple:
        """Show device detail panel when a row is selected.

        Args:
            selected_rows: List of selected row indices.
            data: Current scan data.

        Returns:
            Tuple of (panel content, panel style).
        """
        if not selected_rows or not data:
            return [], {"display": "none"}

        idx = selected_rows[0]
        if idx >= len(data):
            return [], {"display": "none"}

        result = data[idx]
        vulns = result.get("vulnerabilities", [])
        recs = result.get("recommendations", [])

        vuln_items = []
        for v in vulns[:10]:
            severity = v.get("severity", "unknown")
            color = SEVERITY_COLORS.get(severity, "#888")
            vuln_items.append(
                html.Div(
                    style={
                        "display": "flex",
                        "justifyContent": "space-between",
                        "padding": "8px 12px",
                        "borderLeft": f"3px solid {color}",
                        "marginBottom": "6px",
                        "backgroundColor": "rgba(255,255,255,0.02)",
                        "borderRadius": "0 8px 8px 0",
                    },
                    children=[
                        html.Div([
                            html.Strong(v.get("cve_id", ""), style={"color": COLORS["text_primary"]}),
                            html.Span(f" | CVSS {v.get('cvss_score', 0)}", style={"color": color, "marginLeft": "8px", "fontFamily": "'JetBrains Mono', monospace"}),
                        ]),
                        html.Span(severity.upper(), style={"color": color, "fontSize": "0.75rem", "fontWeight": "600"}),
                    ],
                )
            )

        rec_items = []
        for r in recs:
            rec_items.append(
                html.Div(
                    style={"padding": "8px 12px", "marginBottom": "6px", "backgroundColor": "rgba(0,240,255,0.03)", "borderRadius": "8px"},
                    children=[
                        html.Div(r.get("action", ""), style={"color": COLORS["text_primary"], "fontSize": "0.85rem"}),
                    ],
                )
            )

        panel = html.Div(
            style={**CARD_STYLE, "marginTop": "16px", "borderTop": f"3px solid {COLORS['accent_purple']}"},
            children=[
                html.Div(
                    style={"display": "flex", "justifyContent": "space-between", "marginBottom": "16px"},
                    children=[
                        html.H3(
                            f"Device Detail: {result.get('device_hostname', '')}",
                            style={"color": COLORS["text_primary"], "margin": "0"},
                        ),
                        html.Span(
                            f"Firmware: {result.get('firmware_detected', 'N/A')}",
                            style={"color": COLORS["accent_cyan"], "fontFamily": "'JetBrains Mono', monospace"},
                        ),
                    ],
                ),
                html.Div(
                    style={"display": "grid", "gridTemplateColumns": "1fr 1fr", "gap": "16px"},
                    children=[
                        html.Div([
                            html.H4("Vulnerabilities", style={"color": COLORS["accent_red"], "fontSize": "0.85rem", "marginBottom": "8px"}),
                            *vuln_items if vuln_items else [html.P("No vulnerabilities found", style={"color": COLORS["accent_green"]})],
                        ]),
                        html.Div([
                            html.H4("Recommendations", style={"color": COLORS["accent_cyan"], "fontSize": "0.85rem", "marginBottom": "8px"}),
                            *rec_items if rec_items else [html.P("No action required", style={"color": COLORS["accent_green"]})],
                        ]),
                    ],
                ),
            ],
        )

        return panel, {"display": "block"}

    @app.callback(
        Output("scan-notification", "children"),
        Output("scan-notification", "style"),
        Input("btn-scan-now", "n_clicks"),
        prevent_initial_call=True,
    )
    def handle_scan_now(n_clicks: Optional[int]) -> tuple:
        """Handle the 'Scan Now' button click.

        Args:
            n_clicks: Button click count.

        Returns:
            Tuple of (notification content, notification style).
        """
        if not n_clicks:
            return "", {"display": "none"}

        return (
            html.Div(
                style={
                    "position": "fixed",
                    "top": "80px",
                    "right": "32px",
                    "padding": "16px 24px",
                    "backgroundColor": COLORS["bg_card"],
                    "border": f"1px solid {COLORS['accent_cyan']}",
                    "borderRadius": "12px",
                    "boxShadow": f"0 0 20px {COLORS['border_glow']}",
                    "zIndex": "200",
                },
                children=[
                    html.Div("\u26a1 Scan triggered. Results will update automatically.",
                             style={"color": COLORS["accent_cyan"]}),
                ],
            ),
            {"display": "block"},
        )
