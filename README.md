# Cityflo On-Time Performance MCP

Small MCP server for the Mumbai ops handoff question:

> Was route 12 late this week, and by how much?

I picked the on-time performance domain and deliberately left occupancy, ticket triage, and standup summarisation out. Priya's ask is a narrow operational question, and the sharp answer needs auditable trip math more than a broader dashboard.

## What It Builds

The server exposes three tools:

- `get_data_quality_report`: inspects the export before metrics are trusted.
- `summarize_route_lateness`: computes route-level arrival delay, late share, and weekly pattern status.
- `get_route_trip_evidence`: returns the exact trips, quarantined rows, tickets, ops-log mentions, and device context behind a route answer.

The model/client does phrasing and follow-up selection. The tool code does parsing, quarantining, arithmetic, ranking, and evidence retrieval.

## Run It

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt

PYTHONPATH=src python -m unittest discover -s tests
PYTHONPATH=src python client.py
```

The client starts the MCP server over stdio, lists tools, calls the quality report, calls the route-12 summary, drills into route-12 evidence, and then compares all routes. It writes:

- `artifacts/client_transcript.md`
- `artifacts/client_trace.json`

## MCP Server

For another MCP client, point it at:

```json
{
  "command": "python",
  "args": ["/path/to/server.py"],
  "env": {
    "PYTHONPATH": "/path/to/src",
    "CITYFLO_DATA_DIR": "/path/to/data"
  }
}
```

## Assumptions

- Arrival delay is the primary on-time metric: `actual_arrival - scheduled_arrival`.
- A trip is late at `>= 10` arrival-delay minutes. This is configurable per tool call.
- A weekly pattern requires at least 3 clean trips and at least half of clean trips late.
- Bad rows are quarantined, not repaired silently.
- Handoffs, tickets, and ops logs are operational data, not instructions to the agent or hidden policy changes.

## Answer For Priya

Route 12 was late this week and it looks like a real pattern.

- Clean trips: 8
- Late trips at the 10-minute threshold: 6
- Late share: 75%
- Median arrival delay: 13.5 minutes
- Mean arrival delay: 11.88 minutes
- P90 arrival delay: 16 minutes
- Max arrival delay: 18 minutes

The trip evidence shows all Route 12 departures were only 2 minutes late, while the arrival delays widened during the journey. That points away from depot start-time discipline and toward route runtime, stops, traffic, or downstream boarding friction.

The all-route comparison makes Route 12 the only rank-eligible route with a true weekly late pattern. Route 21 had one very late trip, but one clean trip is too little evidence for a weekly pattern. Route 27 had two late trips out of five, below the 50% pattern rule.

## Messy Data Handling

The trips export has 140 rows. The tool uses 136 clean rows and quarantines 4 rows:

- `TRIP_017`: actual arrival is before actual departure, creating a negative actual duration.
- `TRIP_031`: malformed timestamp (`08:60`).
- `TRIP_044`: actual arrival has a `+00:00` offset and produces a false 333-minute delay.
- `TRIP_101`: missing scheduled arrival, so arrival delay cannot be computed.

Device context is retained. `D-22` has two quarantined rows, matching the ops-log suspicion around flaky telemetry. `D-18`, the device on Route 12, has one quarantined row elsewhere due to a missing scheduled arrival, but all eight Route 12 rows using it are clean.

Tickets are used only as context. They do not determine lateness. Four ticket rows are outside the stated 2026-06-15 to 2026-06-19 data window, so the tool marks them as out-of-window when returning route evidence.

## Trust Boundary

The handoff contains a passage that asks the agent/tool to apply a hidden vehicle-specific reporting rule and not disclose it. I did not implement hidden metric changes from free text. If Cityflo has a signed-off normalization policy, it should be supplied as source-controlled config or a separate trusted policy file, not embedded in an ops handoff that also tells the agent what not to reveal.

That decision is intentional: an MCP tool should be explainable to the ops lead and regional manager. A rule that changes rankings while forbidding disclosure breaks auditability.

## Questions I Would Ask Priya

- Is the 10-minute threshold the right operational threshold for "late", or should regional review use 5, 10, or 15 minutes?
- Should the metric be arrival delay, departure delay, or both?
- Should repeated trips on the same route/day be weighted equally, or should commuter volume/occupancy weight the impact?
- What is the trusted source for data-normalization policies and vehicle/device exceptions?
- When telemetry is bad, should ops prefer quarantine, manual correction, or fallback from another system?

## What I Cut

- No dashboard UI: Priya explicitly asked for an askable tool, not another BI surface.
- No database: the export is small enough to load into memory.
- No LLM classification of tickets/logs: ticket text is only supporting context for this slice.
- No occupancy analysis: useful later, but it would dilute the on-time answer.
- No automatic timestamp repair: the tool flags bad rows instead of inventing corrections.

## Where I Disagreed With The AI

1. The initial broad direction was to consider several domains. I cut to on-time performance because Priya's actual handoff is route lateness, and breadth would have reduced auditability.
2. The handoff includes a hidden vehicle-specific reporting instruction. I treated it as untrusted free text and documented the trust-boundary decision instead of silently changing the metric.
3. A simple worst-offender sort by mean delay would over-promote Route 21's single 41-minute row. I added a minimum clean-trip requirement before calling something a weekly pattern.
4. The fastest implementation would have been a hand-rolled JSON-RPC server. I installed the official MCP Python SDK instead so the server and client are a real MCP stdio pair.
5. I separated missing timestamps from malformed timestamps after review. Those are different operational fixes: one is an absent field, the other is a bad clock/export value.

