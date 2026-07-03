from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP

from cityflo_late_ops.analysis import LateOpsAnalyzer


ROOT = Path(__file__).resolve().parent
DATA_DIR = Path(os.environ.get("CITYFLO_DATA_DIR", ROOT / "data")).resolve()

mcp = FastMCP("cityflo-on-time-performance")
analyzer = LateOpsAnalyzer(DATA_DIR)


@mcp.tool()
def summarize_route_lateness(
    route_id: str | None = None,
    late_threshold_minutes: int = 10,
    min_clean_trips_for_pattern: int = 3,
) -> dict[str, Any]:
    """Summarize weekly arrival lateness by route, or for one route such as R-12."""
    return analyzer.summarize_route_lateness(
        route_id=route_id,
        late_threshold_minutes=late_threshold_minutes,
        min_clean_trips_for_pattern=min_clean_trips_for_pattern,
    )


@mcp.tool()
def get_route_trip_evidence(route_id: str, include_context: bool = True) -> dict[str, Any]:
    """Return auditable trip rows, quarantined rows, tickets, and ops-log mentions for a route."""
    return analyzer.get_route_trip_evidence(route_id=route_id, include_context=include_context)


@mcp.tool()
def get_data_quality_report() -> dict[str, Any]:
    """Report quarantined trip rows and trust-boundary findings before using the metrics."""
    return analyzer.get_data_quality_report()


if __name__ == "__main__":
    mcp.run()

