import asyncio
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
from app.config import settings
import httpx

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

API_BASE = "http://localhost:8000"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    welcome = (
        "<b>AgentGuard Bot</b> - On-Chain Trust & Safety for Mantle\n\n"
        "Monitor ERC-8004 agent trust scores and receive real-time anomaly alerts.\n\n"
        "<b>Commands:</b>\n"
        "/leaderboard - Top agents by trust score\n"
        "/agent <id> - Inspect a specific agent\n"
        "/alerts - Latest anomaly detections\n"
        "/stats - Network health overview\n"
        "/help - Show all commands\n\n"
        "<i>The Turing Test Hackathon 2026 - AI Alpha & Data Track</i>"
    )
    await update.message.reply_html(welcome)

async def leaderboard(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(f"{API_BASE}/leaderboard/?limit=10")
            data = resp.json()

        text = "<b>Trust Score Leaderboard</b>\n\n"
        for entry in data:
            emoji = "🟢" if entry["trust_score"] >= 80 else "🟡" if entry["trust_score"] >= 60 else "🔴"
            rank = entry["rank"]
            nft_id = entry["nft_id"]
            score = round(entry["trust_score"], 1)
            flags = entry["risk_flags"]
            text += f"{emoji} <b>#{rank}</b> Agent {nft_id} — <code>{score}</code> ({flags} flags)\n"

        keyboard = [[InlineKeyboardButton("View Full Leaderboard", url="https://agentguard.xyz/leaderboard")]]
        await update.message.reply_html(text, reply_markup=InlineKeyboardMarkup(keyboard))
    except Exception as e:
        await update.message.reply_text(f"Error fetching leaderboard: {e}")

async def agent(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Usage: /agent <nft_id>\nExample: /agent 42")
        return

    agent_id = context.args[0]
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(f"{API_BASE}/agents/{agent_id}")
            data = resp.json()

        emoji = "🟢" if data["trust_score"] >= 80 else "🟡" if data["trust_score"] >= 60 else "🔴"
        nft_id = data["nft_id"]
        score = round(data["trust_score"], 1)
        owner = data["owner_wallet"]
        flags = data["risk_flags"]
        updates = data.get("update_count", 0)

        wash = round(data["score_breakdown"]["wash_trading"] * 100)
        mev = round(data["score_breakdown"]["mev_aggression"] * 100)
        oracle = round(data["score_breakdown"]["oracle_anomaly"] * 100)
        sybil = round(data["score_breakdown"]["sybil_membership"] * 100)
        clean = round(data["score_breakdown"]["clean_history"] * 100)

        text = (
            f"<b>{emoji} Agent #{nft_id}</b>\n\n"
            f"<b>Trust Score:</b> <code>{score}</code>\n"
            f"<b>Owner:</b> <code>{owner}</code>\n"
            f"<b>Risk Flags:</b> {flags}\n"
            f"<b>Updates:</b> {updates}\n\n"
            f"<b>Score Breakdown:</b>\n"
            f"• Wash Trading: {wash}%\n"
            f"• MEV Aggression: {mev}%\n"
            f"• Oracle Anomaly: {oracle}%\n"
            f"• Sybil: {sybil}%\n"
            f"• Clean History: {clean}%"
        )

        keyboard = [[InlineKeyboardButton("View Details", url=f"https://agentguard.xyz/agents/{agent_id}")]]
        await update.message.reply_html(text, reply_markup=InlineKeyboardMarkup(keyboard))
    except Exception as e:
        await update.message.reply_text(f"Error fetching agent: {e}")

async def alerts(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(f"{API_BASE}/incidents/feed?hours=24&limit=10")
            data = resp.json()

        if not data:
            await update.message.reply_text("No anomalies detected in the last 24 hours. The network is healthy! 🛡️")
            return

        text = "<b>Recent Anomalies (24h)</b>\n\n"
        for item in data:
            emoji = "🔴" if item["severity"] >= 7 else "🟡" if item["severity"] >= 4 else "🟠"
            det_type = item["type"].upper()
            agent_id = item["agent_id"]
            severity = round(item["severity"], 1)
            title = item["title"][:60]
            text += f"{emoji} <b>{det_type}</b> — Agent #{agent_id}\n"
            text += f"Severity: {severity}/10 | {title}...\n\n"

        await update.message.reply_html(text)
    except Exception as e:
        await update.message.reply_text(f"Error fetching alerts: {e}")

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(f"{API_BASE}/leaderboard/stats")
            data = resp.json()

        total = data["total_agents"]
        avg = data["average_score"]
        flagged = data["flagged_agents"]
        healthy = data["healthy_percentage"]

        text = (
            f"<b>AgentGuard Network Stats</b>\n\n"
            f"<b>Total Agents:</b> {total}\n"
            f"<b>Average Trust Score:</b> {avg}\n"
            f"<b>Flagged Agents:</b> {flagged}\n"
            f"<b>Healthy Network:</b> {healthy}%\n\n"
            f"<i>Real-time data from Mantle Network</i>"
        )

        await update.message.reply_html(text)
    except Exception as e:
        await update.message.reply_text(f"Error fetching stats: {e}")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "<b>AgentGuard Bot Commands</b>\n\n"
        "/start - Welcome message\n"
        "/leaderboard - Top 10 agents by trust score\n"
        "/agent <id> - Inspect agent details and score breakdown\n"
        "/alerts - Recent anomaly detections\n"
        "/stats - Network health overview\n"
        "/help - This message\n\n"
        "<i>Data refreshes every 5 minutes from on-chain sources.</i>"
    )
    await update.message.reply_html(text)

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

async def send_alert(agent_id: int, detection_type: str, severity: float, summary: str):
    pass

def main():
    if not settings.TELEGRAM_BOT_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN not set")
        return

    application = Application.builder().token(settings.TELEGRAM_BOT_TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("leaderboard", leaderboard))
    application.add_handler(CommandHandler("agent", agent))
    application.add_handler(CommandHandler("alerts", alerts))
    application.add_handler(CommandHandler("stats", stats))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CallbackQueryHandler(button_callback))

    logger.info("Telegram bot starting...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
