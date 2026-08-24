import { useState, useEffect } from 'react';

const API_URL = import.meta.env.VITE_API_URL;

function DensityBar({ low, medium, high }) {
  const total = low + medium + high;
  if (total === 0) return null;

  const lowPct = (low / total) * 100;
  const medPct = (medium / total) * 100;
  const highPct = (high / total) * 100;

  return (
    <div style={{ margin: '12px 0' }}>
      <div
        style={{
          display: 'flex',
          height: '18px',
          borderRadius: '4px',
          overflow: 'hidden',
          border: '1px solid #ddd',
        }}
      >
        {low > 0 && <div style={{ width: `${lowPct}%`, background: '#91cf60' }} title={`Low density: ${low}`} />}
        {medium > 0 && <div style={{ width: `${medPct}%`, background: '#fee08b' }} title={`Medium density: ${medium}`} />}
        {high > 0 && <div style={{ width: `${highPct}%`, background: '#fc8d59' }} title={`High density: ${high}`} />}
      </div>
      <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '11px', color: '#666', marginTop: '4px' }}>
        <span>🟢 Low: {low}</span>
        <span>🟡 Medium: {medium}</span>
        <span>🟠 High: {high}</span>
      </div>
    </div>
  );
}

function DevelopmentApprovalsModal({ suburbName, onClose }) {
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    setData(null);
    setError(null);
    fetch(`${API_URL}/suburbs/${encodeURIComponent(suburbName)}/development-approvals`)
      .then((res) => {
        if (!res.ok) throw new Error(`No approvals data available for ${suburbName}`);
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
          width: 480,
          maxWidth: '90vw',
          boxShadow: '0 4px 20px rgba(0,0,0,0.4)',
        }}
        onClick={(e) => e.stopPropagation()}
      >
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <h2 style={{ margin: 0, fontSize: '18px' }}>{suburbName} — Development Approvals</h2>
          <button onClick={onClose} style={{ border: 'none', background: 'none', fontSize: '20px', cursor: 'pointer' }}>
            ×
          </button>
        </div>

        {error && <p style={{ color: 'red' }}>{error}</p>}

        {data && !data.has_data && (
          <p style={{ color: '#666', fontSize: '13px', marginTop: '12px' }}>
            No development approvals data is available for this suburb. This is a known gap for
            Central Coast suburbs, where the source data (NSW Planning Portal) does not cover the
            same area as the ABS Greater Sydney boundary used elsewhere in this app.
          </p>
        )}

        {data && data.has_data && (
          <>
            <p style={{ color: '#666', fontSize: '13px', marginTop: '12px' }}>
              Dwellings approved (12 months to {data.data_window_end}): <strong>{data.total_dwellings_approved_12mo}</strong>
              <br />
              Rate: <strong>{data.dwellings_per_1000_pop}</strong> per 1,000 residents &nbsp;|&nbsp;
              <strong>{data.approval_ratio_vs_sydney}x</strong> Sydney average
            </p>

            <DensityBar
              low={data.low_density_count}
              medium={data.medium_density_count}
              high={data.high_density_count}
            />

            <p style={{ fontSize: '11px', color: '#999', marginTop: '12px', lineHeight: 1.5 }}>
              This is a growth signal, not a livability score — it is not included in the City
              Soul Score. High approval activity can mean future amenity and transport investment,
              or near-term construction disruption; a single large project can also dominate a
              suburb's 12-month figure, so a high ratio reflects recent approval activity, not
              necessarily an ongoing trend.
            </p>
          </>
        )}
      </div>
    </div>
  );
}

export default DevelopmentApprovalsModal;