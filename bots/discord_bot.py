import asyncio
import logging
import discord
from discord.ext import commands
from app.config import settings
import httpx

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

API_BASE = "http://localhost:8000"

class AgentGuardBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self):
        await self.tree.sync()

    async def on_ready(self):
        logger.info(f"Discord bot logged in as {self.user}")
        await self.change_presence(
            activity=discord.Activity(
                type=discord.ActivityType.watching,
                name="Mantle agents for anomalies"
            )
        )

bot = AgentGuardBot()

@bot.command(name="leaderboard")
async def leaderboard(ctx: commands.Context):
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(f"{API_BASE}/leaderboard/?limit=10")
            data = resp.json()

        embed = discord.Embed(
            title="Trust Score Leaderboard",
            description="Top agents by on-chain trust score",
            color=0x22c55e
        )

        for entry in data[:5]:
            emoji = "🟢" if entry["trust_score"] >= 80 else "🟡" if entry["trust_score"] >= 60 else "🔴"
            embed.add_field(
                name=f"{emoji} Agent #{entry['nft_id']}",
                value=f"Score: **{entry['trust_score']:.1f}** | Flags: {entry['risk_flags']}",
                inline=False
            )

        embed.set_footer(text="AgentGuard - The Turing Test Hackathon 2026")
        await ctx.send(embed=embed)
    except Exception as e:
        await ctx.send(f"Error: {e}")

@bot.command(name="agent")
async def agent_cmd(ctx: commands.Context, agent_id: str):
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(f"{API_BASE}/agents/{agent_id}")
            data = resp.json()

        color = 0x22c55e if data["trust_score"] >= 80 else 0xf59e0b if data["trust_score"] >= 60 else 0xef4444

        embed = discord.Embed(
            title=f"Agent #{data['nft_id']}",
            description=f"Owner: `{data['owner_wallet']}`",
            color=color
        )

        embed.add_field(name="Trust Score", value=f"**{data['trust_score']:.1f}**", inline=True)
        embed.add_field(name="Risk Flags", value=str(data['risk_flags']), inline=True)
        embed.add_field(name="Updates", value=str(data.get('update_count', 0)), inline=True)

        embed.add_field(
            name="Score Breakdown",
            value=(
                f"Wash: {(data['score_breakdown']['wash_trading'] * 100):.0f}%\n"
                f"MEV: {(data['score_breakdown']['mev_aggression'] * 100):.0f}%\n"
                f"Oracle: {(data['score_breakdown']['oracle_anomaly'] * 100):.0f}%\n"
                f"Sybil: {(data['score_breakdown']['sybil_membership'] * 100):.0f}%\n"
                f"Clean: {(data['score_breakdown']['clean_history'] * 100):.0f}%"
            ),
            inline=False
        )

        if data['detections']:
            latest = data['detections'][0]
            embed.add_field(
                name="Latest Detection",
                value=f"{latest['type'].upper()} — Severity {latest['severity']:.1f}",
                inline=False
            )

        embed.set_footer(text="View full details at agentguard.xyz")
        await ctx.send(embed=embed)
    except Exception as e:
        await ctx.send(f"Error fetching agent: {e}")

@bot.command(name="alerts")
async def alerts_cmd(ctx: commands.Context):
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(f"{API_BASE}/incidents/feed?hours=24&limit=5")
            data = resp.json()

        if not data:
            await ctx.send("🛡️ No anomalies detected in the last 24 hours. The network is healthy!")
            return

        embed = discord.Embed(
            title="Recent Anomalies (24h)",
            color=0xef4444
        )

        for item in data:
            emoji = "🔴" if item["severity"] >= 7 else "🟡"
            embed.add_field(
                name=f"{emoji} {item['type'].upper()} — Agent #{item['agent_id']}",
                value=f"Severity: {item['severity']:.1f}/10\n{item['title'][:100]}",
                inline=False
            )

        await ctx.send(embed=embed)
    except Exception as e:
        await ctx.send(f"Error: {e}")

@bot.command(name="stats")
async def stats_cmd(ctx: commands.Context):
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(f"{API_BASE}/leaderboard/stats")
            data = resp.json()

        embed = discord.Embed(
            title="AgentGuard Network Stats",
            color=0x3b82f6
        )

        embed.add_field(name="Total Agents", value=str(data['total_agents']), inline=True)
        embed.add_field(name="Avg Score", value=str(data['average_score']), inline=True)
        embed.add_field(name="Flagged", value=str(data['flagged_agents']), inline=True)
        embed.add_field(name="Healthy %", value=f"{data['healthy_percentage']}%", inline=True)

        await ctx.send(embed=embed)
    except Exception as e:
        await ctx.send(f"Error: {e}")

@bot.command(name="help")
async def help_cmd(ctx: commands.Context):
    embed = discord.Embed(
        title="AgentGuard Bot Commands",
        description="On-chain trust & safety for Mantle agents",
        color=0x22c55e
    )

    commands_list = [
        ("!leaderboard", "Top 10 agents by trust score"),
        ("!agent <id>", "Inspect agent details"),
        ("!alerts", "Recent anomaly detections"),
        ("!stats", "Network health overview"),
        ("!help", "Show this message")
    ]

    for cmd, desc in commands_list:
        embed.add_field(name=cmd, value=desc, inline=False)

    await ctx.send(embed=embed)

def main():
    if not settings.DISCORD_BOT_TOKEN:
        logger.error("DISCORD_BOT_TOKEN not set")
        return

    bot.run(settings.DISCORD_BOT_TOKEN)

if __name__ == "__main__":
    main()
