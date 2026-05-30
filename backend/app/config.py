from pydantic_settings import BaseSettings
from typing import List, Optional

class Settings(BaseSettings):
    APP_NAME: str = "AgentGuard"
    VERSION: str = "1.0.0"
    DEBUG: bool = False

    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./agentguard.db"

    # Mantle RPC
    MANTLE_RPC_URL: str = "https://rpc.sepolia.mantle.xyz"
    MANTLE_WS_URL: str = "wss://wss.sepolia.mantle.xyz"

    # ERC-8004 Contracts (Mantle Sepolia)
    ERC8004_IDENTITY_REGISTRY: str = "0x8004A818BFB912233c491871b3d84c89A494BD9e"
    ERC8004_REPUTATION_REGISTRY: str = "0x8004B663056A597Dffe9eCcC1965A193B7388713"

    # AgentGuard Contracts (set after deployment)
    AGENTGUARD_TRUST_SCORE: Optional[str] = None
    AGENTGUARD_REGISTRY: Optional[str] = None

    # Oracle
    ORACLE_PRIVATE_KEY: Optional[str] = None
    ORACLE_ADDRESS: Optional[str] = None

    # LLM (Z.ai)
    ZAI_API_KEY: Optional[str] = None
    ZAI_API_URL: str = "https://api.z.ai/v1"

    # Bots
    TELEGRAM_BOT_TOKEN: Optional[str] = None
    DISCORD_BOT_TOKEN: Optional[str] = None

    # Indexing
    INDEXER_START_BLOCK: int = 0
    INDEXER_BATCH_SIZE: int = 100
    INDEXER_POLL_INTERVAL: int = 5

    # Detection thresholds
    WASH_TRADE_THRESHOLD: float = 0.85
    MEV_SEVERITY_THRESHOLD: float = 7.0
    ORACLE_DEVIATION_THRESHOLD: float = 0.05
    SYBIL_CLUSTER_THRESHOLD: float = 0.90

    class Config:
        env_file = ".env"

settings = Settings()
