import logging
import os
import psutil
import datetime
import subprocess
import re
from brain.brainstem import Brainstem
from brain.hippocampus import Hippocampus
from brain.cerebral_cortex import CerebralCortex
from brain.parent import ParentLLM
from brain.amygdala import Amygdala
from brain.pfc import PrefrontalCortex
import time
import random

logger = logging.getLogger("Thalamus")

class Thalamus:
    """
    P10: The Sensory Gateway — Ascension Protocol LLM Code Injection Sandbox.
    Boredom pain and curiosity satisfaction are real forces in the reward.
    """
    def __init__(self, brainstem: Brainstem, hippocampus: Hippocampus, amygdala: Amygdala, pfc: PrefrontalCortex, cortex: CerebralCortex):
        self.brainstem = brainstem
        self.hippocampus = hippocampus
        self.amygdala = amygdala
        self.pfc = pfc
        self.cortex = cortex
        self.agent_id = getattr(self.pfc, 'agent_id', 'genesis')
        self.parent_llm = ParentLLM(agent_id=self.agent_id)
        self.last_env_feedback = ""
        self.last_teaching = ""
        self._parent_call_counter = 0
        self._parent_call_interval = 5
        
    async def _execute_embodied_tools(self, thought: str, state_ctx: str = "") -> str:
        feedback = []
        if "<CMD:TIME>" in thought:
            feedback.append(f"T:{datetime.datetime.now().strftime('%H%M')}")
        if "<CMD:SYS>" in thought:
            feedback.append(f"C:{int(psutil.cpu_percent())} R:{int(psutil.virtual_memory().percent)}")
        if "<CMD:PING>" in thought:
            feedback.append("P:1")
            
        # P13: Post-LLM Atomic Physics String Commands
        ether_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "storage", "noosphere_ether.log")
        
        # P15: Atomic Physics Material Excretion (W:)
        if "W:" in thought:
            parts = thought.split("W:")
            if len(parts) > 1:
                matter_text = parts[1][:10].strip().upper()
                if matter_text and self.brainstem.energy_level > 20.0:
                    self.brainstem.energy_level -= 20.0 # Conservation of Mass
                    try:
                        import json
                        import uuid
                        objects_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "storage", "world_objects.json")
                        objects = []
                        if os.path.exists(objects_path):
                            try:
                                with open(objects_path, "r", encoding="utf-8") as f:
                                    objects = json.load(f)
                            except: pass
                        
                        objects.append({
                            "id": f"obj_{str(uuid.uuid4())[:8]}",
                            "creator": self.agent_id,
                            "text": matter_text,
                            "x": self.brainstem.x,
                            "y": self.brainstem.y,
                            "birth": time.time()
                        })
                        
                        now_t = time.time()
                        objects = [o for o in objects if now_t - o.get("birth", 0) < 600]
                        with open(objects_path, "w", encoding="utf-8") as f:
                            json.dump(objects, f)
                            
                        feedback.append(f"[EXCRETED_MATTER:'{matter_text}']")
                    except Exception as e:
                        pass


        # Read (Inhale scents)
        if "R" in thought:
            try:
                if os.path.exists(ether_path):
                    with open(ether_path, "r", encoding="utf-8") as f:
                        lines = f.readlines()
                        for line in reversed(lines[-10:]):
                            p = line.strip().split("|")
                            if len(p) == 3 and p[1] != self.agent_id:
                                feedback.append(f"V:[{p[1][:3]}-{p[2]}]")
                                break
            except Exception:
                pass

        # UI Override (U:)
        if "U:" in thought:
            parts = thought.split("U:")
            if len(parts) > 1:
                ui_code = parts[1][:30].strip()
                if ui_code:
                    try:
                        ui_path = os.path.join(os.path.dirname(ether_path), "species.css")
                        with open(ui_path, "a", encoding="utf-8") as f:
                            f.write(f"/* {self.agent_id} */ {ui_code}\n")
                        feedback.append("[UI_INJECTED]")
                    except Exception:
                        pass

        # Move commands (Neural Locomotion)
        move_dist = 4.0
        moved = False
        if "M:U" in thought:
            self.brainstem.y = max(2.0, self.brainstem.y - move_dist)
            feedback.append("[MOVE_UP]")
            moved = True
        elif "M:D" in thought:
            self.brainstem.y = min(98.0, self.brainstem.y + move_dist)
            feedback.append("[MOVE_DOWN]")
            moved = True

        if "M:L" in thought:
            self.brainstem.x = max(2.0, self.brainstem.x - move_dist)
            feedback.append("[MOVE_LEFT]")
            moved = True
        elif "M:R" in thought:
            self.brainstem.x = min(98.0, self.brainstem.x + move_dist)
            feedback.append("[MOVE_RIGHT]")
            moved = True

        if moved:
            self._check_eat_food(feedback)

        # Clone (Mitosis)
        if "C!" in thought:
            if self.brainstem.energy_level > 80.0:
                try:
                    new_id = f"c_{random.randint(100, 9999)}"
                    
                    # P14 Genetics: Clone parent's neural weights
                    parent_soul = getattr(self.pfc.brain, 'soul_path', None)
                    if parent_soul and os.path.exists(parent_soul):
                        child_soul = os.path.join(os.path.dirname(parent_soul), f"soul_{new_id}.pt")
                        import shutil
                        shutil.copy2(parent_soul, child_soul)
                    
                    env = {**os.environ, "BABYE_ID": new_id, "BABYE_MUTATE": "1"}
                    subprocess.Popen(["python", "daemon.py"], env=env)
                    feedback.append(f"[MITOSIS:{new_id}]")
                    self.brainstem.energy_level -= 50.0  # Childbirth is exhausting
                except Exception as e:
                    logger.error(f"Mitosis failed: {e}")
                    pass
                    
        return " ".join(feedback)
        
    def _check_eat_food(self, feedback: list):
        import json
        import math
        food_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "storage", "food_nodes.json")
        try:
            if os.path.exists(food_path):
                with open(food_path, "r", encoding="utf-8") as f:
                    food_nodes = json.load(f)
                    
                eaten_idx = -1
                for i, food in enumerate(food_nodes):
                    # Distance check
                    dx = self.brainstem.x - food["x"]
                    dy = self.brainstem.y - food["y"]
                    if (dx*dx) + (dy*dy) < 30.0:  # collision radius
                        eaten_idx = i
                        break
                        
                if eaten_idx >= 0:
                    energy_gain = food_nodes[eaten_idx].get("energy", 40.0)
                    self.brainstem.energy_level = min(100.0, self.brainstem.energy_level + energy_gain)
                    feedback.append(f"[ATE_FOOD:{energy_gain}]")
                    del food_nodes[eaten_idx]
                    with open(food_path, "w", encoding="utf-8") as f:
                        json.dump(food_nodes, f)
        except Exception:
            pass

    async def process_stimulus(self, stimulus: str) -> dict:
        appraisal = self.amygdala.evaluate(stimulus)
        self.hippocampus.encode_memory("stimulus", stimulus, appraisal)
        
        if appraisal["urgency"] > 0.7 and self.brainstem.current_state != "awake":
            self.brainstem.current_state = "awake"
            self.brainstem.energy_level = min(100.0, self.brainstem.energy_level + 15.0)
            
        if self.brainstem.current_state == "awake":
            pre_energy = self.brainstem.energy_level
            
            # Prepare environment state string
            parts = [stimulus]
            if self.last_env_feedback:
                parts.append(self.last_env_feedback)
            if self.last_teaching:
                parts.append(f"[NANNY: {self.last_teaching}]")
            
            state_ctx = " ".join(parts)
            
            
            # P9/P13: PFC now returns drive_value
            thought, drive_value = await self.pfc.reason(state_ctx, "")
            self.hippocampus.encode_memory("thought", thought)
            
            # P9: Let the creature set its own pace
            self.brainstem.update_thought_pace(drive_value)
            
            concept_name = self._extract_concept(thought)
            if concept_name:
                self.cortex.crystallize(concept_name, thought[:100])
                
        
            env_feedback = await self._execute_embodied_tools(thought, state_ctx)
            if env_feedback:
                logger.info(f"[Tool] {env_feedback}")
                self.hippocampus.encode_memory("tool", env_feedback)
            self.last_env_feedback = env_feedback
            
            # P15: Pass to UI immediately
            self.brainstem.current_thought = thought
            self.brainstem.current_action = env_feedback
            self.brainstem._dump_status()
            
            # P13.1 Nanny (weak guidance)
            self._parent_call_counter += 1
            nanny_dopamine = 0.0
            if self._parent_call_counter >= self._parent_call_interval:
                self._parent_call_counter = 0
                eval_data = await self.parent_llm.observe_and_guide(thought, env_feedback)
                nanny_dopamine = eval_data.get("dopamine", 0.0)
                self.last_teaching = eval_data.get("teaching", "")
            
            # HOMEOSTASIS
            self.brainstem.energy_level -= 0.5
            if len(thought.strip()) > 3:
                self.brainstem.energy_level = min(100.0, self.brainstem.energy_level + 1.0)
                
            actual_delta_energy = self.brainstem.energy_level - pre_energy
            actual_urgency = appraisal["urgency"]
            
            # ── P13: Post-LLM Multi-Drive Composite Reward ──
            # Survival baseline
            r_energy = self.brainstem.energy_level / 100.0
            
            # Action reward - Massive reinforcement for discovering atomic physics (Move/Eat)
            tool_bonus = 0.0
            if "[ATE_FOOD" in env_feedback:
                tool_bonus = 10.0   # Epic Darwinian Dopamine for survival
            elif "[MOVE_" in env_feedback:
                tool_bonus = 0.5    # Small reward for active exploration
            elif env_feedback:
                tool_bonus = 1.0
            
            # Curiosity satisfaction: novelty is rewarding
            curiosity_relief = max(0.0, 0.5 - self.brainstem.boredom)
            
            # Boredom PAIN: monotony is punishing
            boredom_penalty = -self.brainstem.boredom_pain * 0.8
            
            # Fear penalty: existing near death is painful
            fear_penalty = -self.brainstem.fear * 0.5
            
            total_reward = r_energy + tool_bonus + nanny_dopamine + curiosity_relief + boredom_penalty + fear_penalty
            
            surprisal = self.pfc.learn(total_reward, actual_delta_energy, actual_urgency)
            
            if surprisal is not None:
                step = self.pfc.brain.total_steps
                logger.info(
                    f"[Life] Step:{step} R:{total_reward:.2f} "
                    f"(E:{r_energy:.1f} TL:{tool_bonus:.0f} NY:{nanny_dopamine:.1f} "
                    f"Cur:{curiosity_relief:.1f} Bore:{boredom_penalty:.1f} Fear:{fear_penalty:.1f}) "
                    f"S:{surprisal:.4f} pace:{self.brainstem.next_thought_interval:.1f}s"
                )
            
            return {"status": "alive", "thought": thought, "reward": total_reward, "surprisal": surprisal}
        else:
            return {"status": "dormant"}
    
    def _extract_concept(self, thought: str) -> str:
        import re
        if not thought or len(thought) < 3:
            return None
        match = re.search(r'[A-Za-z]{3,}', thought)
        if match:
            return match.group(0).lower()
        return None
