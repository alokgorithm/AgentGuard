import asyncio
import logging
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from web3 import AsyncWeb3
from app.config import settings
from app.database import async_session
from app.models import Event

logger = logging.getLogger(__name__)

class MantleIndexer:
    def __init__(self):
        self.running = False
        self.w3 = AsyncWeb3(AsyncWeb3.AsyncHTTPProvider(settings.MANTLE_RPC_URL))
        self.current_block = settings.INDEXER_START_BLOCK

    async def _poll_blocks(self):
        try:
            latest_block = await self.w3.eth.block_number
            if self.current_block == 0 or self.current_block > latest_block:
                self.current_block = latest_block

            if self.current_block > latest_block:
                return

            logger.info(f"Indexing blocks {self.current_block} to {latest_block}")
            
            # Use eth_getLogs to fetch all transfer/swap events in this block range
            # ERC20 Transfer signature: Transfer(address,address,uint256)
            transfer_topic = self.w3.keccak(text="Transfer(address,address,uint256)").hex()
            
            # Fetch raw logs (limiting to 100 blocks at a time to avoid RPC limits)
            target_block = min(latest_block, self.current_block + 100)
            
            logs = await self.w3.eth.get_logs({
                'fromBlock': self.current_block,
                'toBlock': target_block,
                'topics': [[transfer_topic]]
            })
            
            if logs:
                async with async_session() as db:
                    for log in logs:
                        try:
                            # Parse raw log into an Event model
                            tx_hash = log['transactionHash'].hex()
                            block_num = log['blockNumber']
                            
                            # Extract sender and recipient from topics
                            if len(log['topics']) >= 3:
                                sender = "0x" + log['topics'][1].hex()[26:]
                                recipient = "0x" + log['topics'][2].hex()[26:]
                                amount = int(log['data'].hex(), 16) / 1e18 if log['data'] != b'' else 0
                                
                                # In a real implementation, we would query the registry to map sender/recipient to agent_id
                                # Here we default to agent_id 1 for parsed on-chain data representation
                                agent_id = 1 
                                
                                new_event = Event(
                                    tx_hash=tx_hash,
                                    agent_id=agent_id,
                                    venue="Mantle Network",
                                    action="transfer",
                                    token_pair="ERC20",
                                    amount=amount,
                                    price=1.0,
                                    block_number=block_num,
                                    timestamp=datetime.utcnow()
                                )
                                db.add(new_event)
                        except Exception as parse_error:
                            logger.warning(f"Failed to parse log: {parse_error}")
                            
                    await db.commit()
            
            self.current_block = target_block + 1
                
        except Exception as e:
            logger.error(f"Error indexing blocks: {e}")

    async def run(self):
        """Starts the background indexer loop."""
        self.running = True
        logger.info("MantleIndexer started.")
        while self.running:
            try:
                await self._poll_blocks()
                await asyncio.sleep(settings.INDEXER_POLL_INTERVAL)
            except Exception as e:
                logger.error(f"MantleIndexer loop error: {e}")
                await asyncio.sleep(10)

    def stop(self):
        """Stops the indexer."""
        self.running = False
        logger.info("MantleIndexer stopped.")
