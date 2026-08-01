import { getScoreColor, scoreToBarWidth } from './scoreUtils';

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

export default ScoreBar;