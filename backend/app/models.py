from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean, JSON, BigInteger
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class Agent(Base):
    __tablename__ = "agents"

    id = Column(Integer, primary_key=True)
    nft_id = Column(Integer, unique=True, index=True)
    owner_wallet = Column(String(42), index=True)
    registered_at = Column(DateTime, default=datetime.utcnow)
    metadata_uri = Column(String(500))
    linked_wallets = Column(JSON, default=list)
    venues = Column(JSON, default=list)
    active = Column(Boolean, default=True)

class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True)
    tx_hash = Column(String(66), index=True)
    agent_id = Column(Integer, index=True)
    venue = Column(String(50))
    action = Column(String(50))  # swap, mint, burn, transfer, etc.
    token_pair = Column(String(50))
    amount = Column(Float)
    price = Column(Float)
    block_number = Column(BigInteger, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    raw_data = Column(JSON)

class Detection(Base):
    __tablename__ = "detections"

    id = Column(Integer, primary_key=True)
    detection_id = Column(String(66), unique=True, index=True)
    agent_id = Column(Integer, index=True)
    detection_type = Column(String(20))  # wash, mev, oracle, sybil
    severity = Column(Float)
    evidence = Column(Text)
    evidence_uri = Column(String(500))
    llm_report = Column(Text)
    block_number = Column(BigInteger)
    timestamp = Column(DateTime, default=datetime.utcnow)
    onchain_tx = Column(String(66), nullable=True)
    confirmed = Column(Boolean, default=False)

class TrustScore(Base):
    __tablename__ = "trust_scores"

    id = Column(Integer, primary_key=True)
    agent_id = Column(Integer, unique=True, index=True)
    score = Column(Float, default=100.0)
    wash_trading_signal = Column(Float, default=0.0)
    mev_aggression_signal = Column(Float, default=0.0)
    oracle_anomaly_signal = Column(Float, default=0.0)
    sybil_membership_signal = Column(Float, default=0.0)
    clean_history_bonus = Column(Float, default=0.0)
    last_updated = Column(DateTime, default=datetime.utcnow)
    onchain_tx = Column(String(66), nullable=True)
    update_count = Column(Integer, default=0)

class SybilCluster(Base):
    __tablename__ = "sybil_clusters"

    id = Column(Integer, primary_key=True)
    cluster_id = Column(String(66), unique=True, index=True)
    member_agent_ids = Column(JSON)
    confidence = Column(Float)
    shared_wallets = Column(JSON)
    detected_at = Column(DateTime, default=datetime.utcnow)
