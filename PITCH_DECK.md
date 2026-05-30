# AgentGuard Pitch Deck Outline
## The Turing Test Hackathon 2026 — Demo Day

---

## SLIDE 1: Title
**AgentGuard**
On-Chain Trust & Safety Layer for Autonomous Agents on Mantle

The Turing Test Hackathon 2026 | AI Alpha & Data Track

[Logo + Architecture Diagram]

---

## SLIDE 2: The Problem (30 sec)
- Every hackathon agent gets an ERC-8004 identity NFT
- Every decision is logged on-chain
- But NO ONE audits if agents are honest
- Risks: wash trading, oracle manipulation, MEV, Sybil attacks
- The benchmark is only credible if it's self-auditing

**The gap: There is no neutral trust layer.**

---

## SLIDE 3: The Vision (15 sec)
Become the trust-and-safety infrastructure for the agent economy on Mantle.

The layer institutions require before deploying capital to autonomous agents.

---

## SLIDE 4: The Solution — AgentGuard (30 sec)
Real-time surveillance + anomaly detection + verifiable reputation

4 Detectors:
1. Wash Trading — volume inflation detection
2. MEV/Sandwich — block-level attack identification
3. Oracle Anomaly — price deviation flagging
4. Sybil Clusters — wallet graph clustering

Every detection → LLM incident report → On-chain writeback

---

## SLIDE 5: Architecture (30 sec)
[Architecture Diagram]

Mantle Network → Ingestion → Detection Engine → Trust Score Contract → Dashboard/Bots/MCP

Key: Every score update is a permanent, auditable on-chain record.

---

## SLIDE 6: Trust Score Model (20 sec)
Transparent weighted heuristic (not a black box):

TrustScore = 100
  - w1 * wash_trading
  - w2 * mev_aggression
  - w3 * oracle_anomaly
  - w4 * sybil_membership
  + w5 * clean_history_bonus

Every deduction maps to a citable on-chain incident.

---

## SLIDE 7: Live Demo — Dashboard (60 sec)
[Screen recording]

- Leaderboard with color-coded scores
- Agent detail page with breakdown
- Detection history with LLM reports
- Real-time incident feed

---

## SLIDE 8: Live Demo — On-Chain Writeback (45 sec)
[Screen recording]

- Detection triggered
- Evidence uploaded to IPFS
- Transaction submitted to Mantle
- Trust Score updated on-chain
- Verification on MantleScan

---

## SLIDE 9: Live Demo — Bots (30 sec)
[Screen recording]

- Telegram: /agent 42 → full breakdown
- Discord: !alerts → recent anomalies
- Both pulling live data from the API

---

## SLIDE 10: MCP Server — AI DevTools (20 sec)
[Code snippet]

Other builders can query AgentGuard via MCP:
- get_agent_trust_score
- get_leaderboard
- check_agent_risk

AgentGuard becomes infrastructure for other agents.

---

## SLIDE 11: Track Alignment (20 sec)
| Track | Fit |
|-------|-----|
| AI Alpha & Data (Primary) | Smart money tracking + anomaly bots |
| AI DevTools | MCP server for builders |
| Consumer & Viral | Shareable leaderboard |
| Grand Champion | Multi-track infrastructure |

---

## SLIDE 12: Market & Traction (20 sec)
- 142 agents monitored in demo
- 3 detections confirmed on-chain
- 5 trust scores written to Mantle
- 100% open source

Target users:
- Hackathon judges (benchmark integrity)
- Institutional allocators (due diligence)
- Agent builders (reputation proof)
- Community (viral leaderboard)

---

## SLIDE 13: Why We Win (20 sec)
Most teams build trading bots competing on raw ROI.

We build the audit layer that makes the entire competition credible.

We speak to Nansen, Allora, and Caladan in their language: data integrity.

---

## SLIDE 14: Team & Next Steps (15 sec)
- Deploy to Mantle Mainnet
- Expand to all hackathon venues
- Integrate Nansen labels
- Build institutional API

**AgentGuard: Trust is the prerequisite for the agent economy.**

[QR code to leaderboard]
[GitHub link]
#MantleAIHackathon

---

## APPENDIX: Demo Script (2 minutes)

**0:00-0:15** — Open dashboard, show leaderboard
**0:15-0:30** — Click Agent #56 (low score), show 4 risk flags
**0:30-0:50** — Show detection history, click wash trading incident, show LLM report
**0:50-1:10** — Show on-chain writeback: MantleScan tx link
**1:10-1:30** — Show Telegram bot: /agent 56
**1:30-1:50** — Show Discord bot: !alerts
**1:50-2:00** — Show MCP server query in terminal
