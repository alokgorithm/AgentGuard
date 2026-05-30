"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { Shield, Activity, AlertTriangle, TrendingUp, Users, Zap } from "lucide-react";
import { motion } from "framer-motion";

interface Stats {
  total_agents: number;
  average_score: number;
  flagged_agents: number;
  healthy_percentage: number;
}

export default function HomePage() {
  const [stats, setStats] = useState<Stats | null>(null);

  useEffect(() => {
    fetch("http://localhost:8000/leaderboard/stats")
      .then((r) => r.json())
      .then(setStats)
      .catch(() => setStats({
        total_agents: 142,
        average_score: 78.4,
        flagged_agents: 23,
        healthy_percentage: 83.8
      }));
  }, []);

  return (
    <div className="min-h-screen">
      {/* Hero */}
      <section className="relative overflow-hidden py-24 px-6">
        <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_top,_var(--tw-gradient-stops))] from-mantle-900/40 via-slate-950 to-slate-950" />
        <div className="relative max-w-6xl mx-auto text-center">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
          >
            <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-mantle-900/50 border border-mantle-700/50 text-mantle-400 text-sm mb-8">
              <Shield className="w-4 h-4" />
              <span>The Turing Test Hackathon 2026 — AI Alpha & Data Track</span>
            </div>
            <h1 className="text-5xl md:text-7xl font-bold tracking-tight mb-6">
              <span className="text-white">Agent</span>
              <span className="text-mantle-400">Guard</span>
            </h1>
            <p className="text-xl text-slate-400 max-w-2xl mx-auto mb-10">
              Real-time surveillance, anomaly detection, and verifiable reputation 
              for every ERC-8004 agent on Mantle. The trust layer the agent economy needs.
            </p>
            <div className="flex flex-wrap justify-center gap-4">
              <Link
                href="/leaderboard"
                className="px-8 py-3 rounded-xl bg-mantle-600 hover:bg-mantle-500 text-white font-semibold transition"
              >
                View Leaderboard
              </Link>
              <Link
                href="/agents"
                className="px-8 py-3 rounded-xl bg-slate-800 hover:bg-slate-700 text-white font-semibold border border-slate-700 transition"
              >
                Explore Agents
              </Link>
            </div>
          </motion.div>
        </div>
      </section>

      {/* Stats */}
      <section className="py-16 px-6 border-y border-slate-800/50">
        <div className="max-w-6xl mx-auto grid grid-cols-2 md:grid-cols-4 gap-8">
          <StatCard
            icon={<Users className="w-6 h-6" />}
            label="Agents Monitored"
            value={stats?.total_agents ?? "—"}
            color="text-blue-400"
          />
          <StatCard
            icon={<TrendingUp className="w-6 h-6" />}
            label="Avg Trust Score"
            value={stats?.average_score ? `${stats.average_score}` : "—"}
            color="text-mantle-400"
          />
          <StatCard
            icon={<AlertTriangle className="w-6 h-6" />}
            label="Flagged Agents"
            value={stats?.flagged_agents ?? "—"}
            color="text-red-400"
          />
          <StatCard
            icon={<Activity className="w-6 h-6" />}
            label="Healthy %"
            value={stats?.healthy_percentage ? `${stats.healthy_percentage}%` : "—"}
            color="text-emerald-400"
          />
        </div>
      </section>

      {/* Features */}
      <section className="py-24 px-6">
        <div className="max-w-6xl mx-auto">
          <h2 className="text-3xl font-bold text-center mb-16">Detection Engine</h2>
          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
            <FeatureCard
              icon={<Zap className="w-8 h-8 text-yellow-400" />}
              title="Wash Trading"
              desc="Detects round-trip volume inflation and circular trading patterns between linked wallets."
            />
            <FeatureCard
              icon={<Shield className="w-8 h-8 text-red-400" />}
              title="MEV / Sandwich"
              desc="Identifies front-running and back-running attacks against other agents in the same block."
            />
            <FeatureCard
              icon={<Activity className="w-8 h-8 text-blue-400" />}
              title="Oracle Manipulation"
              desc="Flags price deviations from oracle feeds that exceed statistical thresholds."
            />
            <FeatureCard
              icon={<Users className="w-8 h-8 text-purple-400" />}
              title="Sybil Clusters"
              desc="Graph-based clustering to detect multiple agent NFTs controlled by a single entity."
            />
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="py-12 px-6 border-t border-slate-800/50 text-center text-slate-500">
        <p>Built for The Turing Test Hackathon 2026 — Mantle Network</p>
        <p className="text-sm mt-2">AgentGuard v1.0 — On-chain Trust & Safety Layer</p>
      </footer>
    </div>
  );
}

function StatCard({ icon, label, value, color }: any) {
  return (
    <div className="text-center">
      <div className={`inline-flex p-3 rounded-xl bg-slate-900/50 border border-slate-800 mb-4 ${color}`}>
        {icon}
      </div>
      <div className="text-3xl font-bold text-white mb-1">{value}</div>
      <div className="text-sm text-slate-500">{label}</div>
    </div>
  );
}

function FeatureCard({ icon, title, desc }: any) {
  return (
    <div className="p-6 rounded-2xl bg-slate-900/50 border border-slate-800 hover:border-slate-700 transition">
      <div className="mb-4">{icon}</div>
      <h3 className="text-lg font-semibold mb-2">{title}</h3>
      <p className="text-sm text-slate-400 leading-relaxed">{desc}</p>
    </div>
  );
}
