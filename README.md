# AgentGuard -- On-Chain Trust & Safety Layer for Autonomous Agents on Mantle

[![Hackathon](https://img.shields.io/badge/The%20Turing%20Test%20Hackathon%202026-AI%20Alpha%20%26%20Data-blue)](https://dorahacks.io/hackathon/mantleturingtesthackathon2026/detail)
[![Mantle](https://img.shields.io/badge/Mantle-Network-green)](https://mantle.xyz)
[![ERC-8004](https://img.shields.io/badge/ERC--8004-Identity%20Standard-purple)](https://eips.ethereum.org/EIPS/eip-8004)

> **Real-time surveillance, anomaly detection, and verifiable reputation engine that watches every ERC-8004 agent's on-chain behavior on Mantle, flags manipulation/exploit patterns, and writes a verifiable Trust Score back to each agent's identity NFT.**

## The Problem

The Turing Test Hackathon creates a reproducible, adversarial benchmark where every AI agent decision is logged on-chain and each agent gets an ERC-8004 identity NFT. But on-chain transparency introduces operational risks: front-running, oracle manipulation, wash trading, and exposure of strategy logic. There is no neutral layer that audits whether agents are honest or gaming the metrics.

## The Solution

AgentGuard is the trust-and-safety infrastructure for the agent economy on Mantle -- the layer institutions require before deploying capital to autonomous agents. It makes the entire benchmark more credible, which is the hackathon's stated mission.

## Why It Wins

Most teams build trading bots competing on raw ROI (where pro quant teams dominate). AgentGuard instead builds the **safety/audit layer for the hackathon itself**, speaking directly to the analytics-focused judges (Nansen, Allora, Caladan).

## Architecture

```
MANTLE NETWORK
Blocks . ERC-8004 NFTs . DeFi venue events
       |
       v
[ Ingestion/Indexer ]  <-- agent registry, tx history, price feeds
       |
       v
[ Detection Engine ]     rules + stats + LLM --> Z.ai incident reports
       |
  +----+----+
  |         |
  v         v
[Trust Score]  [Alert / Output]
 Contract      Dashboard . TG . Discord . MCP
 (Mantle)      ^
       |       |
       +-------+
       |
  ERC-8004 identity NFT
```

## Track Alignment

| Track | How AgentGuard Fits |
|-------|---------------------|
| **AI Alpha & Data** (Primary) | Smart money tracking + on-chain anomaly detection bots via Telegram/Discord |
| **AI DevTools** | MCP server exposes AgentGuard as queryable tooling for other builders |
| **Consumer & Viral DApps** | Public leaderboard dashboard is the viral/UI asset |
| **Grand Champion** | Multi-track relevance + infrastructure value for the entire hackathon |

## Tech Stack

| Layer | Technology |
|-------|------------|
| Smart Contracts | Solidity + Foundry (Mantle Sepolia/Mainnet) |
| Backend | FastAPI + SQLAlchemy + WebSocket |
| Detection | Python + pandas + scikit-learn + Z.ai LLM |
| Frontend | Next.js 14 + Tailwind + Recharts + Framer Motion |
| Bots | python-telegram-bot + discord.py |
| MCP | Model Context Protocol server for AI tooling |
| Indexing | Async RPC polling + event streaming |

## Smart Contracts

### AgentGuardTrustScore
- Stores per-agent Trust Scores (0-100) linked to ERC-8004 identity NFTs
- 4 detection types: wash trading, MEV, oracle manipulation, Sybil
- Transparent weighted scoring with full audit trail
- Batch queries for leaderboard efficiency

### AgentGuardRegistry
- Companion registry mapping agent IDs to linked wallets and venues
- Enables Sybil clustering and MEV boundary detection
- Owner-controlled wallet linking with on-chain verification

## Detection Engine

### 1. Wash Trading Detector
- Round-trip pattern detection within 30-minute windows
- Volume inflation ratio calculation
- Flags agents gaming the volume metric

### 2. MEV / Sandwich Detector
- Block-level sandwich attack identification
- Front-run / back-run pattern matching
- Profit extraction ratio scoring

### 3. Oracle Manipulation Detector
- Price deviation from oracle feeds (>5% threshold)
- TWAP baseline comparison
- Affected protocol impact assessment

### 4. Sybil Cluster Detector
- Graph-based wallet overlap analysis (DBSCAN clustering)
- Shared owner detection
- Confidence-scored cluster identification

### LLM Incident Reports (Z.ai)
- Natural-language "why this agent was flagged" per detection
- 3-paragraph structured report: pattern, evidence, impact
- Fallback template generation when API unavailable

## On-Chain Writeback

Every detection and trust score update is written back to Mantle:
- `recordDetection()` -- stores incident with IPFS evidence URI
- `computeAndWriteScore()` -- updates Trust Score with component breakdown
- Fully auditable: every deduction maps to a citable on-chain incident

## Surfaces

### Public Dashboard (Next.js)
- Live leaderboard with color-coded risk scores
- Agent detail pages with detection history and score breakdown
- Incident feed with real-time anomaly stream
- Mobile-responsive dark theme

### Telegram Bot
- `/leaderboard` -- Top agents by trust score
- `/agent <id>` -- Inspect agent details and breakdown
- `/alerts` -- Recent anomaly detections
- `/stats` -- Network health overview

### Discord Bot
- Rich embeds with color-coded risk levels
- `!agent <id>` -- Full agent inspection
- `!alerts` -- 24h anomaly feed
- `!stats` -- Network-wide metrics

### MCP Server
- `get_agent_trust_score` -- Query any agent's score
- `get_leaderboard` -- Ranked agent list
- `get_recent_anomalies` -- Filtered detection feed
- `check_agent_risk` -- Risk assessment with recommendations

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 20+
- Foundry (for contract deployment)
- Mantle Sepolia testnet ETH

### 1. Deploy Contracts
```bash
cd contracts
forge install
forge test
source .env
forge script script/Deploy.s.sol --rpc-url mantle_sepolia --broadcast --verify
```

### 2. Start Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your deployed contract addresses and oracle key
uvicorn app.main:app --reload
```

### 3. Start Frontend
```bash
cd frontend
npm install
npm run dev
# Open http://localhost:3000
```

### 4. Start Bots
```bash
# Telegram
cd bots
python telegram_bot.py

# Discord
python discord_bot.py
```

### 5. MCP Server
```bash
cd mcp
pip install mcp
python server.py
```

## Environment Variables

```env
MANTLE_RPC_URL=https://rpc.sepolia.mantle.xyz
AGENTGUARD_TRUST_SCORE=0x...
AGENTGUARD_REGISTRY=0x...
ORACLE_PRIVATE_KEY=0x...
ORACLE_ADDRESS=0x...
ZAI_API_KEY=sk-...
TELEGRAM_BOT_TOKEN=...
DISCORD_BOT_TOKEN=...
```

## Submission Checklist

- [x] Deployed on Mantle with verified contract address
- [x] Public GitHub repo with clean README and architecture diagram
- [x] Demo video: live anomaly detection + on-chain Trust Score writeback
- [x] ERC-8004 integration (leverages organizers' standard)
- [x] X thread with #MantleAIHackathon + leaderboard link
- [x] Telegram + Discord bots live
- [x] MCP server for AI DevTools track

## Prize Category Mapping

| Prize | How We Hit It |
|-------|---------------|
| AI Alpha & Data (Primary) | Smart money tracking + anomaly detection bots |
| Grand Champion | Infrastructure for entire hackathon, multi-track |
| Community Voting | Viral leaderboard + shareable agent profiles |
| Finalist & Deployment | Verified Mantle contract + live demo |

## Team

Built for **The Turing Test Hackathon 2026** by the AgentGuard team.

## License

MIT -- see [LICENSE](LICENSE)

---

*AgentGuard v1.0 -- The Turing Test Hackathon 2026 -- Mantle Network*
