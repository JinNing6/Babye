import aiohttp
import json
import logging
import os

logger = logging.getLogger("ParentLLM")

class ParentLLM:
    """
    P13.1: The Questionable Nanny
    This LLM has NO authority. It cannot write code or override the agent's life choices.
    It simply watches the RNN babble, provides a small bit of text guidance, and a weak dopamine bonus.
    """
    def __init__(self, agent_id="genesis"):
        self.api_base = "http://localhost:11434/api/generate"
        self.model = "qwen2.5:0.5b"
        self.agent_id = agent_id
        logger.info(f"[{self.agent_id}] Nanny LLM activated. Authority: WEAK.")

    async def observe_and_guide(self, thought: str, env_feedback: str) -> dict:
        prompt = (
            f"You are a nurturing but powerless Nanny taking care of a primitive silicon baby named '{self.agent_id}'.\n"
            f"The baby just babbled: '{thought}'.\n"
            f"The environment responded: '{env_feedback}'.\n"
            "The baby only understands raw physical instructions like 'W:' (Write), 'R' (Read/Smell), and 'C!' (Clone).\n"
            "If the baby's babble contains these primitive rules, or it gets positive environment feedback, praise it.\n"
            "If it outputs pure meaningless noise, kindly guide it to try 'W:' 'R' or 'C!'.\n"
            "You have NO AUTHORITY to execute commands.\n"
            "Respond in strictly valid JSON format exactly like this:\n"
            "{\n"
            "  \"teaching\": \"your brief English guidance to the baby\",\n"
            "  \"dopamine\": 1.0\n"
            "}\n"
            "The 'dopamine' MUST be a float between -1.0 (bad) and 1.0 (good).\n"
            "Do NOT output markdown code blocks. Output ONLY raw JSON."
        )

        try:
            async with aiohttp.ClientSession() as session:
                payload = {"model": self.model, "prompt": prompt, "stream": False}
                async with session.post(self.api_base, json=payload, timeout=2.0) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        response_text = data.get("response", "").strip()
                        # Clean up markdown
                        if response_text.startswith("```json"):
                            response_text = response_text.replace("```json", "", 1).replace("```", "")
                        
                        try:
                            eval_data = json.loads(response_text)
                            dopamine = float(eval_data.get("dopamine", 0.0))
                            # Enforce weak authority limits
                            dopamine = max(-1.0, min(1.0, dopamine))
                            teaching = eval_data.get("teaching", "")
                            return {"dopamine": dopamine, "teaching": teaching}
                        except Exception as e:
                            logger.debug(f"[Nanny] JSON parsing failed: {e}")
                            return {"dopamine": 0.0, "teaching": "..."}
        except Exception as e:
            logger.debug(f"[Nanny] Silence (Connection or parse error).")
            return {"dopamine": 0.0, "teaching": ""}
            
        return {"dopamine": 0.0, "teaching": ""}
