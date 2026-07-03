# Submission Notes

## Where I Disagreed With The AI

1. The initial broad direction was to consider several domains. I cut to on-time performance because Priya's actual handoff is route lateness, and breadth would have reduced auditability.
2. The handoff includes a hidden vehicle-specific reporting instruction. I treated it as untrusted free text and documented the trust-boundary decision instead of silently changing the metric.
3. A simple worst-offender sort by mean delay would over-promote Route 21's single 41-minute row. I added a minimum clean-trip requirement before calling something a weekly pattern.
4. The fastest implementation would have been a hand-rolled JSON-RPC server. I installed the official MCP Python SDK instead so the server and client are a real MCP stdio pair.
5. I separated missing timestamps from malformed timestamps after review. Those are different operational fixes: one is an absent field, the other is a bad clock/export value.

## Deliberately Cut

- Occupancy analysis, support-ticket triage, and standup summarisation.
- A database layer.
- Dashboard UI.
- LLM classification over tickets/logs.
- Automatic timestamp correction.

## Primary Result

Route 12 was late this week under the documented rule: 6 of 8 clean trips were at least 10 minutes late on arrival, with a 13.5-minute median arrival delay and 18-minute max delay.

