import React, { useState, useEffect, useRef } from 'react';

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
            🍏 赐予天粮
          </button>
          <button className={`god-btn ${godAction === 'meteor' ? 'active' : ''}`} onClick={() => setGodAction(godAction === 'meteor' ? null : 'meteor')}>
            ☄️ 天降陨石
          </button>
          <button className="god-btn" onClick={() => triggerWeather('rain')}>
            ⛈️ 降下大雨
          </button>
          <button className="god-btn" onClick={() => triggerWeather('clear')}>
            ☀️ 晴空万里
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
          population.map(org => {
            const isEgg = org.state === "egg";
            const xPos = org.x !== undefined ? org.x : 50;
            const yPos = org.y !== undefined ? org.y : 50;

            return (
              <div 
                key={org.agent_id} 
                className={`organism-entity ${isEgg ? 'egg-mode' : 'awake-mode'}`}
                style={{ top: `${yPos}%`, left: `${xPos}%` }}
              >
                
                {/* Dialogue Box showing live thought and action */}
                <div className="dialogue-wrapper" style={{ opacity: (!isEgg && (org.thought || org.action)) ? 1 : 0 }}>
                  <div className="dialogue-box">
                    {org.thought && (
                      <div className="thought-content">"{org.thought}"</div>
                    )}
                    {org.action && (
                      <div className="action-content">
                        <span className="sync-dot"></span> {org.action}
                      </div>
                    )}
                  </div>
                </div>

                {/* The Little Person / Avatar Entity */}
                <div className="avatar-container">
                  <div className="energy-ring"></div>
                  <div className="energy-ring-inner"></div>
                  <div className="neural-core"></div>
                  <div className="platform"></div>
                </div>
                
                {/* Organism Details Panel */}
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
                    <span>Age</span>
                    <span className="stat-value">{Math.floor(org.age_seconds)}s</span>
                  </div>
                  <div className="stats-row">
                    <span>Thoughts</span>
                    <span className="stat-value">{org.thought_count}</span>
                  </div>
                </div>

              </div>
            );
          })
        )}
      </div>
    </div>
  );
}

export default App;
