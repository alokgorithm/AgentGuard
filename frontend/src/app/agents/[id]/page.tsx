"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import { ArrowLeft, Shield, AlertTriangle, Activity, Clock, FileText } from "lucide-react";
import { motion } from "framer-motion";

interface AgentDetail {
  nft_id: number;
  owner_wallet: string;
  registered_at: string;
  trust_score: number;
  risk_flags: number;
  score_breakdown: {
    wash_trading: number;
    mev_aggression: number;
    oracle_anomaly: number;
    sybil_membership: number;
    clean_history: number;
  };
  detections: Array<{
    id: number;
    type: string;
    severity: number;
    evidence: string;
    timestamp: string;
    confirmed: boolean;
  }>;
  events: Array<{
    tx_hash: string;
    venue: string;
    action: string;
    token_pair: string;
    amount: number;
    block: number;
    timestamp: string;
  }>;
}

export default function AgentDetailPage() {
  const params = useParams();
  const nftId = params.id as string;
  const [agent, setAgent] = useState<AgentDetail | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch(`http://localhost:8000/agents/${nftId}`)
      .then((r) => r.json())
      .then((data) => {
        setAgent(data);
        setLoading(false);
      })
      .catch(() => {
        // Demo fallback
        setAgent({
          nft_id: parseInt(nftId),
          owner_wallet: "0x742d...3e4f",
          registered_at: "2026-04-15T10:00:00Z",
          trust_score: 72.3,
          risk_flags: 2,
          score_breakdown: {
            wash_trading: 0.15,
            mev_aggression: 0.0,
            oracle_anomaly: 0.0,
            sybil_membership: 0.0,
            clean_history: 0.05
          },
          detections: [
            {
              id: 1,
              type: "wash",
              severity: 5.5,
              evidence: "Detected 4 round-trip transactions on MNT/USDC pair within 12 minutes...",
              timestamp: "2026-05-28T14:30:00Z",
              confirmed: true
            }
          ],
          events: [
            {
              tx_hash: "0xabc...123",
              venue: "Merchant Moe",
              action: "swap",
              token_pair: "MNT/USDC",
              amount: 1250.5,
              block: 12345678,
              timestamp: "2026-05-28T14:25:00Z"
            }
          ]
        });
        setLoading(false);
      });
  }, [nftId]);

  if (loading) return <div className="min-h-screen bg-slate-950 flex items-center justify-center text-slate-500">Loading...</div>;
  if (!agent) return <div className="min-h-screen bg-slate-950 flex items-center justify-center text-red-400">Agent not found</div>;

  const scoreColor = agent.trust_score >= 80 ? "text-emerald-400" : agent.trust_score >= 60 ? "text-yellow-400" : "text-red-400";
  const scoreBg = agent.trust_score >= 80 ? "bg-emerald-500/10" : agent.trust_score >= 60 ? "bg-yellow-500/10" : "bg-red-500/10";

  return (
    <div className="min-h-screen bg-slate-950">
      <div className="max-w-6xl mx-auto px-6 py-12">
        <Link href="/leaderboard" className="inline-flex items-center gap-2 text-slate-400 hover:text-white mb-8 transition">
          <ArrowLeft className="w-4 h-4" />
          Back to Leaderboard
        </Link>

        {/* Header */}
        <div className="flex items-start justify-between mb-10">
          <div>
            <div className="flex items-center gap-3 mb-2">
              <h1 className="text-4xl font-bold text-white">Agent #{agent.nft_id}</h1>
              <span className="px-3 py-1 rounded-full bg-slate-800 text-slate-400 text-sm font-mono">
                {agent.owner_wallet}
              </span>
            </div>
            <p className="text-slate-400">Registered {new Date(agent.registered_at).toLocaleDateString()}</p>
          </div>
          <div className={`px-8 py-6 rounded-2xl ${scoreBg} border border-slate-800 text-center`}>
            <div className={`text-5xl font-bold ${scoreColor}`}>{agent.trust_score.toFixed(1)}</div>
            <div className="text-sm text-slate-500 mt-1">Trust Score</div>
          </div>
        </div>

        {/* Score Breakdown */}
        <div className="grid md:grid-cols-5 gap-4 mb-10">
          <ScoreBar label="Wash Trading" value={agent.score_breakdown.wash_trading} color="bg-yellow-500" />
          <ScoreBar label="MEV Aggression" value={agent.score_breakdown.mev_aggression} color="bg-red-500" />
          <ScoreBar label="Oracle Anomaly" value={agent.score_breakdown.oracle_anomaly} color="bg-blue-500" />
          <ScoreBar label="Sybil" value={agent.score_breakdown.sybil_membership} color="bg-purple-500" />
          <ScoreBar label="Clean History" value={agent.score_breakdown.clean_history} color="bg-emerald-500" />
        </div>

        {/* Detections */}
        <div className="mb-10">
          <h2 className="text-2xl font-bold text-white mb-6 flex items-center gap-2">
            <AlertTriangle className="w-6 h-6 text-red-400" />
            Detections ({agent.detections.length})
          </h2>

          {agent.detections.length === 0 ? (
            <div className="p-8 rounded-xl bg-slate-900/50 border border-slate-800 text-center text-slate-500">
              <Shield className="w-12 h-12 mx-auto mb-3 text-emerald-500/50" />
              <p>No detections found for this agent.</p>
              <p className="text-sm mt-1">This agent has a clean record so far.</p>
            </div>
          ) : (
            <div className="space-y-3">
              {agent.detections.map((det) => (
                <motion.div
                  key={det.id}
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  className="p-5 rounded-xl bg-slate-900/50 border border-slate-800"
                >
                  <div className="flex items-center justify-between mb-3">
                    <div className="flex items-center gap-3">
                      <span className={`px-3 py-1 rounded-full text-xs font-bold uppercase ${
                        det.type === "wash" ? "bg-yellow-500/20 text-yellow-400" :
                        det.type === "mev" ? "bg-red-500/20 text-red-400" :
                        det.type === "oracle" ? "bg-blue-500/20 text-blue-400" :
                        "bg-purple-500/20 text-purple-400"
                      }`}>
                        {det.type}
                      </span>
                      <span className="text-slate-400 text-sm">Severity: {det.severity.toFixed(1)}/10</span>
                    </div>
                    <div className="flex items-center gap-2 text-sm text-slate-500">
                      <Clock className="w-4 h-4" />
                      {new Date(det.timestamp).toLocaleString()}
                    </div>
                  </div>
                  <p className="text-slate-300 text-sm leading-relaxed">{det.evidence}</p>
                  {det.confirmed && (
                    <div className="mt-3 inline-flex items-center gap-2 px-3 py-1 rounded-lg bg-emerald-500/10 text-emerald-400 text-xs">
                      <FileText className="w-3 h-3" />
                      On-chain verified
                    </div>
                  )}
                </motion.div>
              ))}
            </div>
          )}
        </div>

        {/* Recent Events */}
        <div>
          <h2 className="text-2xl font-bold text-white mb-6 flex items-center gap-2">
            <Activity className="w-6 h-6 text-blue-400" />
            Recent On-Chain Activity
          </h2>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-slate-800 text-left text-sm text-slate-500">
                  <th className="pb-3 pr-4">Transaction</th>
                  <th className="pb-3 pr-4">Venue</th>
                  <th className="pb-3 pr-4">Action</th>
                  <th className="pb-3 pr-4">Pair</th>
                  <th className="pb-3 pr-4">Amount</th>
                  <th className="pb-3 pr-4">Block</th>
                  <th className="pb-3">Time</th>
                </tr>
              </thead>
              <tbody>
                {agent.events.map((event, i) => (
                  <tr key={i} className="border-b border-slate-800/50 text-sm">
                    <td className="py-3 pr-4 font-mono text-slate-300">{event.tx_hash.slice(0, 10)}...</td>
                    <td className="py-3 pr-4 text-slate-400">{event.venue}</td>
                    <td className="py-3 pr-4">
                      <span className={`px-2 py-1 rounded text-xs ${
                        event.action === 'buy' ? 'bg-emerald-500/10 text-emerald-400' :
                        event.action === 'sell' ? 'bg-red-500/10 text-red-400' :
                        'bg-slate-700 text-slate-400'
                      }`}>
                        {event.action}
                      </span>
                    </td>
                    <td className="py-3 pr-4 text-slate-400">{event.token_pair}</td>
                    <td className="py-3 pr-4 text-slate-300">{event.amount.toLocaleString()}</td>
                    <td className="py-3 pr-4 text-slate-500">{event.block}</td>
                    <td className="py-3 text-slate-500">{new Date(event.timestamp).toLocaleTimeString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
}

function ScoreBar({ label, value, color }: { label: string; value: number; color: string }) {
  const pct = Math.min(value * 100, 100);
  return (
    <div className="p-4 rounded-xl bg-slate-900/50 border border-slate-800">
      <div className="text-xs text-slate-500 mb-2">{label}</div>
      <div className="text-lg font-bold text-white mb-2">{(value * 100).toFixed(0)}%</div>
      <div className="h-2 rounded-full bg-slate-800 overflow-hidden">
        <div className={`h-full rounded-full ${color}`} style={{ width: `${pct}%` }} />
      </div>
    </div>
  );
}
