import pandas as pd
import numpy as np
from typing import List, Dict
from datetime import datetime, timedelta

class OracleDetector:
    def __init__(self, deviation_threshold: float = 0.05):
        self.deviation_threshold = deviation_threshold
        self.lookback_window = timedelta(hours=1)

    def detect(self, events: List[Dict], price_feeds: Dict[str, List[Dict]]) -> List[Dict]:
        if not events:
            return []

        df = pd.DataFrame(events)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df = df.sort_values('timestamp')

        detections = []

        for _, row in df.iterrows():
            pair = row['token_pair']
            if pair not in price_feeds:
                continue

            # Get reference price from oracle feed
            feed = pd.DataFrame(price_feeds[pair])
            feed['timestamp'] = pd.to_datetime(feed['timestamp'])

            # Find nearest oracle price
            nearest = feed.iloc[(feed['timestamp'] - row['timestamp']).abs().argsort()[:1]]
            if nearest.empty:
                continue

            oracle_price = nearest['price'].values[0]
            tx_price = row['price']

            if tx_price and oracle_price:
                deviation = abs(tx_price - oracle_price) / oracle_price

                if deviation > self.deviation_threshold:
                    detections.append({
                        "agent_id": row['agent_id'],
                        "type": "oracle",
                        "severity": min(10.0, (deviation / self.deviation_threshold) * 5),
                        "evidence": {
                            "oracle_price": float(oracle_price),
                            "tx_price": float(tx_price),
                            "deviation": float(deviation),
                            "token_pair": pair,
                            "tx_hash": row['tx_hash'],
                            "block": row['block_number']
                        }
                    })

        return detections
