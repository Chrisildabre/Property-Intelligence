const CATEGORY_LABELS = {
  schools: 'Schools',
  hospitals: 'Hospitals',
  fire_stations: 'Fire Stations',
  police_stations: 'Police Stations',
  libraries: 'Libraries',
};

function POIToggle({ poiData, visibleCategories, onToggle }) {
  if (!poiData) return null;

  const availableCategories = Object.keys(CATEGORY_LABELS).filter(
    (cat) => poiData[cat] && poiData[cat].length > 0
  );

  if (availableCategories.length === 0) return null;

  return (
    <div
      style={{
        position: 'absolute',
        top: 10,
        left: 300,
        zIndex: 1000,
        background: 'white',
        borderRadius: '8px',
        padding: '10px 14px',
        boxShadow: '0 2px 10px rgba(0,0,0,0.3)',
        fontSize: '13px',
      }}
    >
      <div style={{ fontWeight: 'bold', marginBottom: '6px' }}>Show nearby:</div>
      {availableCategories.map((cat) => (
        <label key={cat} style={{ display: 'block', marginBottom: '4px', cursor: 'pointer' }}>
          <input
            type="checkbox"
            checked={visibleCategories[cat] || false}
            onChange={() => onToggle(cat)}
            style={{ marginRight: '6px' }}
          />
          {CATEGORY_LABELS[cat]} ({poiData[cat].length})
        </label>
      ))}
    </div>
  );
}

export default POIToggle;
