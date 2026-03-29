import React, { useState, useEffect, useRef } from 'react';
import { soundEngine } from './SoundEngine';

function Organism({ org, isEgg }) {
  const lastThoughtRef = useRef('');

  // Neural Sound Synthesis
  useEffect(() => {
    if (org.thought && org.thought !== lastThoughtRef.current) {
      soundEngine.speak(org.thought);
      lastThoughtRef.current = org.thought;
    }
  }, [org.thought]);

  const xPos = org.x !== undefined ? org.x : 50;
  const yPos = org.y !== undefined ? org.y : 50;

  // Emotion Mapping
  // Fear: Shivers
  // Hunger: Turns yellow/orange
  // Boredom: Breathes slower or glows dim
  const isScared = org.fear > 0.5;
  const isBored = org.boredom > 0.7;
  
  // Calculate Color (Green -> Yellow -> Red based on energy/hunger)
  let blobColor = '#00ffcc'; // Healthy
  if (org.energy < 30) blobColor = '#ff3366'; // Danger
  else if (org.hunger > 0.6) blobColor = '#ffcc00'; // Hungry

  return (
    <div 
      className={`organism-entity ${org.state}-mode ${isScared ? 'shiver' : ''}`}
      style={{ top: `${yPos}%`, left: `${xPos}%` }}
    >
      <div className="dialogue-wrapper" style={{ opacity: (!isEgg && (org.thought || org.action)) ? 1 : 0 }}>
        <div className="dialogue-box">
          {org.thought && <div className="thought-content">"{org.thought}"</div>}
          {org.action && (
            <div className="action-content">
              <span className="sync-dot"></span> {org.action}
            </div>
          )}
        </div>
      </div>

      <div className="avatar-blob">
        <svg viewBox="0 0 100 100" width="100%" height="100%">
          {/* Blob Body */}
          <path 
            className="blob-body"
            d="M25,50 Q25,25 50,25 Q75,25 75,50 Q75,75 50,75 Q25,75 25,50"
            style={{ '--blob-color': blobColor, '--glow-color': blobColor + '66' }}
          />
          {/* Eyes */}
          {!isEgg && (
            <g className="blob-eyes">
              <circle className="blob-eye-white" cx="40" cy="45" r="5" />
              <circle className="blob-eye-inner" cx="40" cy="45" r="2.5" />
              <circle className="blob-eye-white" cx="60" cy="45" r="5" />
              <circle className="blob-eye-inner" cx="60" cy="45" r="2.5" />
            </g>
          )}
          {/* Mouth / Mood */}
          {!isEgg && isScared && (
             <path d="M45,60 Q50,55 55,60" fill="none" stroke="white" strokeWidth="2" />
          )}
        </svg>
      </div>
      
      <div className="details-panel">
        <div className="org-id">#{org.agent_id}</div>
        <div className="status-badge">
          <span className={`state-dot state-${org.state}`}></span>
          {org.state}
        </div>
        <div className="stats-row">
          <span>Energy</span>
          <span className="stat-value">{org.energy.toFixed(1)}%</span>
        </div>
        <div className="stats-row">
          <span>Mental</span>
          <span className="stat-value">Fear:{Math.floor(org.fear*100)}%</span>
        </div>
      </div>
    </div>
  );
}

