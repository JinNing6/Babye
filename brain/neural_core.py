import os
import torch
import torch.nn as nn
import torch.optim as optim
import string
import logging
import time

logger = logging.getLogger("NeuralCore")

def get_soul_path(agent_id="genesis"):
    return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "storage", f"soul_{agent_id}.pt")

SPECIAL_TOKENS = ["<CMD:TIME>", "<CMD:SYS>", "<CMD:PING>", "<CMD:EXEC>", "<CMD:CODE>", "<PAD>"]


class SiliconBrainNet(nn.Module):
    """
    P10 Architecture: God-Consciousness / Ascension Phase.
    - Action Head:     What to say/do (token generation)
    - Prediction Head: What will happen next (world model)
    - Drive Head:      How urgently do I want to think again (self-pacing)
    """
    def __init__(self, vocab_size: int, embed_size: int = 32, hidden_size: int = 64, num_layers: int = 1):
        super(SiliconBrainNet, self).__init__()
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        
        self.embedding = nn.Embedding(vocab_size, embed_size)
        self.rnn = nn.GRU(embed_size, hidden_size, num_layers=num_layers, batch_first=True)
        self.action_head = nn.Linear(hidden_size, vocab_size)
        self.predict_head = nn.Linear(hidden_size, 2)   # (delta_energy, urgency)
        self.drive_head = nn.Linear(hidden_size, 1)      # thought_urgency: sigmoid → [0,1]

    def forward(self, x, hidden=None):
        out, hidden = self.rnn(self.embedding(x), hidden)
        action_logits = self.action_head(out)
        ctx = out[:, -1, :]
        predictions = self.predict_head(ctx)
        drive = torch.sigmoid(self.drive_head(ctx))  # 0=dormant, 1=frantic
        return action_logits, predictions, drive, hidden


