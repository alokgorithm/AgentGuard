import pandas as pd
import numpy as np
from typing import List, Dict, Set, Tuple
from collections import defaultdict
from sklearn.cluster import DBSCAN

class SybilDetector:
    def __init__(self, confidence_threshold: float = 0.90):
        self.confidence_threshold = confidence_threshold
        self.min_cluster_size = 2

    def detect(self, agents: List[Dict]) -> List[Dict]:
        if not agents or len(agents) < self.min_cluster_size:
            return []

        # Build wallet overlap graph
        wallet_to_agents = defaultdict(set)
        for agent in agents:
            for wallet in agent.get('linked_wallets', []):
                wallet_to_agents[wallet.lower()].add(agent['nft_id'])

        # Build agent-agent similarity matrix
        agent_ids = [a['nft_id'] for a in agents]
        n = len(agent_ids)
        similarity = np.zeros((n, n))

        for i, a1 in enumerate(agent_ids):
            for j, a2 in enumerate(agent_ids):
                if i >= j:
                    continue

                # Get wallets for each agent
                wallets1 = set(a.get('linked_wallets', []) for a in agents if a['nft_id'] == a1)
                wallets2 = set(a.get('linked_wallets', []) for a in agents if a['nft_id'] == a2)

                # Flatten
                w1 = set()
                for w in wallets1:
                    if isinstance(w, set):
                        w1.update(w)
                    else:
                        w1.add(w)

                w2 = set()
                for w in wallets2:
                    if isinstance(w, set):
                        w2.update(w)
                    else:
                        w2.add(w)

                if w1 and w2:
                    intersection = len(w1 & w2)
                    union = len(w1 | w2)
                    similarity[i][j] = intersection / union if union > 0 else 0

        # Cluster using DBSCAN
        if n > 1:
            db = DBSCAN(eps=0.5, min_samples=2, metric='precomputed')
            # Convert similarity to distance
            distance = 1 - similarity
            labels = db.fit_predict(distance)
        else:
            labels = [-1]

        clusters = []
        unique_labels = set(labels)

        for label in unique_labels:
            if label == -1:
                continue

            members = [agent_ids[i] for i in range(n) if labels[i] == label]

            if len(members) >= self.min_cluster_size:
                # Calculate shared wallets
                shared = set()
                for m in members:
                    agent_wallets = set()
                    for a in agents:
                        if a['nft_id'] == m:
                            agent_wallets = set(a.get('linked_wallets', []))
                            break
                    if not shared:
                        shared = agent_wallets
                    else:
                        shared &= agent_wallets

                confidence = len(shared) / max(len(members), 1)

                if confidence >= self.confidence_threshold:
                    clusters.append({
                        "cluster_id": f"sybil_{label}_{hash(tuple(members)) % 1000000}",
                        "member_agent_ids": members,
                        "confidence": float(confidence),
                        "shared_wallets": list(shared)
                    })

        # Also detect by shared owner
        owner_to_agents = defaultdict(list)
        for agent in agents:
            owner_to_agents[agent['owner_wallet'].lower()].append(agent['nft_id'])

        for owner, members in owner_to_agents.items():
            if len(members) >= 3:
                clusters.append({
                    "cluster_id": f"sybil_owner_{owner[:10]}",
                    "member_agent_ids": members,
                    "confidence": 1.0,
                    "shared_wallets": [owner]
                })

        return clusters
