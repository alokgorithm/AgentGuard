#!/usr/bin/env python3
"""AgentGuard MCP Server -- Model Context Protocol for AI Builders

Exposes AgentGuard as queryable tooling for other builders and autonomous agents.
Compatible with Claude Desktop, Cursor, and any MCP client.

The Turing Test Hackathon 2026 -- AI DevTools Track relevance.
"""

import asyncio
import json
from typing import Any, Dict, List, Optional
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import TextContent, Tool
import httpx

API_BASE = "http://localhost:8000"

app = Server("agentguard")

@app.list_tools()
async def list_tools() -> List[Tool]:
    return [
        Tool(
            name="get_agent_trust_score",
            description="Get the trust score and risk breakdown for an ERC-8004 agent on Mantle",
            inputSchema={
                "type": "object",
                "properties": {
                    "agent_id": {
                        "type": "integer",
                        "description": "The ERC-8004 NFT token ID of the agent"
                    }
                },
                "required": ["agent_id"]
            }
        ),
        Tool(
            name="get_leaderboard",
            description="Get the top agents ranked by trust score",
            inputSchema={
                "type": "object",
                "properties": {
                    "limit": {
                        "type": "integer",
                        "description": "Number of agents to return (default 10)",
                        "default": 10
                    },
                    "sort": {
                        "type": "string",
                        "enum": ["score_desc", "score_asc", "risk_desc"],
                        "description": "Sort order",
                        "default": "score_desc"
                    }
                }
            }
        ),
        Tool(
            name="get_recent_anomalies",
            description="Get recent anomaly detections across the Mantle agent network",
            inputSchema={
                "type": "object",
                "properties": {
                    "hours": {
                        "type": "integer",
                        "description": "Lookback window in hours (default 24)",
                        "default": 24
                    },
                    "detection_type": {
                        "type": "string",
                        "enum": ["wash", "mev", "oracle", "sybil"],
                        "description": "Filter by detection type"
                    }
                }
            }
        ),
        Tool(
            name="get_network_stats",
            description="Get overall network health statistics",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="check_agent_risk",
            description="Check if an agent is flagged for any risk and get recommendations",
            inputSchema={
                "type": "object",
                "properties": {
                    "agent_id": {
                        "type": "integer",
                        "description": "The ERC-8004 NFT token ID"
                    }
                },
                "required": ["agent_id"]
            }
        ),
        Tool(
            name="audit_transaction",
            description="Audit a pending transaction for security risks before signing. Returns a risk score and recommendations.",
            inputSchema={
                "type": "object",
                "properties": {
                    "from_address": {
                        "type": "string",
                        "description": "Sender wallet address"
                    },
                    "to_address": {
                        "type": "string",
                        "description": "Target contract or wallet address"
                    },
                    "value_mnt": {
                        "type": "number",
                        "description": "MNT value being sent (in ether units)"
                    },
                    "calldata": {
                        "type": "string",
                        "description": "Hex-encoded calldata (optional)",
                        "default": "0x"
                    },
                    "agent_id": {
                        "type": "integer",
                        "description": "ERC-8004 agent ID of the sender (optional for context)"
                    }
                },
                "required": ["from_address", "to_address"]
            }
        )
    ]

