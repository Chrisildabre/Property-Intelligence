import { useState, useEffect } from 'react';
import CrimeForecastChart from './CrimeForecastChart';

const API_URL = import.meta.env.VITE_API_URL;

function CrimeForecastModal({ suburbName, onClose }) {
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    setData(null);
    setError(null);
    fetch(`${API_URL}/suburbs/${encodeURIComponent(suburbName)}/crime-forecast`)
      .then((res) => {
        if (!res.ok) throw new Error(`No forecast available for ${suburbName}`);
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
          <h2 style={{ margin: 0 }}>{suburbName} — Crime Trend & Forecast</h2>
          <button onClick={onClose} style={{ border: 'none', background: 'none', fontSize: '20px', cursor: 'pointer' }}>
            ×
          </button>
        </div>

        {error && <p style={{ color: 'red' }}>{error}</p>}

        {data && (
          <>
            <p style={{ color: '#666', fontSize: '13px' }}>
              Current annual total: <strong>{data.current_annual_total}</strong> &nbsp;|&nbsp;
              Change over last 3 years: <strong>{data.change_3yr_pct}%</strong> &nbsp;|&nbsp;
              Recent trend: <strong>{data.trend_direction}</strong>
            </p>
            <CrimeForecastChart history={data.history} projection={data.projection} />
            <p style={{ fontSize: '11px', color: '#999', marginTop: '8px' }}>
              Solid line: actual recorded data. Dashed line: 5-year projection based on
              recent trend (damped). Shaded band: uncertainty range — wider further into
              the future, reflecting genuine forecasting uncertainty.
            </p>
          </>
        )}
      </div>
    </div>
  );
}

export default CrimeForecastModal;