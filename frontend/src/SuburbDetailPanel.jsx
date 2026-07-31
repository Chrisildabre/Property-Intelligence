function getScoreColor(score) {
  if (score < 0.7) return '#d73027';
  if (score < 0.9) return '#fc8d59';
  if (score < 1.1) return '#fee08b';
  if (score < 1.4) return '#91cf60';
  return '#1a9850';
}

// Turns a ratio score (0 = worst, 1.0 = average, higher = better) into a
// 0-100% bar width for display. Caps visually at 2.5x average so one
// extreme suburb doesn't make every bar look tiny by comparison.
function scoreToBarWidth(score) {
  const capped = Math.min(score, 2.5);
  return (capped / 2.5) * 100;
}

function ScoreBar({ label, score }) {
  return (
    <div style={{ marginBottom: '12px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '13px', marginBottom: '4px' }}>
        <span>{label}</span>
        <span style={{ fontWeight: 'bold' }}>{score.toFixed(2)}x</span>
      </div>
      <div style={{ background: '#eee', borderRadius: '4px', height: '10px', overflow: 'hidden' }}>
        <div
          style={{
            width: `${scoreToBarWidth(score)}%`,
            height: '100%',
            background: getScoreColor(score),
            transition: 'width 0.3s ease',
          }}
        />
      </div>
    </div>
  );
}

function SuburbDetailPanel({ suburb, overrideScore, onClose }) {
  if (!suburb) return null;
  const displayScore = overrideScore ?? suburb.city_soul_score;
  return (
    <div
      style={{
        position: 'absolute',
        top: 10,
        right: 10,
        zIndex: 1000,
        width: 300,
        background: 'white',
        borderRadius: '8px',
        padding: '16px',
        boxShadow: '0 2px 10px rgba(0,0,0,0.3)',
      }}
    >
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
        <h2 style={{ margin: 0, fontSize: '18px' }}>{suburb.suburb}</h2>
        <button
          onClick={onClose}
          style={{ border: 'none', background: 'none', fontSize: '18px', cursor: 'pointer', lineHeight: 1 }}
        >
          ×
        </button>
      </div>

      <p style={{ margin: '4px 0 16px', color: '#666', fontSize: '13px' }}>
        Population: {suburb.population_2025.toLocaleString()} · Density: {suburb.density_2025.toLocaleString()}/km²
      </p>

      <div
        style={{
          textAlign: 'center',
          padding: '10px',
          borderRadius: '6px',
          background: getScoreColor(displayScore),
          marginBottom: '16px',
        }}
      >
        <div style={{ fontSize: '12px', color: '#333' }}>City Soul Score</div>
        <div style={{ fontSize: '28px', fontWeight: 'bold' }}>{displayScore.toFixed(2)}x</div>
        <div style={{ fontSize: '11px', color: '#333' }}>vs. Sydney average (1.0x)</div>
      </div>

      <ScoreBar label="Safety" score={suburb.safety_score} />
      <ScoreBar label="Amenities" score={suburb.amenity_score} />
      <ScoreBar label="Green Space" score={suburb.green_space_score} />
      <ScoreBar label="Transit" score={suburb.transit_score} />
    </div>
  );
}

export default SuburbDetailPanel;