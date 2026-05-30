import json
import hashlib
from typing import Optional, Dict
from web3 import Web3
from eth_account import Account
from app.config import settings
from app.services.llm_reporter import LLMReporter

class OnChainWriteback:
    def __init__(self):
        self.w3 = Web3(Web3.HTTPProvider(settings.MANTLE_RPC_URL))
        self.private_key = settings.ORACLE_PRIVATE_KEY
        self.oracle_address = settings.ORACLE_ADDRESS

        # Contract ABIs (simplified)
        self.trust_score_abi = [
            {
                "inputs": [
                    {"name": "detectionId", "type": "bytes32"},
                    {"name": "agentId", "type": "uint256"},
                    {"name": "detectionType", "type": "uint8"},
                    {"name": "severity", "type": "uint8"},
                    {"name": "evidenceURI", "type": "string"}
                ],
                "name": "recordDetection",
                "outputs": [],
                "stateMutability": "nonpayable",
                "type": "function"
            },
            {
                "inputs": [
                    {"name": "agentId", "type": "uint256"},
                    {
                        "components": [
                            {"name": "washTrading", "type": "uint256"},
                            {"name": "mevAggression", "type": "uint256"},
                            {"name": "oracleAnomaly", "type": "uint256"},
                            {"name": "sybilMembership", "type": "uint256"},
                            {"name": "cleanHistoryBonus", "type": "uint256"}
                        ],
                        "name": "components",
                        "type": "tuple"
                    }
                ],
                "name": "computeAndWriteScore",
                "outputs": [],
                "stateMutability": "nonpayable",
                "type": "function"
            }
        ]

        self.trust_score_contract = None
        if settings.AGENTGUARD_TRUST_SCORE:
            self.trust_score_contract = self.w3.eth.contract(
                address=Web3.to_checksum_address(settings.AGENTGUARD_TRUST_SCORE),
                abi=self.trust_score_abi
            )

    def _generate_detection_id(self, agent_id: int, detection_type: str, evidence: str) -> str:
        data = f"{agent_id}:{detection_type}:{evidence}:{self.w3.eth.block_number}"
        return "0x" + hashlib.sha256(data.encode()).hexdigest()

    async def write_detection(
        self,
        agent_id: int,
        detection_type: str,
        severity: float,
        evidence: Dict,
        evidence_uri: str
    ) -> Optional[str]:
        if not self.trust_score_contract or not self.private_key:
            return None

        try:
            detection_id = self._generate_detection_id(agent_id, detection_type, json.dumps(evidence))
            type_map = {"wash": 0, "mev": 1, "oracle": 2, "sybil": 3}

            tx = self.trust_score_contract.functions.recordDetection(
                detection_id,
                agent_id,
                type_map.get(detection_type, 0),
                int(severity),
                evidence_uri
            ).build_transaction({
                'from': self.oracle_address,
                'nonce': self.w3.eth.get_transaction_count(self.oracle_address),
                'gas': 300000,
                'gasPrice': self.w3.eth.gas_price
            })

            signed = self.w3.eth.account.sign_transaction(tx, self.private_key)
            tx_hash = self.w3.eth.send_raw_transaction(signed.rawTransaction)

            receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash, timeout=120)

            if receipt['status'] == 1:
                return tx_hash.hex()
            return None
        except Exception as e:
            print(f"On-chain writeback failed: {e}")
            return None

    async def write_trust_score(
        self,
        agent_id: int,
        components: Dict[str, float]
    ) -> Optional[str]:
        if not self.trust_score_contract or not self.private_key:
            return None

        try:
            # Convert to wei-like precision (1e18)
            def to_wei(value):
                return int(value * 1e18)

            tx = self.trust_score_contract.functions.computeAndWriteScore(
                agent_id,
                {
                    "washTrading": to_wei(components.get("wash_trading", 0)),
                    "mevAggression": to_wei(components.get("mev_aggression", 0)),
                    "oracleAnomaly": to_wei(components.get("oracle_anomaly", 0)),
                    "sybilMembership": to_wei(components.get("sybil_membership", 0)),
                    "cleanHistoryBonus": to_wei(components.get("clean_history", 0))
                }
            ).build_transaction({
                'from': self.oracle_address,
                'nonce': self.w3.eth.get_transaction_count(self.oracle_address),
                'gas': 300000,
                'gasPrice': self.w3.eth.gas_price
            })

            signed = self.w3.eth.account.sign_transaction(tx, self.private_key)
            tx_hash = self.w3.eth.send_raw_transaction(signed.rawTransaction)

            receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash, timeout=120)

            if receipt['status'] == 1:
                return tx_hash.hex()
            return None
        except Exception as e:
            print(f"Trust score writeback failed: {e}")
            return None