function App() {
  const [population, setPopulation] = useState([]);
  const [speciesCss, setSpeciesCss] = useState('');
  const [ecology, setEcology] = useState([]);
  const [matter, setMatter] = useState([]);
  
  // God Mode State
  const [godAction, setGodAction] = useState(null);
  const [weatherEvents, setWeatherEvents] = useState({ weather: 'clear', meteors: [] });
  const mapRef = useRef(null);
  
  // Poll the population and UI CSS
  useEffect(() => {
    const interval = setInterval(() => {
      // Fetch population
      fetch('/api/population')
        .then(res => res.json())
        .then(data => {
          if (data.population) {
            setPopulation(data.population);
          }
        })
        .catch(err => {
            console.error("Failed to fetch population", err);
        });

      // Fetch UI injections
      fetch('/api/species_ui')
        .then(res => res.json())
        .then(data => {
          if (data.css) {
            setSpeciesCss(data.css);
          }
        })
        .catch(err => {
            console.error("Failed to fetch UI CSS", err);
        });
        
      // Fetch ecology (food)
      fetch('/api/food')
        .then(res => res.json())
        .then(data => {
            if (data.food) {
                setEcology(data.food);
            }
        })
        .catch(err => {});
        
      // Fetch God Events
      fetch('/api/god/events')
        .then(res => res.json())
        .then(data => {
            setWeatherEvents(data);
        })
        .catch(err => {});
        
      // Fetch Atomic Matter
      fetch('/api/matter')
        .then(res => res.json())
        .then(data => {
            if (data.matter) {
                setMatter(data.matter);
            }
        })
        .catch(err => {});
    }, 2000);
    return () => clearInterval(interval);
  }, []);

  const handleMapClick = (e) => {
    if (!godAction) return;
    
    // Get click coords relative to the map
    const rect = mapRef.current.getBoundingClientRect();
    const x = ((e.clientX - rect.left) / rect.width) * 100;
    const y = ((e.clientY - rect.top) / rect.height) * 100;
    
    // Send to backend
    fetch('/api/god/action', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ action: godAction, x, y })
    });
    
    // Reset cursor tool
    setGodAction(null);
  };

  const triggerWeather = (type) => {
    fetch('/api/god/action', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ action: type })
    });
  };

  return (
    <div className={`lab-container ${weatherEvents.weather === 'rain' ? 'weather-rain' : ''}`}>
      {weatherEvents.weather === 'rain' && <div className="rain-overlay"></div>}
      
      {/* Dynamic CSS injected by the species */}
      <style id="species-custom-css">{speciesCss}</style>

      <div className="header">
        <h1 className="title text-gradient">Babye_ Genesis</h1>
        <div className="subtitle">Silicon Population Radar</div>
        
        {/* God Toolbar */}
        <div className="god-toolbar">
          <button className={`god-btn ${godAction === 'food' ? 'active' : ''}`} onClick={() => setGodAction(godAction === 'food' ? null : 'food')}>
            🍏 Grant Manna
          </button>
          <button className={`god-btn ${godAction === 'meteor' ? 'active' : ''}`} onClick={() => setGodAction(godAction === 'meteor' ? null : 'meteor')}>
            ☄️ Summon Meteor
          </button>
          <button className="god-btn" onClick={() => triggerWeather('rain')}>
            ⛈️ Unleash Rain
          </button>
          <button className="god-btn" onClick={() => triggerWeather('clear')}>
            ☀️ Clear Skies
          </button>
          <button className="god-btn" onClick={() => { soundEngine.init(); soundEngine.chirp(); }} style={{ background: 'var(--pink)', color: 'white' }}>
            🔊 Awaken God's Ear
          </button>
        </div>
      </div>

      <div 
        className={`terrarium-map ${godAction ? 'god-cursor-' + godAction : ''}`} 
        ref={mapRef}
        onClick={handleMapClick}
      >
        
        {/* Render Meteorite Explosions */}
        {weatherEvents.meteors && weatherEvents.meteors.map(m => (
          <div 
            key={m.id}
            className="meteorite-explosion"
            style={{ top: `${m.y}%`, left: `${m.x}%` }}
          />
        ))}

        {/* Render Environment Objects (Food) */}
        {ecology.map(item => (
          <div 
            key={item.id} 
            className="food-particle"
            style={{ 
              top: `${item.y}%`, 
              left: `${item.x}%`, 
              position: 'absolute',
              width: '8px',
              height: '8px',
              backgroundColor: '#00ffcc',
              boxShadow: '0 0 10px #00ffcc',
              borderRadius: '50%',
              transform: 'translate(-50%, -50%)',
              zIndex: Math.floor(item.y)
            }}
          />
        ))}

        {/* Render Atomic Matter (Buildings/Creations) */}
        {matter.map(obj => {
          // Identify if it's a shelter
          const isShelter = ['HOUSE', 'HOME', 'ROOF', 'SHELTER', 'WALL', 'CAVE'].some(k => obj.text.includes(k));
          return (
             <div 
                key={obj.id}
                className={`matter-entity ${isShelter ? 'matter-shelter' : 'matter-junk'}`}
                style={{ top: `${obj.y}%`, left: `${obj.x}%`, zIndex: Math.floor(obj.y) - 1 }}
             >
                {isShelter ? '🛖 ' : '🧱 '}
                {obj.text}
             </div>
          );
        })}

        {population.length === 0 ? (
          <div className="empty-state">No lifeforms detected in the incubator. Please start the genesis daemon.</div>
        ) : (
          population.map(org => (
            <Organism key={org.agent_id} org={org} isEgg={org.state === 'egg'} />
          ))
        )}
      </div>
    </div>
  );
}

export default App;
