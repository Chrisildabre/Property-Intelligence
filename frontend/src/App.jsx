import { useState, useEffect } from 'react';
import { MapContainer, TileLayer, CircleMarker, Popup } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';

const API_URL = import.meta.env.VITE_API_URL;

// Remember: city_soul_score is a ratio where 1.0 = exactly the Sydney average
function getScoreColor(score) {
  if (score < 0.7) return '#d73027';   // red — well below average
  if (score < 0.9) return '#fc8d59';   // orange
  if (score < 1.1) return '#fee08b';   // yellow — near average
  if (score < 1.4) return '#91cf60';   // light green
  return '#1a9850';                    // dark green — well above average
}

function App() {
  const [suburbs, setSuburbs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetch(`${API_URL}/suburbs`)
      .then((res) => {
        if (!res.ok) throw new Error(`API error: ${res.status}`);
        return res.json();
      })
      .then((data) => {
        setSuburbs(data);
        setLoading(false);
      })
      .catch((err) => {
        setError(err.message);
        setLoading(false);
      });
  }, []);

  if (loading) return <p style={{ padding: '2rem' }}>Loading suburbs...</p>;
  if (error) return <p style={{ padding: '2rem', color: 'red' }}>Error: {error}</p>;

  const sydneyCenter = [-33.87, 151.15];

  return (
    <div style={{ height: '100vh', width: '100vw' }}>
      <MapContainer center={sydneyCenter} zoom={10} style={{ height: '100%', width: '100%' }}>
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        {suburbs.map((suburb) => (
          <CircleMarker
            key={suburb.suburb}
            center={[suburb.centroid_lat, suburb.centroid_lon]}
            radius={7}
            fillColor={getScoreColor(suburb.city_soul_score)}
            fillOpacity={0.85}
            color="#333"
            weight={1}
          >
            <Popup>
              <strong>{suburb.suburb}</strong>
              <br />
              City Soul Score: {suburb.city_soul_score}
              <br />
              Population: {suburb.population_2025.toLocaleString()}
            </Popup>
          </CircleMarker>
        ))}
      </MapContainer>
    </div>
  );
}

export default App;