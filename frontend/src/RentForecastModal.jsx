import { useState, useEffect } from 'react';
import CrimeForecastChart from './CrimeForecastChart';

const API_URL = import.meta.env.VITE_API_URL;

function RentForecastModal({ suburbName, onClose }) {
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    setData(null);
    setError(null);
    fetch(`${API_URL}/suburbs/${encodeURIComponent(suburbName)}/rent-forecast`)
      .then((res) => {
        if (!res.ok) throw new Error(`No rent forecast available for ${suburbName}`);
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
          width: 600,
          maxWidth: '90vw',
          boxShadow: '0 4px 20px rgba(0,0,0,0.4)',
        }}
        onClick={(e) => e.stopPropagation()}
      >
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <h2 style={{ margin: 0 }}>{suburbName} — Rent Trend & Forecast</h2>
          <button onClick={onClose} style={{ border: 'none', background: 'none', fontSize: '20px', cursor: 'pointer' }}>
            ×
          </button>
        </div>

        {error && <p style={{ color: 'red' }}>{error}</p>}

        {data && !data.has_data && (
          <p style={{ color: '#666', fontSize: '13px', marginTop: '12px' }}>
            No rent forecast is available for this suburb. This is a known gap in the underlying
            rental bond data — mainly affects Central Coast suburbs and a small number of Blue
            Mountains / outer fringe suburbs not tracked as separate postcode markets in this
            dataset.
          </p>
        )}

        {data && data.has_data && (
          <>
            <p style={{ color: '#666', fontSize: '13px' }}>
              Current median weekly rent: <strong>${data.current_rent}</strong> &nbsp;|&nbsp;
              Projected in 2 years: <strong>${data.projected_rent_2yr}</strong> ({data.projected_change_pct > 0 ? '+' : ''}{data.projected_change_pct}%) &nbsp;|&nbsp;
              Trend: <strong>{data.trend_direction}</strong>
            </p>
            <CrimeForecastChart history={data.history} projection={data.projection} />
            <p style={{ fontSize: '11px', color: '#999', marginTop: '8px' }}>
              Solid line: actual quarterly rent (population-weighted across postcodes where a
              suburb spans more than one). Dashed line: 2-year projection based on recent trend
              (damped). Shaded band: uncertainty range, widened for suburbs with fewer recorded
              rental bonds. Forecast horizon is capped at 2 years — the available rent history
              (since 2017) isn't long enough to support a reliable longer-range projection. This
              is a growth/affordability signal, not a livability score, and is not included in
              the City Soul Score.
            </p>
          </>
        )}
      </div>
    </div>
  );
}

export default RentForecastModal;