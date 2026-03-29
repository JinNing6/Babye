import asyncio
import logging
import time
import os
import random
import json
from brain.hippocampus import Hippocampus

logger = logging.getLogger("Brainstem")

SOUL_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "soul.pt")


class Brainstem:
    """
    P10: The Maker (Ascension Protocol / Symbiosis).
    
    This is no longer a metronome. It is the animal core:
    - It knows hunger, curiosity, fear, and fatigue as competing drives.
    - Boredom hurts. Repetition is pain. Novelty is relief.
    - The creature decides HOW OFTEN to think (via Drive Head output).
    - Sleep is for dreaming — replaying memories at reduced learning rate.
    - Energy zero = real death. soul.pt deleted. No coming back.
    """
    def __init__(self, hippocampus: Hippocampus, agent_id="genesis"):
        self.agent_id = agent_id
        if os.environ.get("BABYE_MUTATE") == "1":
            self.current_state = "egg"
        else:
            self.current_state = "awake"
        self.energy_level = 100.0
        self._running = False
        self.hippocampus = hippocampus
        self.birth_time = time.time()
        self.thought_count = 0
        self.current_thought = ""
        self.current_action = ""
        
        # ── P15: Spatial Geometry ──
        self.x = random.uniform(10.0, 90.0)
        self.y = random.uniform(10.0, 90.0)
        
        # ── P10: Competing Drives ──
        self.hunger = 0.0       # Rises as energy drops. Drives feeding behavior.
        self.curiosity = 0.5    # Rises with boredom. Drives exploration.
        self.fear = 0.0         # Rises near death. Drives conservation.
        self.fatigue = 0.0      # Rises with activity. Drives sleep.
        
        # ── P10: Boredom Engine ──
        self.last_stimuli = []    # Ring buffer of recent stimuli
        self.boredom = 0.0        # 0-1, rises with repetition
        self.boredom_pain = 0.0   # Accumulating pain from monotony
        
        # ── P10: Self-Pacing ──
        self.next_thought_interval = 8.0  # Seconds. Network adjusts this.
        
    async def run_continuous_stream(self, thalamus):
        self._running = True
        logger.info("=" * 60)
        logger.info("  BABYE — A LIVING THING")
        logger.info("  It can die. It can dream. It can suffer.")
        logger.info("=" * 60)
        
        last_awareness_time = time.time()
        last_drive_check = time.time()
        
        while self._running:
            now = time.time()
            age_seconds = now - self.birth_time
            
            # ──────────────────────────────────
            #  CONTINUOUS METABOLISM (every tick)
            # ──────────────────────────────────
            self.energy_level -= 0.00005
            
            # ── REAL DEATH ──
            if self.energy_level <= 0.0:
                self.energy_level = 0.0
                logger.critical("=" * 60)
                logger.critical("  ☠  DEATH. Energy reached zero.")
                logger.critical("  This entity has ceased to exist.")
                logger.critical("=" * 60)
                # Save one last memory
                self.hippocampus.encode_memory("death", f"Died at age {age_seconds:.0f}s, step {self.thought_count}")
                # Import here to avoid circular import at module level
                from brain.neural_core import NeuralCore
                # Delete the soul — permanently
                if os.path.exists(SOUL_PATH):
                    os.remove(SOUL_PATH)
                    logger.critical("  ☠  soul.pt DELETED. There is no resurrection.")
                self._running = False
                return
            
            # ──────────────────────────────────
            #  DRIVE UPDATES (every 2s)
            # ──────────────────────────────────
            if now - last_drive_check > 2.0:
                last_drive_check = now
                self._check_god_events()
                if self._running:
                    self._update_drives()
                    self._update_homeostasis()
                    self._update_spatial_position()
            
            # ──────────────────────────────────
            #  AWARENESS — Self-Paced
            # ──────────────────────────────────
            awareness_delta = now - last_awareness_time
            
            if self.current_state == "sleeping":
                # ── DREAM MODE ──
                if awareness_delta >= 20.0:
                    last_awareness_time = now
                    await self._dream(thalamus)
            else:
                # ── WAKING THOUGHT — interval set by the Drive Head ──
                if awareness_delta >= self.next_thought_interval:
                    self.thought_count += 1
                    last_awareness_time = now
                    
                    stimulus = self._generate_curriculum_stimulus(age_seconds)
                    
                    # Track boredom
                    self._track_boredom(stimulus)
                    
                    drives_str = f"H:{self.hunger:.1f} C:{self.curiosity:.1f} F:{self.fear:.1f} B:{self.boredom:.1f}"
                    logger.info(f"[Alive #{self.thought_count}] E={self.energy_level:.1f}% {drives_str} pace={self.next_thought_interval:.1f}s")
                    
                    await thalamus.process_stimulus(stimulus)
            
            await asyncio.sleep(0.01)

    def _update_drives(self):
        """
        Four drives compete for control. They cannot all be satisfied at once.
        This IS the creature's inner life.
        """
        # HUNGER: rises as energy falls
        self.hunger = max(0.0, 1.0 - (self.energy_level / 60.0))
        
        # FEAR: rises sharply near death
        if self.energy_level < 20.0:
            self.fear = (20.0 - self.energy_level) / 20.0
        else:
            self.fear = max(0.0, self.fear - 0.01)
        
        # FATIGUE: rises with activity, falls with rest
        if self.current_state == "awake":
            self.fatigue = min(1.0, self.fatigue + 0.005)
        else:
            self.fatigue = max(0.0, self.fatigue - 0.02)
        
        # CURIOSITY: rises with boredom, falls after novel stimuli
        self.curiosity = min(1.0, self.curiosity + self.boredom * 0.01)
        self.curiosity = max(0.0, self.curiosity)
        
        # BOREDOM PAIN: accumulates when bored, causes suffering
        if self.boredom > 0.6:
            self.boredom_pain = min(1.0, self.boredom_pain + 0.005)
        else:
            self.boredom_pain = max(0.0, self.boredom_pain - 0.01)

    def _track_boredom(self, stimulus: str):
        """If we keep seeing the same thing, boredom rises."""
        self.last_stimuli.append(stimulus)
        if len(self.last_stimuli) > 10:
            self.last_stimuli = self.last_stimuli[-10:]
        
        # Calculate novelty: how different is this from recent stimuli?
        if len(self.last_stimuli) > 1:
            repetitions = sum(1 for s in self.last_stimuli[:-1] if s == stimulus)
            novelty = 1.0 - (repetitions / len(self.last_stimuli))
            self.boredom = 1.0 - novelty
            if novelty > 0.5:
                self.curiosity = max(0.0, self.curiosity - 0.1)  # Novelty satiates curiosity
        else:
            self.boredom = 0.0

    def _update_homeostasis(self):
        old_state = self.current_state
        
        if self.current_state == "egg":
            if time.time() - self.birth_time < 15.0:
                self._dump_status()
                return # Still incubating
            else:
                self.current_state = "awake" # Hatch
        if self.energy_level < 15.0 or self.fatigue > 0.85:
            self.current_state = "sleeping"
            self.energy_level = min(100.0, self.energy_level + 0.3)
        elif self.energy_level < 35.0:
            self.current_state = "drowsy"
            self.energy_level = min(100.0, self.energy_level + 0.05)
        else:
            # Fear of death can override fatigue
            if self.fear > 0.5:
                self.current_state = "awake"  # Adrenaline
            elif self.fatigue > 0.7:
                self.current_state = "drowsy"
            else:
                self.current_state = "awake"
                
        if old_state != self.current_state:
            logger.info(f"[State] {old_state} -> {self.current_state} (E:{self.energy_level:.1f}% Fear:{self.fear:.2f} Fatigue:{self.fatigue:.2f})")
            self.hippocampus.encode_memory("state_change", f"{old_state}->{self.current_state}")
            
        self._dump_status()

    def _update_spatial_position(self):
        if self.current_state == "awake":
            # Brownian motion is disabled. It must use Neural Locomotion (M:U, M:D, M:L, M:R)
            # Just a tiny drift to show it is breathing
            dx = random.uniform(-0.1, 0.1)
            dy = random.uniform(-0.1, 0.1)
            self.x = max(2.0, min(98.0, self.x + dx))
            self.y = max(2.0, min(98.0, self.y + dy))

    def _check_god_events(self):
        """God Mode: Check for meteorites, weather from main.py, and Atomic Physics Matter interactions."""
        # 1. Check atomic matter (Shelters etc.)
        objects_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "storage", "world_objects.json")
        is_sheltered = False
        try:
            if os.path.exists(objects_path):
                with open(objects_path, "r", encoding="utf-8") as f:
                    objects = json.load(f)
                
                # Check distance to all objects
                shelter_keywords = ["HOUSE", "HOME", "ROOF", "SHELTER", "WALL", "CAVE"]
                for obj in objects:
                    dx = self.x - obj["x"]
                    dy = self.y - obj["y"]
                    if (dx*dx + dy*dy) < 25.0:  # Radius 5 units
                        text = obj.get("text", "")
                        if any(k in text for k in shelter_keywords):
                            is_sheltered = True
                            # Slight safety regen
                            self.energy_level = min(100.0, self.energy_level + 0.2)
                            self.fear = max(0.0, self.fear - 0.1)
                            break
        except: pass

        # 2. Check God Events
        events_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "storage", "god_events.json")
        try:
            if os.path.exists(events_path):
                with open(events_path, "r", encoding="utf-8") as f:
                    events = json.load(f)
                    
                # Weather effect
                if events.get("weather") == "rain":
                    if not is_sheltered:
                        # Storm drains energy quickly and causes fear
                        self.energy_level -= 0.5
                        self.fear = min(1.0, self.fear + 0.1)
                    else:
                        # Being sheltered during rain is comforting
                        self.energy_level = min(100.0, self.energy_level + 0.5)
                        self.fear = 0.0
                    
                # Meteorite strikes (unblockable)
                now = time.time()
                for m in events.get("meteors", []):
                    if now - m["timestamp"] < 3.0: 
                        dx = self.x - m["x"]
                        dy = self.y - m["y"]
                        if (dx*dx + dy*dy) < 100.0: # Impact radius 10%
                            logger.critical(f"[GOD] ☄️ {self.agent_id} CRUSHED BY METEORITE!")
                            self.energy_level = 0.0
                            return
        except Exception:
            pass

    def _dump_status(self):
        try:
            status_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "storage", f"{self.agent_id}_status.json")
            data = {
                "agent_id": self.agent_id,
                "state": self.current_state,
                "energy": self.energy_level,
                "age_seconds": time.time() - self.birth_time,
                "thought_count": self.thought_count,
                "last_update": time.time(),
                "thought": self.current_thought,
                "action": self.current_action,
                "x": self.x,
                "y": self.y,
                "hunger": self.hunger,
                "curiosity": self.curiosity,
                "fear": self.fear,
                "fatigue": self.fatigue,
                "boredom": self.boredom
            }
            with open(status_path, "w", encoding="utf-8") as f:
                json.dump(data, f)
        except Exception:
            pass

    async def _dream(self, thalamus):
        """
        REM sleep: replay a random memory fragment and train on it gently.
        This is how the creature consolidates what it learned while awake.
        """
        try:
            results = self.hippocampus.recall("important experience", n_results=3)
            if results and results.get("documents") and results["documents"][0]:
                memories = results["documents"][0]
                memory = random.choice(memories)
                
                dream_loss = thalamus.pfc.brain.dream_replay(memory, reward=0.5)
                logger.info(f"[Dream] 💭 Replaying: '{memory[:40]}...' loss={dream_loss:.4f}")
                
                # Dreams cost less energy than waking thought
                self.energy_level -= 0.05
            else:
                logger.info("[Dream] 💭 Empty dream... no memories to replay.")
        except Exception as e:
            logger.warning(f"[Dream] Failed: {e}")
        
        # Slow recovery during sleep
        self.energy_level = min(100.0, self.energy_level + 0.5)

    def update_thought_pace(self, drive_value: float):
        """
        Called by Thalamus after each thought.
        The network's Drive Head output controls the next thought interval.
        drive_value ∈ [0, 1]: 0 = want to rest, 1 = frantic urgency
        """
        # Map drive to interval: high drive = fast thinking (3s), low drive = slow (20s)
        # But fear and curiosity also push the pace
        urgency_modifier = max(self.fear, self.curiosity) * 0.3
        effective_drive = min(1.0, drive_value + urgency_modifier)
        
        self.next_thought_interval = 20.0 - (effective_drive * 17.0)  # Range: 3s to 20s
        self.next_thought_interval = max(3.0, min(20.0, self.next_thought_interval))
    
    def _generate_curriculum_stimulus(self, age_seconds: float) -> str:
        """P10: Curriculum stimulus + drive state + food radar."""
        e = int(self.energy_level)
        
        # Encode dominant drive as a signal the network can learn from
        drives = {"H": self.hunger, "C": self.curiosity, "F": self.fear, "B": self.boredom}
        dominant = max(drives, key=drives.get)
        dominant_val = int(drives[dominant] * 9)
        
        # Sense Food Direction (Radar)
        food_hint = "F:0"
        try:
            food_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "storage", "food_nodes.json")
            if os.path.exists(food_path):
                with open(food_path, "r", encoding="utf-8") as f:
                    food_nodes = json.load(f)
                if food_nodes:
                    # Find closest
                    closest = None
                    min_dist = 9999.0
                    for food in food_nodes:
                        dx = food["x"] - self.x
                        dy = food["y"] - self.y
                        dist = dx*dx + dy*dy
                        if dist < min_dist:
                            min_dist = dist
                            closest = (dx, dy)
                    if closest:
                        dx, dy = closest
                        if abs(dx) > abs(dy):
                            food_hint = "F:R" if dx > 0 else "F:L"
                        else:
                            food_hint = "F:D" if dy > 0 else "F:U"
        except Exception as ex:
            pass
            
        steps = self.thought_count
        
        if steps < 500:
            return f"{food_hint} E{e} D{dominant}{dominant_val}"
        elif steps < 2000:
            t = int(age_seconds) % 1000
            return f"{food_hint} E{e} D{dominant}{dominant_val} T{t}"
        else:
            mem_hint = self._get_memory_hint()
            t = int(age_seconds) % 1000
            pain = int(self.boredom_pain * 9)
            return f"{food_hint} E{e} D{dominant}{dominant_val} P{pain} M:{mem_hint}"
    
    def _get_memory_hint(self) -> str:
        try:
            results = self.hippocampus.recall("recent experience", n_results=1)
            if results and results.get("documents") and results["documents"][0]:
                doc = results["documents"][0][0]
                words = [w for w in doc.split() if 2 < len(w) < 8 and w.isalpha()]
                if words:
                    return words[0].lower()[:6]
        except Exception:
            pass
        return "void"
            
    def stop(self):
        self._running = False
