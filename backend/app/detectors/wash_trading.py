import pandas as pd
import numpy as np
from typing import List, Dict, Tuple
from datetime import datetime, timedelta
from collections import defaultdict

class WashTradingDetector:
    def __init__(self, threshold: float = 0.85):
        self.threshold = threshold
        self.min_round_trip_count = 3
        self.max_time_delta = timedelta(minutes=30)

    def detect(self, events: List[Dict]) -> List[Dict]:
        if not events:
            return []

        df = pd.DataFrame(events)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df = df.sort_values('timestamp')

        detections = []

        # Group by agent and token pair
        grouped = df.groupby(['agent_id', 'token_pair'])

        for (agent_id, pair), group in grouped:
            if len(group) < self.min_round_trip_count * 2:
                continue

            # Detect round-trip patterns: buy then sell same amount within window
            round_trips = self._find_round_trips(group)

            if len(round_trips) >= self.min_round_trip_count:
                # Calculate volume inflation ratio
                total_volume = group['amount'].sum()
                wash_volume = sum(rt['amount'] for rt in round_trips)
                ratio = wash_volume / total_volume if total_volume > 0 else 0

                if ratio >= self.threshold:
                    detections.append({
                        "agent_id": agent_id,
                        "type": "wash",
                        "severity": min(10.0, ratio * 10),
                        "evidence": {
                            "round_trips": len(round_trips),
                            "wash_volume": float(wash_volume),
                            "total_volume": float(total_volume),
                            "ratio": float(ratio),
                            "token_pair": pair,
                            "sample_txs": [rt['tx_hash'] for rt in round_trips[:5]]
                        }
                    })

        return detections

    def _find_round_trips(self, group: pd.DataFrame) -> List[Dict]:
        round_trips = []
        buys = group[group['action'] == 'buy'].to_dict('records')
        sells = group[group['action'] == 'sell'].to_dict('records')

        for buy in buys:
            for sell in sells:
                if sell['timestamp'] > buy['timestamp']:
                    delta = sell['timestamp'] - buy['timestamp']
                    if delta <= self.max_time_delta:
                        # Check if amounts match within 5%
                        if abs(buy['amount'] - sell['amount']) / max(buy['amount'], 1) < 0.05:
                            round_trips.append({
                                'tx_hash': buy['tx_hash'],
                                'amount': buy['amount'],
                                'buy_time': buy['timestamp'],
                                'sell_time': sell['timestamp']
                            })
                            sells.remove(sell)
                            break

        return round_trips
