import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "AgentGuard - On-Chain Trust & Safety for Mantle Agents",
  description: "Real-time surveillance, anomaly detection, and reputation engine for ERC-8004 agents on Mantle. The Turing Test Hackathon 2026.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="bg-slate-950 text-slate-100 font-sans antialiased">
        {children}
      </body>
    </html>
  );
}
