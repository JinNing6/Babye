import logging
from brain.neural_core import NeuralCore

logger = logging.getLogger("PFC")

class PrefrontalCortex:
    """
    P10: The Executive Center now returns drive_value alongside thought.
    """
    def __init__(self, agent_id="genesis"):
        self.agent_id = agent_id
        self.brain = NeuralCore(agent_id=self.agent_id, max_length=15)
        self._last_thought = ""

    async def reason(self, context_data: str, stimulus: str) -> tuple:
        """Returns (thought_text, drive_value)"""
        full_input = context_data if not stimulus else f"{context_data} {stimulus}"
        thought, drive_val = self.brain.generate_thought_and_predict(full_input, self._last_thought)
        self._last_thought = thought
        logger.info(f"[PFC] '{thought}' (drive={drive_val:.2f})")
        return thought, drive_val
        
    def learn(self, reward: float, actual_delta_energy: float, actual_urgency: float) -> float:
        return self.brain.apply_feedback(reward, actual_delta_energy, actual_urgency)
    
    def save(self):
        self.brain.save_soul()
