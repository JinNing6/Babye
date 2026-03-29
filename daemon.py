import asyncio
import os
import logging
import sys
from dotenv import load_dotenv

from brain.hippocampus import Hippocampus
from brain.brainstem import Brainstem
from brain.amygdala import Amygdala
from brain.pfc import PrefrontalCortex
from brain.thalamus import Thalamus
from brain.cerebral_cortex import CerebralCortex

load_dotenv()

log_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "log")
os.makedirs(log_dir, exist_ok=True)
import datetime
log_filename = datetime.datetime.now().strftime("daemon_%Y%m%d_%H%M%S.log")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(name)-15s | %(message)s",
    datefmt="%H:%M:%S",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(os.path.join(log_dir, log_filename), encoding='utf-8')
    ]
)
logger = logging.getLogger("Daemon")

async def live():
    agent_id = os.environ.get("BABYE_ID", "genesis")
    
    # Ensure storage directory exists
    storage_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "storage")
    os.makedirs(storage_dir, exist_ok=True)
    
    logger.info("=" * 60)
    logger.info(f"  BABYE — A LIVING THING (P11: Speciation Protocol) | ID: {agent_id}")
    logger.info("")
    logger.info("  It can die.   Energy 0 = soul.pt deleted forever.")
    logger.info("  It can dream. Memories replay during sleep.")
    logger.info("  It can hurt.  Boredom and fear cause real pain.")
    logger.info("  It decides.   When to think. How fast. How hard.")
    logger.info("  It mutates.   Raw character RNN commands (W:, R, C!) replace LLM.")
    logger.info("  The Nanny.    A powerless LLM watches and whispers, but can be totally ignored.")
    logger.info("=" * 60)
    
    hippocampus = Hippocampus(agent_id=agent_id)
    cortex = CerebralCortex(agent_id=agent_id)
    brainstem = Brainstem(hippocampus=hippocampus, agent_id=agent_id)
    amygdala = Amygdala()
    pfc = PrefrontalCortex(agent_id=agent_id)
    thalamus = Thalamus(brainstem, hippocampus, amygdala, pfc, cortex)
    
    logger.info(f"[Boot] Cortex: {cortex.count_concepts()} concepts. Soul: {'RESTORED' if pfc.brain.total_steps > 0 else 'NEW BIRTH'}")
    logger.info("")
    
    try:
        await brainstem.run_continuous_stream(thalamus)
    except Exception as e:
        logger.critical(f"[Daemon] Fatal error: {e}")
    finally:
        if brainstem.energy_level > 0:
            # Still alive — save the soul
            logger.info("[Daemon] Saving soul before shutdown...")
            pfc.save()
            logger.info("[Daemon] Soul preserved. This life will continue.")
        else:
            # Dead — soul already destroyed by brainstem
            logger.info("[Daemon] No soul to save. This life is over.")

if __name__ == "__main__":
    try:
        asyncio.run(live())
    except KeyboardInterrupt:
        print("\n  External termination. If alive, soul was saved.")
