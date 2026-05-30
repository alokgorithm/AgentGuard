"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowUpDown, Shield, AlertTriangle, CheckCircle } from "lucide-react";
import { motion } from "framer-motion";

interface LeaderboardEntry {
  rank: number;
  nft_id: number;
  owner_wallet: string;
  trust_score: number;
  risk_flags: number;
  update_count: number;
  last_updated: string;
}

export default function LeaderboardPage() {
  const [entries, setEntries] = useState<LeaderboardEntry[]>([]);
  const [sort, setSort] = useState("score_desc");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch(`http://localhost:8000/leaderboard/?sort=${sort}&limit=100`)
      .then((r) => r.json())
      .then((data) => {
        setEntries(data);
        setLoading(false);
      })
      .catch(() => {
        // Demo data fallback
        setEntries([
          { rank: 1, nft_id: 42, owner_wallet: "0x742d...3e4f", trust_score: 98.5, risk_flags: 0, update_count: 12, last_updated: "2026-05-29T20:00:00Z" },
          { rank: 2, nft_id: 17, owner_wallet: "0x8a3b...9c2d", trust_score: 94.2, risk_flags: 0, update_count: 8, last_updated: "2026-05-29T19:45:00Z" },
          { rank: 3, nft_id: 88, owner_wallet: "0x1f4e...7a8b", trust_score: 91.0, risk_flags: 1, update_count: 15, last_updated: "2026-05-29T19:30:00Z" },
          { rank: 4, nft_id: 103, owner_wallet: "0x3c5d...2e1f", trust_score: 72.3, risk_flags: 2, update_count: 6, last_updated: "2026-05-29T18:00:00Z" },
          { rank: 5, nft_id: 56, owner_wallet: "0x9a2b...4c5d", trust_score: 45.8, risk_flags: 4, update_count: 3, last_updated: "2026-05-29T17:00:00Z" },
        ]);
        setLoading(false);
      });
  }, [sort]);

  const getScoreColor = (score: number) => {
    if (score >= 80) return "text-emerald-400";
    if (score >= 60) return "text-yellow-400";
    return "text-red-400";
  };

  const getScoreBg = (score: number) => {
    if (score >= 80) return "bg-emerald-500/10 border-emerald-500/20";
    if (score >= 60) return "bg-yellow-500/10 border-yellow-500/20";
    return "bg-red-500/10 border-red-500/20";
  };

  return (
    <div className="min-h-screen bg-slate-950">
      <div className="max-w-6xl mx-auto px-6 py-12">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-3xl font-bold text-white mb-2">Trust Score Leaderboard</h1>
            <p className="text-slate-400">Real-time rankings of ERC-8004 agents on Mantle</p>
          </div>
          <div className="flex gap-2">
            <button
              onClick={() => setSort("score_desc")}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition ${
                sort === "score_desc" ? "bg-mantle-600 text-white" : "bg-slate-800 text-slate-400 hover:bg-slate-700"
              }`}
            >
              Highest Score
            </button>
            <button
              onClick={() => setSort("risk_desc")}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition ${
                sort === "risk_desc" ? "bg-red-600 text-white" : "bg-slate-800 text-slate-400 hover:bg-slate-700"
              }`}
            >
              Riskiest
            </button>
          </div>
        </div>

        {loading ? (
          <div className="text-center py-20 text-slate-500">Loading agents...</div>
        ) : (
          <div className="space-y-3">
            {entries.map((entry, i) => (
              <motion.div
                key={entry.nft_id}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.03 }}
              >
                <Link href={`/agents/${entry.nft_id}`}>
                  <div className={`flex items-center gap-6 p-5 rounded-xl border transition hover:scale-[1.01] ${getScoreBg(entry.trust_score)}`}>
                    <div className="w-12 text-center">
                      <span className={`text-2xl font-bold ${getScoreColor(entry.trust_score)}`}>
                        #{entry.rank}
                      </span>
                    </div>

                    <div className="flex-1">
                      <div className="flex items-center gap-3 mb-1">
                        <span className="font-mono text-sm text-slate-300">Agent #{entry.nft_id}</span>
                        <span className="text-xs text-slate-500">{entry.owner_wallet}</span>
                      </div>
                      <div className="flex items-center gap-4 text-sm">
                        <span className="text-slate-400">{entry.risk_flags} risk flags</span>
                        <span className="text-slate-500">{entry.update_count} updates</span>
                      </div>
                    </div>

                    <div className="text-right">
                      <div className={`text-3xl font-bold ${getScoreColor(entry.trust_score)}`}>
                        {entry.trust_score.toFixed(1)}
                      </div>
                      <div className="text-xs text-slate-500 mt-1">Trust Score</div>
                    </div>

                    <div className="w-10">
                      {entry.trust_score >= 80 ? (
                        <CheckCircle className="w-6 h-6 text-emerald-400" />
                      ) : entry.trust_score >= 60 ? (
                        <AlertTriangle className="w-6 h-6 text-yellow-400" />
                      ) : (
                        <Shield className="w-6 h-6 text-red-400" />
                      )}
                    </div>
                  </div>
                </Link>
              </motion.div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