@app.call_tool()
async def call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
    async with httpx.AsyncClient() as client:
        if name == "get_agent_trust_score":
            agent_id = arguments["agent_id"]
            resp = await client.get(f"{API_BASE}/agents/{agent_id}")
            data = resp.json()

            nft_id = data["nft_id"]
            score = round(data["trust_score"], 1)
            flags = data["risk_flags"]
            owner = data["owner_wallet"]

            wash = round(data["score_breakdown"]["wash_trading"] * 100, 1)
            mev = round(data["score_breakdown"]["mev_aggression"] * 100, 1)
            oracle = round(data["score_breakdown"]["oracle_anomaly"] * 100, 1)
            sybil = round(data["score_breakdown"]["sybil_membership"] * 100, 1)
            clean = round(data["score_breakdown"]["clean_history"] * 100, 1)

            detections_count = len(data["detections"])
            events_count = len(data["events"])

            text = (
                f"Agent #{nft_id} Trust Analysis\n\n"
                f"Trust Score: {score}/100\n"
                f"Risk Flags: {flags}\n"
                f"Owner: {owner}\n\n"
                f"Score Breakdown:\n"
                f"- Wash Trading Signal: {wash}%\n"
                f"- MEV Aggression Signal: {mev}%\n"
                f"- Oracle Anomaly Signal: {oracle}%\n"
                f"- Sybil Membership Signal: {sybil}%\n"
                f"- Clean History Bonus: {clean}%\n\n"
                f"Recent Detections: {detections_count}\n"
                f"Recent Events: {events_count}"
            )
            return [TextContent(type="text", text=text)]

        elif name == "get_leaderboard":
            limit = arguments.get("limit", 10)
            sort = arguments.get("sort", "score_desc")
            resp = await client.get(f"{API_BASE}/leaderboard/?limit={limit}&sort={sort}")
            data = resp.json()

            text = "AgentGuard Trust Score Leaderboard\n\n"
            for entry in data:
                status = "✅" if entry["trust_score"] >= 80 else "⚠️" if entry["trust_score"] >= 60 else "🚨"
                rank = entry["rank"]
                nft_id = entry["nft_id"]
                score = round(entry["trust_score"], 1)
                flags = entry["risk_flags"]
                text += f"{status} #{rank} Agent {nft_id}: {score} ({flags} flags)\n"

            return [TextContent(type="text", text=text)]

        elif name == "get_recent_anomalies":
            hours = arguments.get("hours", 24)
            det_type = arguments.get("detection_type")

            url = f"{API_BASE}/incidents/feed?hours={hours}&limit=20"
            if det_type:
                url += f"&detection_type={det_type}"

            resp = await client.get(url)
            data = resp.json()

            if not data:
                return [TextContent(type="text", text="No anomalies detected in the specified window. The network is healthy.")]

            text = f"Recent Anomalies (last {hours}h)\n\n"
            for item in data:
                det_type_str = item["type"].upper()
                agent_id = item["agent_id"]
                severity = round(item["severity"], 1)
                title = item["title"]
                summary = item["summary"][:120]
                text += f"[{det_type_str}] Agent #{agent_id} -- Severity {severity}/10\n"
                text += f"  {title}\n"
                text += f"  {summary}...\n\n"

            return [TextContent(type="text", text=text)]

        elif name == "get_network_stats":
            resp = await client.get(f"{API_BASE}/leaderboard/stats")
            data = resp.json()

            total = data["total_agents"]
            avg = data["average_score"]
            flagged = data["flagged_agents"]
            healthy = data["healthy_percentage"]

            text = (
                f"AgentGuard Network Health\n\n"
                f"Total Agents Monitored: {total}\n"
                f"Average Trust Score: {avg}\n"
                f"Flagged Agents: {flagged}\n"
                f"Healthy Network Percentage: {healthy}%\n\n"
                f"Interpretation:\n"
                f"- A healthy network has >80% of agents above 70 trust score\n"
                f"- Flagged agents require manual review before capital allocation\n"
                f"- Scores update every 5 minutes from on-chain data"
            )
            return [TextContent(type="text", text=text)]

        elif name == "check_agent_risk":
            agent_id = arguments["agent_id"]
            resp = await client.get(f"{API_BASE}/agents/{agent_id}")
            data = resp.json()

            score = data["trust_score"]
            flags = data["risk_flags"]

            if score >= 80 and flags == 0:
                recommendation = "LOW RISK -- This agent has a clean record. Suitable for institutional allocation."
            elif score >= 60:
                recommendation = "MEDIUM RISK -- Review detections before allocation. Consider position sizing limits."
            else:
                recommendation = "HIGH RISK -- Significant anomalies detected. Avoid allocation until resolved."

            wash = round(data["score_breakdown"]["wash_trading"] * 100, 1)
            mev = round(data["score_breakdown"]["mev_aggression"] * 100, 1)
            oracle = round(data["score_breakdown"]["oracle_anomaly"] * 100, 1)
            sybil = round(data["score_breakdown"]["sybil_membership"] * 100, 1)

            text = (
                f"Risk Assessment for Agent #{agent_id}\n\n"
                f"Trust Score: {score:.1f}/100\n"
                f"Risk Flags: {flags}\n\n"
                f"Recommendation: {recommendation}\n\n"
                f"Breakdown:\n"
                f"- Wash Trading: {wash}%\n"
                f"- MEV Aggression: {mev}%\n"
                f"- Oracle Anomaly: {oracle}%\n"
                f"- Sybil: {sybil}%\n\n"
                f"View full details: https://agentguard.xyz/agents/{agent_id}"
            )
            return [TextContent(type="text", text=text)]

        elif name == "audit_transaction":
            from_addr = arguments["from_address"]
            to_addr = arguments["to_address"]
            value = arguments.get("value_mnt", 0)
            calldata = arguments.get("calldata", "0x")
            agent_id = arguments.get("agent_id")

            # --- Heuristic risk checks ---
            risks = []
            risk_score = 0

            # 1. High-value transfer check
            if value and value > 100:
                risks.append(f"HIGH VALUE: Sending {value} MNT (>${value * 0.60:.0f} USD)")
                risk_score += 3

            # 2. Empty calldata to contract (potential phishing)
            if calldata == "0x" and value and value > 0:
                risks.append("BARE TRANSFER: Sending native MNT with no calldata — verify recipient is not a contract trap")
                risk_score += 1

            # 3. Known malicious function selectors (example set)
            suspicious_selectors = {
                "0x095ea7b3": "approve (unlimited token approval risk)",
                "0xa22cb465": "setApprovalForAll (NFT approval risk)",
            }
            if len(calldata) >= 10:
                selector = calldata[:10].lower()
                if selector in suspicious_selectors:
                    risks.append(f"APPROVAL CALL: {suspicious_selectors[selector]} — verify spender")
                    risk_score += 2

            # 4. Agent trust score cross-reference
            agent_context = ""
            if agent_id:
                try:
                    agent_resp = await client.get(f"{API_BASE}/agents/{agent_id}")
                    agent_data = agent_resp.json()
                    ts = agent_data.get("trust_score", 0)
                    flags = agent_data.get("risk_flags", 0)
                    agent_context = f"\nSender Agent #{agent_id} Trust Score: {ts:.1f}/100 ({flags} flags)"
                    if ts < 60:
                        risks.append(f"LOW TRUST SENDER: Agent #{agent_id} has trust score {ts:.1f}")
                        risk_score += 3
                except Exception:
                    agent_context = f"\nSender Agent #{agent_id}: unable to fetch trust data"

            # Classify overall risk
            if risk_score >= 5:
                verdict = "🚨 HIGH RISK — Review carefully before signing"
            elif risk_score >= 2:
                verdict = "⚠️ MEDIUM RISK — Proceed with caution"
            else:
                verdict = "✅ LOW RISK — Transaction appears safe"

            risk_details = "\n".join(f"  • {r}" for r in risks) if risks else "  • No suspicious patterns detected"

            text = (
                f"AgentGuard Transaction Audit\n\n"
                f"From: {from_addr}\n"
                f"To:   {to_addr}\n"
                f"Value: {value} MNT\n"
                f"Calldata: {calldata[:20]}{'...' if len(calldata) > 20 else ''}\n"
                f"{agent_context}\n\n"
                f"Verdict: {verdict}\n"
                f"Risk Score: {risk_score}/10\n\n"
                f"Findings:\n{risk_details}\n\n"
                f"Powered by AgentGuard — On-chain Trust & Safety for Mantle"
            )
            return [TextContent(type="text", text=text)]

        else:
            return [TextContent(type="text", text=f"Unknown tool: {name}")]

async def main():
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )

if __name__ == "__main__":
    asyncio.run(main())
