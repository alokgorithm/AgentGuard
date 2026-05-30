"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { Search, Filter, Shield } from "lucide-react";

interface Agent {
  id: number;
  nft_id: number;
  owner_wallet: string;
  trust_score: number;
  risk_flags: number;
  active: boolean;
}

export default function AgentsPage() {
  const [agents, setAgents] = useState<Agent[]>([]);
  const [filter, setFilter] = useState("");
  const [riskOnly, setRiskOnly] = useState(false);

  useEffect(() => {
    let url = "http://localhost:8000/agents/";
    const params = new URLSearchParams();
    if (riskOnly) params.append("risk_only", "true");
    if (params.toString()) url += "?" + params.toString();

    fetch(url)
      .then((r) => r.json())
      .then(setAgents)
      .catch(() => setAgents([]));
  }, [riskOnly]);

  const filtered = agents.filter((a) =>
    filter === "" ||
    a.nft_id.toString().includes(filter) ||
    a.owner_wallet.toLowerCase().includes(filter.toLowerCase())
  );

  return (
    <div className="min-h-screen bg-slate-950">
      <div className="max-w-6xl mx-auto px-6 py-12">
        <h1 className="text-3xl font-bold text-white mb-2">All Agents</h1>
        <p className="text-slate-400 mb-8">Browse and inspect every ERC-8004 agent on Mantle</p>

        <div className="flex gap-4 mb-8">
          <div className="relative flex-1">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-slate-500" />
            <input
              type="text"
              placeholder="Search by agent ID or wallet..."
              value={filter}
              onChange={(e) => setFilter(e.target.value)}
              className="w-full pl-10 pr-4 py-3 rounded-xl bg-slate-900 border border-slate-800 text-white placeholder-slate-500 focus:outline-none focus:border-mantle-500"
            />
          </div>
          <button
            onClick={() => setRiskOnly(!riskOnly)}
            className={`px-4 py-3 rounded-xl border flex items-center gap-2 transition ${
              riskOnly ? "bg-red-500/10 border-red-500/30 text-red-400" : "bg-slate-900 border-slate-800 text-slate-400"
            }`}
          >
            <Filter className="w-4 h-4" />
            Risk Only
          </button>
        </div>

        <div className="grid gap-3">
          {filtered.map((agent) => (
            <Link key={agent.nft_id} href={`/agents/${agent.nft_id}`}>
              <div className="flex items-center gap-4 p-4 rounded-xl bg-slate-900/50 border border-slate-800 hover:border-slate-700 transition">
                <div className="w-10 h-10 rounded-lg bg-slate-800 flex items-center justify-center">
                  <Shield className="w-5 h-5 text-slate-400" />
                </div>
                <div className="flex-1">
                  <div className="font-mono text-sm text-white">Agent #{agent.nft_id}</div>
                  <div className="text-xs text-slate-500">{agent.owner_wallet}</div>
                </div>
                <div className="text-right">
                  <div className={`text-lg font-bold ${
                    agent.trust_score >= 80 ? "text-emerald-400" :
                    agent.trust_score >= 60 ? "text-yellow-400" : "text-red-400"
                  }`}>
                    {agent.trust_score?.toFixed(1) ?? "100.0"}
                  </div>
                  <div className="text-xs text-slate-500">{agent.risk_flags} flags</div>
                </div>
              </div>
            </Link>
          ))}
        </div>
      </div>
    </div>
  );
}
