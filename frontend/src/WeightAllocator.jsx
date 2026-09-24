// import { useState } from 'react';

// const CATEGORIES = [
//   { key: 'safety', label: 'Safety' },
//   { key: 'amenity', label: 'Amenities' },
//   { key: 'green_space', label: 'Green Space' },
//   { key: 'transit', label: 'Transit' },
// ];

// const DEFAULT_WEIGHTS = { safety: 25, amenity: 25, green_space: 25, transit: 25 };

// function redistribute(weights, changedKey, newValue) {
//   newValue = Math.max(0, Math.min(100, newValue));
//   const remaining = 100 - newValue;

//   const otherKeys = CATEGORIES.map((c) => c.key).filter((k) => k !== changedKey);
//   const sumOfOthers = otherKeys.reduce((sum, k) => sum + weights[k], 0);

//   const updated = { ...weights, [changedKey]: newValue };

//   if (sumOfOthers === 0) {
//     // If the others were all at 0, split the remaining budget evenly
//     otherKeys.forEach((k) => {
//       updated[k] = remaining / otherKeys.length;
//     });
//   } else {
//     otherKeys.forEach((k) => {
//       updated[k] = (weights[k] / sumOfOthers) * remaining;
//     });
//   }

//   return updated;
// }

// function WeightAllocator({ onApply }) {
//   const [weights, setWeights] = useState(DEFAULT_WEIGHTS);

//   const handleSliderChange = (key, value) => {
//     setWeights((prev) => redistribute(prev, key, Number(value)));
//   };

//   const handleReset = () => setWeights(DEFAULT_WEIGHTS);

//   return (
//     <div
//       style={{
//         position: 'absolute',
//         bottom: 10,
//         left: 10,
//         zIndex: 1000,
//         width: 300,
//         background: 'white',
//         borderRadius: '8px',
//         padding: '16px',
//         boxShadow: '0 2px 10px rgba(0,0,0,0.3)',
//       }}
//     >
//       <h3 style={{ margin: '0 0 12px', fontSize: '15px' }}>What matters to you?</h3>

//       {CATEGORIES.map(({ key, label }) => (
//         <div key={key} style={{ marginBottom: '10px' }}>
//           <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '13px' }}>
//             <span>{label}</span>
//             <span>{Math.round(weights[key])}</span>
//           </div>
//           <input
//             type="range"
//             min="0"
//             max="100"
//             value={weights[key]}
//             onChange={(e) => handleSliderChange(key, e.target.value)}
//             style={{ width: '100%' }}
//           />
//         </div>
//       ))}

//       <div style={{ display: 'flex', gap: '8px', marginTop: '10px' }}>
//         <button onClick={() => onApply(weights)} style={{ flex: 1, padding: '8px', cursor: 'pointer' }}>
//           Apply
//         </button>
//         <button onClick={handleReset} style={{ padding: '8px', cursor: 'pointer' }}>
//           Reset
//         </button>
//       </div>
//     </div>
//   );
// }

// export default WeightAllocator;


import { useState } from 'react';

const CATEGORIES = [
  { key: 'safety', label: 'Safety' },
  { key: 'amenity', label: 'Amenities' },
  { key: 'green_space', label: 'Green Space' },
  { key: 'transit', label: 'Transit' },
];

const DEFAULT_WEIGHTS = { safety: 25, amenity: 25, green_space: 25, transit: 25 };

function redistribute(weights, changedKey, newValue) {
  newValue = Math.max(0, Math.min(100, newValue));
  const remaining = 100 - newValue;

  const otherKeys = CATEGORIES.map((c) => c.key).filter((k) => k !== changedKey);
  const sumOfOthers = otherKeys.reduce((sum, k) => sum + weights[k], 0);

  const updated = { ...weights, [changedKey]: newValue };

  if (sumOfOthers === 0) {
    // If the others were all at 0, split the remaining budget evenly
    otherKeys.forEach((k) => {
      updated[k] = remaining / otherKeys.length;
    });
  } else {
    otherKeys.forEach((k) => {
      updated[k] = (weights[k] / sumOfOthers) * remaining;
    });
  }

  return updated;
}

function WeightAllocator({ onApply }) {
  const [weights, setWeights] = useState(DEFAULT_WEIGHTS);

  const handleSliderChange = (key, value) => {
    setWeights((prev) => redistribute(prev, key, Number(value)));
  };

  const handleReset = () => setWeights(DEFAULT_WEIGHTS);

  return (
    <div
      style={{
        width: '100%',
        background: 'white',
        borderRadius: '8px',
        border: '1px solid #e5e4e7',
        padding: '16px',
        boxSizing: 'border-box',
      }}
    >
      <h3 style={{ margin: '0 0 12px', fontSize: '15px' }}>What matters to you?</h3>

      {CATEGORIES.map(({ key, label }) => (
        <div key={key} style={{ marginBottom: '10px' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '13px' }}>
            <span>{label}</span>
            <span>{Math.round(weights[key])}</span>
          </div>
          <input
            type="range"
            min="0"
            max="100"
            value={weights[key]}
            onChange={(e) => handleSliderChange(key, e.target.value)}
            style={{ width: '100%' }}
          />
        </div>
      ))}

      <div style={{ display: 'flex', gap: '8px', marginTop: '10px' }}>
        <button onClick={() => onApply(weights)} style={{ flex: 1, padding: '8px', cursor: 'pointer' }}>
          Apply
        </button>
        <button onClick={handleReset} style={{ padding: '8px', cursor: 'pointer' }}>
          Reset
        </button>
      </div>
    </div>
  );
}

export default WeightAllocator;