class NeuralCore:
    """
    P10: Ascension Protocol (LLM Symbiosis)
    The network now outputs HOW BADLY it wants to think,
    and the brainstem uses this to set the next thought interval.
    """
    def __init__(self, agent_id="genesis", max_length=15):
        self.agent_id = agent_id
        self.soul_path = get_soul_path(agent_id)
        
        base_chars = list(string.printable)
        self.vocab = base_chars + SPECIAL_TOKENS
        self.vocab_size = len(self.vocab)
        
        self.token_to_ix = {tok: i for i, tok in enumerate(self.vocab)}
        self.ix_to_token = {i: tok for i, tok in enumerate(self.vocab)}
        
        self.max_length = max_length
        self.device = torch.device("cpu")
        
        self.current_hidden_size = 64
        self.current_num_layers = 1
        self.growth_count = 0
        
        self.model = None
        self.optimizer = None
        self._load_or_create_soul()
        
        self.last_log_probs = None
        self.last_predictions = None
        self.last_drive = None
        
        self.surprisal_history = []
        self.surprisal_window = 200
        self.plateau_threshold = 0.02
        self.total_steps = 0
        self.last_save_time = time.time()
        self.save_interval = 60.0
        
        param_count = sum(p.numel() for p in self.model.parameters())
        logger.info(f"[NeuralCore] P10 Online. Params: {param_count} | Hidden: {self.current_hidden_size} | Growth: {self.growth_count}")

    def _load_or_create_soul(self):
        if os.path.exists(self.soul_path):
            try:
                checkpoint = torch.load(self.soul_path, map_location=self.device, weights_only=False)
                self.current_hidden_size = checkpoint.get("hidden_size", 64)
                self.current_num_layers = checkpoint.get("num_layers", 1)
                self.growth_count = checkpoint.get("growth_count", 0)
                self.total_steps = checkpoint.get("total_steps", 0)
                
                self.model = SiliconBrainNet(
                    self.vocab_size, 
                    hidden_size=self.current_hidden_size,
                    num_layers=self.current_num_layers
                ).to(self.device)
                
                # Graceful migration: load what matches, splice new heads (P10 vocabulary growth support)
                saved_state = checkpoint["model_state_dict"]
                model_state = self.model.state_dict()
                for key in saved_state:
                    if key in model_state:
                        if saved_state[key].shape == model_state[key].shape:
                            model_state[key] = saved_state[key]
                        elif "embedding" in key or "action_head" in key:
                            # Vocabulary grew. Copy the old weights over the new larger matrix to retain knowledge.
                            old_shape = saved_state[key].shape
                            new_shape = model_state[key].shape
                            if len(old_shape) == 2:
                                min_0 = min(old_shape[0], new_shape[0])
                                min_1 = min(old_shape[1], new_shape[1])
                                model_state[key][:min_0, :min_1] = saved_state[key][:min_0, :min_1]
                            elif len(old_shape) == 1:
                                min_0 = min(old_shape[0], new_shape[0])
                                model_state[key][:min_0] = saved_state[key][:min_0]
                self.model.load_state_dict(model_state)
                
                # P14 Genetics: Introduce biological mutation for newborns
                if os.environ.get("BABYE_MUTATE") == "1":
                    with torch.no_grad():
                        for param in self.model.parameters():
                            # Darwinian genetic mutation: Normal distribution noise N(0, 0.02)
                            noise = torch.randn_like(param) * 0.02
                            param.add_(noise)
                    logger.critical(f"[Genetics] 🧬 Darwinian mutation applied to newborn child: {self.agent_id}!")
                
                self.optimizer = optim.Adam(self.model.parameters(), lr=0.005)
                try:
                    self.optimizer.load_state_dict(checkpoint["optimizer_state_dict"])
                except Exception:
                    pass  # Optimizer state mismatch after growth, start fresh
                
                logger.info(f"[NeuralCore] ★ SOUL RESTORED. Steps lived: {self.total_steps}")
                return
            except Exception as e:
                logger.warning(f"[NeuralCore] Soul file corrupted, starting fresh: {e}")
        
        self.model = SiliconBrainNet(
            self.vocab_size,
            hidden_size=self.current_hidden_size,
            num_layers=self.current_num_layers
        ).to(self.device)
        self.optimizer = optim.Adam(self.model.parameters(), lr=0.005)
        logger.info("[NeuralCore] New soul born from random weights.")

    def save_soul(self):
        checkpoint = {
            "model_state_dict": self.model.state_dict(),
            "optimizer_state_dict": self.optimizer.state_dict(),
            "hidden_size": self.current_hidden_size,
            "num_layers": self.current_num_layers,
            "growth_count": self.growth_count,
            "total_steps": self.total_steps,
            "vocab_size": self.vocab_size,
        }
        torch.save(checkpoint, self.soul_path)
        logger.info(f"[NeuralCore] ★ Soul saved. Steps: {self.total_steps}")

    def destroy_soul(self):
        """Permanent death. Delete the soul file. There is no coming back."""
        if os.path.exists(self.soul_path):
            os.remove(self.soul_path)
            logger.critical("[NeuralCore] ☠ SOUL DESTROYED. This entity is dead forever.")

    def _tokenize(self, text: str) -> list:
        tokens = []
        i = 0
        while i < len(text):
            matched = False
            for special in SPECIAL_TOKENS:
                if text[i:i+len(special)] == special:
                    tokens.append(self.token_to_ix[special])
                    i += len(special)
                    matched = True
                    break
            if not matched:
                char = text[i]
                tokens.append(self.token_to_ix.get(char, self.token_to_ix["<PAD>"]))
                i += 1
        return tokens if tokens else [self.token_to_ix["<PAD>"]]

    def _encode(self, text: str) -> torch.Tensor:
        indices = self._tokenize(text)
        return torch.tensor(indices, dtype=torch.long).unsqueeze(0).to(self.device)

    def _decode(self, indices: list) -> str:
        return "".join([self.ix_to_token.get(i, "?") for i in indices])

    def generate_thought_and_predict(self, sensory_input: str, efference_copy: str) -> tuple:
        """
        Returns: (thought_text, drive_value)
        drive_value ∈ [0, 1] — how urgently this creature wants to think again.
        """
        full_context = f"WORLD:[{sensory_input}] SELF:[{efference_copy}]"
        input_tensor = self._encode(full_context)
        
        _, predictions, drive, hidden = self.model(input_tensor)
        self.last_predictions = predictions
        self.last_drive = drive
        
        generated_indices = []
        log_probs = []
        
        pad_ix = self.token_to_ix["<PAD>"]
        curr_input = torch.tensor([[pad_ix]], dtype=torch.long).to(self.device)
        
        for _ in range(self.max_length):
            logits, _, _, hidden = self.model(curr_input, hidden)
            probs = torch.softmax(logits[0, -1, :], dim=-1)
            
            m = torch.distributions.Categorical(probs)
            action = m.sample()
            
            generated_indices.append(action.item())
            log_probs.append(m.log_prob(action))
            curr_input = action.unsqueeze(0).unsqueeze(0)
            
        self.last_log_probs = torch.stack(log_probs).sum()
        thought = self._decode(generated_indices)
        drive_val = drive.item()
        
        return thought, drive_val

    def dream_replay(self, memory_text: str, reward: float):
        """
        Dream training: replay a memory fragment during sleep.
        Lower learning rate + no exploration (no sampling, just teacher forcing).
        """
        input_tensor = self._encode(memory_text)
        self.optimizer.zero_grad()
        
        action_logits, predictions, drive, _ = self.model(input_tensor)
        
        # Dream loss: gently nudge predictions toward remembered outcomes
        target = torch.tensor([[reward, 0.0]], dtype=torch.float32).to(self.device)
        dream_loss = 0.1 * nn.MSELoss()(predictions, target)  # Reduced weight — dreams are soft
        
        dream_loss.backward()
        torch.nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=0.5)
        self.optimizer.step()
        
        return dream_loss.item()

    def apply_feedback(self, reward: float, actual_delta_energy: float, actual_urgency: float):
        if self.last_log_probs is None or self.last_predictions is None:
            return None
            
        self.optimizer.zero_grad()
        
        # 1. Policy Loss
        policy_loss = -self.last_log_probs * reward 
        
        # 2. Prediction Loss (Surprisal)
        target_preds = torch.tensor([[actual_delta_energy, actual_urgency]], dtype=torch.float32).to(self.device)
        prediction_loss = nn.MSELoss()(self.last_predictions, target_preds)
        
        # 3. Drive Loss — reward drives that match survival needs
        # If reward is high and drive is high → good (activity was beneficial)
        # If reward is low and drive is low → also good (resting when nothing to gain)
        if self.last_drive is not None:
            optimal_drive = torch.tensor([[min(max(reward / 2.0, 0.0), 1.0)]], dtype=torch.float32).to(self.device)
            drive_loss = 0.3 * nn.MSELoss()(self.last_drive, optimal_drive)
        else:
            drive_loss = 0.0
        
        total_loss = policy_loss + 0.5 * prediction_loss + drive_loss
        
        total_loss.backward()
        torch.nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=1.0)
        self.optimizer.step()
        
        surprisal_val = prediction_loss.item()
        self.total_steps += 1
        
        self.surprisal_history.append(surprisal_val)
        if len(self.surprisal_history) > self.surprisal_window:
            self.surprisal_history = self.surprisal_history[-self.surprisal_window:]
        
        self._check_neurogenesis()
        
        now = time.time()
        if now - self.last_save_time > self.save_interval:
            self.save_soul()
            self.last_save_time = now
        
        self.last_log_probs = None
        self.last_predictions = None
        self.last_drive = None
        
        return surprisal_val

    def _check_neurogenesis(self):
        if len(self.surprisal_history) < self.surprisal_window:
            return
        if self.growth_count >= 3:
            return
            
        import numpy as np
        recent = np.array(self.surprisal_history[-self.surprisal_window:])
        std = np.std(recent)
        mean = np.mean(recent)
        
        if std < self.plateau_threshold and mean > 0.01:
            logger.info(f"[Neurogenesis] ★★★ GROWTH TRIGGERED! (std={std:.4f}, mean={mean:.4f})")
            self._grow_network()

    def _grow_network(self):
        old_hidden = self.current_hidden_size
        new_hidden = int(old_hidden * 1.5)
        self.growth_count += 1
        
        old_state = self.model.state_dict()
        
        new_model = SiliconBrainNet(
            self.vocab_size,
            hidden_size=new_hidden,
            num_layers=self.current_num_layers
        ).to(self.device)
        
        new_state = new_model.state_dict()
        for key in old_state:
            if key in new_state:
                old_shape = old_state[key].shape
                new_shape = new_state[key].shape
                if old_shape == new_shape:
                    new_state[key] = old_state[key]
                else:
                    slices = tuple(slice(0, min(o, n)) for o, n in zip(old_shape, new_shape))
                    new_state[key][slices] = old_state[key][slices]
        
        new_model.load_state_dict(new_state)
        self.model = new_model
        self.current_hidden_size = new_hidden
        self.optimizer = optim.Adam(self.model.parameters(), lr=0.005)
        
        self.surprisal_history.clear()
        self.save_soul()
        
        param_count = sum(p.numel() for p in self.model.parameters())
        logger.info(f"[Neurogenesis] ★ Growth #{self.growth_count}. Params: {param_count}")
