import { useState, useEffect } from 'react';

const API_URL = import.meta.env.VITE_API_URL;

function UndervaluedSuburbsModal({ onClose, onSelectSuburb }) {
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetch(`${API_URL}/undervalued-suburbs?limit=20`)
      .then((res) => {
        if (!res.ok) throw new Error('Could not load undervalued suburbs');
        return res.json();
      })
      .then(setData)
      .catch((err) => setError(err.message));
  }, []);

  return (
    <div
      style={{
        position: 'fixed',
        top: 0, left: 0, right: 0, bottom: 0,
        background: 'rgba(0,0,0,0.5)',
        zIndex: 2000,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
      }}
      onClick={onClose}
    >
      <div
        style={{
          background: 'white',
          borderRadius: '8px',
          padding: '20px',
          width: 640,
          maxWidth: '90vw',
          maxHeight: '85vh',
          overflowY: 'auto',
          boxShadow: '0 4px 20px rgba(0,0,0,0.4)',
        }}
        onClick={(e) => e.stopPropagation()}
      >
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <h2 style={{ margin: 0, fontSize: '18px' }}>Undervalued Suburb Finder</h2>
          <button onClick={onClose} style={{ border: 'none', background: 'none', fontSize: '20px', cursor: 'pointer' }}>
            ×
          </button>
        </div>

        <p style={{ color: '#666', fontSize: '12px', marginTop: '10px', lineHeight: 1.5 }}>
          Combines rental yield (rent relative to price) with how much a suburb's price growth has
          lagged behind its 5 most similar suburbs over the last 2 years. Higher yield and bigger
          catch-up potential both push a suburb up this list. Yield tends to be structurally higher
          in cheaper suburbs, so this list will lean toward more affordable areas even among
          genuinely underpriced ones — not a guarantee of a good investment, just a data signal.
        </p>

        {error && <p style={{ color: 'red' }}>{error}</p>}

        {!data && !error && <p style={{ color: '#999', fontSize: '13px', marginTop: '12px' }}>Loading...</p>}

        {data && (
          <table style={{ width: '100%', borderCollapse: 'collapse', marginTop: '14px', fontSize: '12px' }}>
            <thead>
              <tr style={{ borderBottom: '2px solid #ddd', textAlign: 'left' }}>
                <th style={{ padding: '6px 4px' }}>#</th>
                <th style={{ padding: '6px 4px' }}>Suburb</th>
                <th style={{ padding: '6px 4px', textAlign: 'right' }}>Price</th>
                <th style={{ padding: '6px 4px', textAlign: 'right' }}>Yield</th>
                <th style={{ padding: '6px 4px', textAlign: 'right' }}>Growth Lag</th>
                <th style={{ padding: '6px 4px', textAlign: 'right' }}>Trend Fit</th>
              </tr>
            </thead>
            <tbody>
              {data.suburbs.map((s) => (
                <tr
                  key={s.suburb}
                  onClick={() => onSelectSuburb(s.suburb)}
                  style={{ borderBottom: '1px solid #eee', cursor: 'pointer' }}
                  onMouseEnter={(e) => (e.currentTarget.style.background = '#f5f5f5')}
                  onMouseLeave={(e) => (e.currentTarget.style.background = 'transparent')}
                >
                  <td style={{ padding: '8px 4px', color: '#999' }}>{s.rank}</td>
                  <td style={{ padding: '8px 4px', fontWeight: 500 }}>{s.suburb}</td>
                  <td style={{ padding: '8px 4px', textAlign: 'right' }}>${s.current_price_000s}k</td>
                  <td style={{ padding: '8px 4px', textAlign: 'right' }}>{s.yield_pct}%</td>
                  <td style={{ padding: '8px 4px', textAlign: 'right', color: s.growth_lag_pct < 0 ? '#c0392b' : '#27ae60' }}>
                    {s.growth_lag_pct > 0 ? '+' : ''}{s.growth_lag_pct}%
                  </td>
                  <td style={{ padding: '8px 4px', textAlign: 'right', color: s.trend_r_squared < 0.2 ? '#c0392b' : '#666' }}>
                    {s.trend_r_squared}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}

        <p style={{ fontSize: '11px', color: '#999', marginTop: '10px' }}>
          Click a suburb to view it on the map. Trend Fit below ~0.2 (shown in red) means the
          growth figure is based on a noisy, low-confidence trend — treat with extra caution.
        </p>
      </div>
    </div>
  );
}

export default UndervaluedSuburbsModal;