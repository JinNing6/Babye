from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import asyncio
import os
import sys
import glob
import json
import time
import random
from dotenv import load_dotenv
import logging
import datetime

log_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "log")
os.makedirs(log_dir, exist_ok=True)
log_filename = datetime.datetime.now().strftime("main_%Y%m%d_%H%M%S.log")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(name)-15s | %(message)s",
    datefmt="%H:%M:%S",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(os.path.join(log_dir, log_filename), encoding='utf-8')
    ]
)

from brain.hippocampus import Hippocampus
from brain.brainstem import Brainstem
from brain.amygdala import Amygdala
from brain.pfc import PrefrontalCortex
from brain.cerebral_cortex import CerebralCortex
from brain.thalamus import Thalamus

load_dotenv()

# Assemble the Brain
hippocampus = Hippocampus()
brainstem = Brainstem(hippocampus=hippocampus)
amygdala = Amygdala()
pfc = PrefrontalCortex()
cortex = CerebralCortex()
thalamus = Thalamus(brainstem, hippocampus, amygdala, pfc, cortex)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Start the background continuous stream of consciousness
    task = asyncio.create_task(brainstem.run_continuous_stream(thalamus))
    ecology_task = asyncio.create_task(ecology_loop())
    yield
    # Shutdown
    brainstem.stop()
    task.cancel()
    ecology_task.cancel()

async def ecology_loop():
    storage_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "storage")
    food_path = os.path.join(storage_dir, "food_nodes.json")
    while True:
        try:
            food = []
            if os.path.exists(food_path):
                with open(food_path, "r", encoding="utf-8") as f:
                    food = json.load(f)
            
            # Keep a healthy ecosystem of around 20-30 food particles
            if len(food) < 25:
                # 30% chance to drop 1-3 food particles
                if random.random() < 0.3:
                    for _ in range(random.randint(1, 3)):
                        food.append({
                            "id": f"f_{int(time.time()*1000)}_{random.randint(100,999)}",
                            "x": random.uniform(5.0, 95.0),
                            "y": random.uniform(5.0, 95.0),
                            "energy": 40.0,
                            "birth": time.time()
                        })
            
            # Prune very old rotten food (older than 5 minutes)
            now = time.time()
            food = [f for f in food if now - f.get("birth", 0) < 300]
            
            with open(food_path, "w", encoding="utf-8") as f:
                json.dump(food, f)
        except Exception as e:
            pass
        await asyncio.sleep(2.0)

class GodAction(BaseModel):
    action: str
    x: float = None
    y: float = None

app = FastAPI(title="Babye Brain API", description="Silicon-based Lifeform Biomimetic API", lifespan=lifespan)

@app.post("/api/god/action")
def trigger_god_action(payload: GodAction):
    storage_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "storage")
    now = time.time()
    
    if payload.action == "food" and payload.x is not None and payload.y is not None:
        food_path = os.path.join(storage_dir, "food_nodes.json")
        food = []
        if os.path.exists(food_path):
            try:
                with open(food_path, "r", encoding="utf-8") as f:
                    food = json.load(f)
            except: pass
        for _ in range(5):
            food.append({
                "id": f"godf_{int(now*1000)}_{random.randint(100,999)}",
                "x": payload.x + random.uniform(-2, 2),
                "y": payload.y + random.uniform(-2, 2),
                "energy": 50.0,
                "birth": now
            })
        with open(food_path, "w", encoding="utf-8") as f:
            json.dump(food, f)
            
    elif payload.action in ["meteor", "rain", "clear"]:
        events_path = os.path.join(storage_dir, "god_events.json")
        events = {"weather": "clear", "weather_expires": 0, "meteors": []}
        if os.path.exists(events_path):
            try:
                with open(events_path, "r", encoding="utf-8") as f:
                    events = json.load(f)
            except: pass
            
        if payload.action == "meteor" and payload.x is not None:
            events["meteors"].append({
                "id": f"met_{int(now*1000)}",
                "x": payload.x,
                "y": payload.y,
                "timestamp": now
            })
        elif payload.action == "rain":
            events["weather"] = "rain"
            events["weather_expires"] = now + 45.0
        elif payload.action == "clear":
            events["weather"] = "clear"
            
        events["meteors"] = [m for m in events.get("meteors", []) if now - m["timestamp"] < 5.0]
        with open(events_path, "w", encoding="utf-8") as f:
            json.dump(events, f)
            
    return {"status": "success", "msg": f"God initiated {payload.action}"}

@app.get("/api/god/events")
def get_god_events():
    events_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "storage", "god_events.json")
    if os.path.exists(events_path):
        try:
            with open(events_path, "r", encoding="utf-8") as f:
                events = json.load(f)
                now = time.time()
                if events.get("weather") == "rain" and now > events.get("weather_expires", 0):
                    events["weather"] = "clear"
                events["meteors"] = [m for m in events.get("meteors", []) if now - m["timestamp"] < 5.0]
                return events
        except Exception:
            pass
    return {"weather": "clear", "meteors": []}
    

class StimulusRequest(BaseModel):
    stimulus: str

@app.post("/api/stimulus")
def receive_stimulus(request: StimulusRequest):
    # Sensory input goes straight to the Thalamus gateway
    response = thalamus.process_stimulus(request.stimulus)
    return response

@app.get("/api")
def read_root():
    return {
        "status": "alive",
        "brain_state": brainstem.current_state,
        "energy_level": f"{brainstem.energy_level:.1f}%"
    }

@app.get("/api/population")
def get_population():
    storage_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "storage")
    status_files = glob.glob(os.path.join(storage_dir, "*_status.json"))
    
    population = []
    current_time = time.time()
    for sf in status_files:
        try:
            with open(sf, "r", encoding="utf-8") as f:
                data = json.load(f)
                if current_time - data.get("last_update", 0) > 30:
                    os.remove(sf) # cleanup dead agent status
                else:
                    population.append(data)
        except Exception:
            pass
            
    return {"population": population}

@app.get("/api/species_ui")
def get_species_ui():
    ui_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "storage", "species.css")
    if os.path.exists(ui_path):
        try:
            with open(ui_path, "r", encoding="utf-8") as f:
                return {"css": f.read()}
        except Exception:
            pass
    return {"css": ""}

@app.get("/api/food")
def get_food():
    food_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "storage", "food_nodes.json")
    if os.path.exists(food_path):
        try:
            with open(food_path, "r", encoding="utf-8") as f:
                return {"food": json.load(f)}
        except Exception:
            pass
    return {"food": []}

@app.get("/api/matter")
def get_matter():
    objects_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "storage", "world_objects.json")
    if os.path.exists(objects_path):
        try:
            with open(objects_path, "r", encoding="utf-8") as f:
                objects = json.load(f)
                return {"matter": objects}
        except Exception:
            pass
    return {"matter": []}

# Serve the compiled React App
frontend_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "frontend", "dist")
if os.path.isdir(frontend_dir):
    app.mount("/assets", StaticFiles(directory=os.path.join(frontend_dir, "assets")), name="assets")
    
    @app.get("/{full_path:path}")
    async def serve_frontend(full_path: str):
        if full_path == "" or full_path == "index.html":
            return FileResponse(os.path.join(frontend_dir, "index.html"))
        
        file_path = os.path.join(frontend_dir, full_path)
        if os.path.isfile(file_path):
            return FileResponse(file_path)
            
        return FileResponse(os.path.join(frontend_dir, "index.html"))
