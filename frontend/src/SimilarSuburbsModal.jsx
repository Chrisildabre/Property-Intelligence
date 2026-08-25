import { useState, useEffect } from 'react';

const API_URL = import.meta.env.VITE_API_URL;

function SimilarSuburbsModal({ suburbName, onClose, onSelectSuburb }) {
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    setData(null);
    setError(null);
    fetch(`${API_URL}/suburbs/${encodeURIComponent(suburbName)}/similar-suburbs`)
      .then((res) => {
        if (!res.ok) throw new Error(`No similar suburbs available for ${suburbName}`);
        return res.json();
      })
      .then(setData)
      .catch((err) => setError(err.message));
  }, [suburbName]);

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
          width: 420,
          maxWidth: '90vw',
          boxShadow: '0 4px 20px rgba(0,0,0,0.4)',
        }}
        onClick={(e) => e.stopPropagation()}
      >
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <h2 style={{ margin: 0, fontSize: '18px' }}>Suburbs Similar to {suburbName}</h2>
          <button onClick={onClose} style={{ border: 'none', background: 'none', fontSize: '20px', cursor: 'pointer' }}>
            ×
          </button>
        </div>

        {error && <p style={{ color: 'red' }}>{error}</p>}

        {data && !data.has_data && (
          <p style={{ color: '#666', fontSize: '13px', marginTop: '12px' }}>
            No similarity data is available for this suburb.
          </p>
        )}

        {data && data.has_data && (
          <>
            <p style={{ color: '#666', fontSize: '12px', marginTop: '12px', lineHeight: 1.5 }}>
              Matched by finding suburbs with a similar rent and commute time first, then ranking
              those by how close their safety, amenities, green space, and transit scores are.
              Still a statistical match, not a guarantee of similar character — two suburbs can
              share a profile for different underlying reasons.
            </p>

            <ul style={{ listStyle: 'none', margin: '12px 0 0', padding: 0 }}>
              {data.similar_suburbs.map((s) => (
                <li
                  key={s.suburb}
                  onClick={() => onSelectSuburb(s.suburb)}
                  style={{
                    padding: '10px 8px',
                    borderBottom: '1px solid #eee',
                    cursor: 'pointer',
                  }}
                  onMouseEnter={(e) => (e.currentTarget.style.background = '#f5f5f5')}
                  onMouseLeave={(e) => (e.currentTarget.style.background = 'transparent')}
                >
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <span>
                      <strong>#{s.rank}</strong> &nbsp; {s.suburb}
                    </span>
                    <span style={{ fontSize: '11px', color: '#999' }}>distance: {s.distance}</span>
                  </div>
                  <div style={{ fontSize: '11px', color: '#888', marginTop: '2px' }}>
                    Rent: {s.rent_diff_pct > 0 ? '+' : ''}{s.rent_diff_pct}% &nbsp;|&nbsp;
                    Commute: {s.commute_diff_min > 0 ? '+' : ''}{s.commute_diff_min} min
                  </div>
                </li>
              ))}
            </ul>

            <p style={{ fontSize: '11px', color: '#999', marginTop: '10px' }}>
              Click a suburb to view it on the map. Rent/commute shown relative to {suburbName}.
            </p>
          </>
        )}
      </div>
    </div>
  );
}

export default SimilarSuburbsModal;