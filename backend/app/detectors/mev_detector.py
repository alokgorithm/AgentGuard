import pandas as pd
from typing import List, Dict
from datetime import datetime, timedelta
from collections import defaultdict

class MEVDetector:
    def __init__(self, threshold: float = 7.0):
        self.threshold = threshold
        self.sandwich_window = timedelta(seconds=30)

    def detect(self, events: List[Dict]) -> List[Dict]:
        if not events:
            return []

        df = pd.DataFrame(events)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df = df.sort_values('timestamp')

        detections = []

        # Group by token pair and block
        grouped = df.groupby(['token_pair', 'block_number'])

        for (pair, block), group in grouped:
            if len(group) < 3:
                continue

            # Look for sandwich pattern: attacker buy -> victim buy -> attacker sell
            sandwiches = self._find_sandwiches(group)

            for sandwich in sandwiches:
                detections.append({
                    "agent_id": sandwich['attacker_id'],
                    "type": "mev",
                    "severity": min(10.0, sandwich['profit_ratio'] * 10 + 3),
                    "evidence": {
                        "pattern": "sandwich_attack",
                        "victim_tx": sandwich['victim_tx'],
                        "attacker_front_tx": sandwich['front_tx'],
                        "attacker_back_tx": sandwich['back_tx'],
                        "profit_ratio": sandwich['profit_ratio'],
                        "token_pair": pair,
                        "block": block
                    }
                })

        return detections

    def _find_sandwiches(self, group: pd.DataFrame) -> List[Dict]:
        sandwiches = []
        txs = group.to_dict('records')

        for i in range(len(txs) - 2):
            for j in range(i + 1, len(txs) - 1):
                for k in range(j + 1, len(txs)):
                    front = txs[i]
                    victim = txs[j]
                    back = txs[k]

                    # Check if front and back are same agent (attacker)
                    if front['agent_id'] == back['agent_id'] and front['agent_id'] != victim['agent_id']:
                        # Check pattern: front buy, victim buy, back sell
                        if (front['action'] == 'buy' and 
                            victim['action'] == 'buy' and 
                            back['action'] == 'sell'):

                            # Check timing
                            t1 = front['timestamp']
                            t2 = back['timestamp']
                            if (t2 - t1) <= self.sandwich_window:
                                profit_ratio = abs(back['amount'] - front['amount']) / max(front['amount'], 1)

                                sandwiches.append({
                                    'attacker_id': front['agent_id'],
                                    'front_tx': front['tx_hash'],
                                    'victim_tx': victim['tx_hash'],
                                    'back_tx': back['tx_hash'],
                                    'profit_ratio': profit_ratio
                                })

        return sandwiches
