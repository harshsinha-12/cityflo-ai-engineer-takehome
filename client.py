from __future__ import annotations

import asyncio
import json
import os
import sys
from pathlib import Path
from typing import Any

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


ROOT = Path(__file__).resolve().parent
ARTIFACTS = ROOT / "artifacts"


def _content_to_json(content: list[Any]) -> Any:
    if not content:
        return None
    first = content[0]
    text = getattr(first, "text", None)
    if text is None:
        return str(first)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return text


def _markdown_block(title: str, payload: Any) -> str:
    return f"## {title}\n\n```json\n{json.dumps(payload, indent=2, ensure_ascii=False)}\n```\n"


async def main() -> None:
    ARTIFACTS.mkdir(exist_ok=True)
    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(ROOT / "server.py")],
        env={**os.environ, "PYTHONPATH": str(ROOT / "src"), "CITYFLO_DATA_DIR": str(ROOT / "data")},
    )
    trace: list[dict[str, Any]] = []

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            tool_names = [tool.name for tool in tools.tools]
            trace.append({"step": "list_tools", "result": tool_names})

            quality = _content_to_json((await session.call_tool("get_data_quality_report", {})).content)
            trace.append({"step": "get_data_quality_report", "result": quality})

            route_12 = _content_to_json(
                (
                    await session.call_tool(
                        "summarize_route_lateness",
                        {
                            "route_id": "R-12",
                            "late_threshold_minutes": 10,
                            "min_clean_trips_for_pattern": 3,
                        },
                    )
                ).content
            )
            trace.append({"step": "summarize_route_lateness R-12", "result": route_12})

            evidence = _content_to_json(
                (await session.call_tool("get_route_trip_evidence", {"route_id": "R-12"})).content
            )
            trace.append({"step": "get_route_trip_evidence R-12", "result": evidence})

            ranking = _content_to_json(
                (
                    await session.call_tool(
                        "summarize_route_lateness",
                        {"late_threshold_minutes": 10, "min_clean_trips_for_pattern": 3},
                    )
                ).content
            )
            trace.append({"step": "summarize_route_lateness all routes", "result": ranking})

    (ARTIFACTS / "client_trace.json").write_text(json.dumps(trace, indent=2, ensure_ascii=False), encoding="utf-8")
    transcript = [
        "# MCP Client Transcript",
        "",
        "Question driven through the client: Was route 12 late this week, by how much, and is it a real pattern?",
        "",
    ]
    for item in trace:
        transcript.append(_markdown_block(item["step"], item["result"]))
    (ARTIFACTS / "client_transcript.md").write_text("\n".join(transcript), encoding="utf-8")

    route = route_12["routes"][0]
    print(
        "Route 12: "
        f"{route['late_trip_count']}/{route['clean_trip_count']} trips late at >=10 min, "
        f"median arrival delay {route['median_arrival_delay_minutes']} min, "
        f"max {route['max_arrival_delay_minutes']} min, pattern={route['pattern']}."
    )
    print(f"Artifacts written to {ARTIFACTS}")


if __name__ == "__main__":
    asyncio.run(main())

