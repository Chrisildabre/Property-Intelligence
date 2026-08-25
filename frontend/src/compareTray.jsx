// import ScoreBar from './ScoreBar';
// import { getScoreColor } from './scoreUtils';

// function SuburbCard({ suburb, displayScore, isPreview, onAdd, onRemove, onShowCrimeForecast }) {
//   return (
//     <div
//       style={{
//         width: 220,
//         flexShrink: 0,
//         border: isPreview ? '2px dashed #999' : '1px solid #ddd',
//         borderRadius: '8px',
//         padding: '12px',
//       }}
//     >
//       <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
//         <h3 style={{ margin: 0, fontSize: '15px' }}>{suburb.suburb}</h3>
//         {!isPreview && (
//           <button
//             onClick={() => onRemove(suburb.suburb)}
//             style={{ border: 'none', background: 'none', fontSize: '16px', cursor: 'pointer' }}
//           >
//             ×
//           </button>
//         )}
//       </div>

//       <p style={{ margin: '4px 0 8px', color: '#666', fontSize: '12px' }}>
//         Pop: {suburb.population_2025.toLocaleString()}
//       </p>

//       {suburb.commute_minutes != null ? (
//         <p style={{ margin: '4px 0 8px', color: '#666', fontSize: '12px' }}>
//           🚉 {suburb.commute_minutes.toFixed(0)} min to CBD (via {suburb.nearest_station})
//         </p>
//       ) : (
//         <p style={{ margin: '4px 0 8px', color: '#999', fontSize: '12px', fontStyle: 'italic' }}>
//           No direct train route to CBD
//         </p>
//       )}

//       <div
//         style={{
//           textAlign: 'center',
//           padding: '8px',
//           borderRadius: '6px',
//           background: getScoreColor(displayScore),
//           margin: '8px 0',
//         }}
//       >
//         <div style={{ fontSize: '11px' }}>City Soul Score</div>
//         <div style={{ fontSize: '22px', fontWeight: 'bold' }}>{displayScore.toFixed(2)}x</div>
//       </div>

//       <ScoreBar label="Safety" score={suburb.safety_score} />
//       <ScoreBar label="Amenities" score={suburb.amenity_score} />
//       <ScoreBar label="Green Space" score={suburb.green_space_score} />
//       <ScoreBar label="Transit" score={suburb.transit_score} />

//       {isPreview && (
//         <button
//           onClick={() => onAdd(suburb)}
//           style={{ width: '100%', marginTop: '8px', padding: '8px', cursor: 'pointer' }}
//         >
//           + Add to Compare
//         </button>
//       )}

//       <button
//         onClick={() => onShowCrimeForecast(suburb.suburb)}
//         style={{ width: '100%', marginTop: '8px', padding: '6px', cursor: 'pointer', fontSize: '12px' }}
//       >
//         📈 View Crime Forecast
//       </button>
//     </div>
//   );
// }

// function CompareTray({ compareList, previewSuburb, previewScore, onAdd, onRemove, onClearAll, onClosePreview, onShowCrimeForecast }) {
//   const previewIsAlreadyAdded =
//     previewSuburb && compareList.some((s) => s.suburb === previewSuburb.suburb);

//   const showPreviewCard = previewSuburb && !previewIsAlreadyAdded;

//   if (compareList.length === 0 && !showPreviewCard) return null;

//   return (
//     <div
//       style={{
//         position: 'absolute',
//         top: 10,
//         right: 10,
//         zIndex: 1000,
//         background: 'white',
//         borderRadius: '8px',
//         padding: '16px',
//         boxShadow: '0 2px 10px rgba(0,0,0,0.3)',
//         display: 'flex',
//         gap: '16px',
//         maxWidth: '90vw',
//         maxHeight: '85vh',
//         overflowX: 'auto',
//         overflowY: 'auto',
//       }}
//     >
//       {compareList.map((suburb) => (
//         <SuburbCard
//           key={suburb.suburb}
//           suburb={suburb}
//           displayScore={suburb.city_soul_score}
//           isPreview={false}
//           onRemove={onRemove}
//           onShowCrimeForecast={onShowCrimeForecast}
//         />
//       ))}

//       {showPreviewCard && (
//         <SuburbCard
//           suburb={previewSuburb}
//           displayScore={previewScore ?? previewSuburb.city_soul_score}
//           isPreview={true}
//           onAdd={onAdd}
//           onShowCrimeForecast={onShowCrimeForecast}
//         />
//       )}

//       {compareList.length > 0 && (
//         <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
//           <button onClick={onClearAll} style={{ padding: '6px 10px', cursor: 'pointer' }}>
//             Clear all
//           </button>
//           {showPreviewCard && (
//             <button onClick={onClosePreview} style={{ padding: '6px 10px', cursor: 'pointer' }}>
//               Close preview
//             </button>
//           )}
//         </div>
//       )}
//     </div>
//   );
// }

// export default CompareTray;


// import ScoreBar from './ScoreBar';
// import { getScoreColor } from './scoreUtils';

// function SuburbCard({ suburb, displayScore, isPreview, onAdd, onRemove, onShowCrimeForecast, onShowDevelopmentApprovals, onShowRentForecast, onShowSimilarSuburbs }) {
//   return (
//     <div
//       style={{
//         width: 220,
//         flexShrink: 0,
//         border: isPreview ? '2px dashed #999' : '1px solid #ddd',
//         borderRadius: '8px',
//         padding: '12px',
//       }}
//     >
//       <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
//         <h3 style={{ margin: 0, fontSize: '15px' }}>{suburb.suburb}</h3>
//         {!isPreview && (
//           <button
//             onClick={() => onRemove(suburb.suburb)}
//             style={{ border: 'none', background: 'none', fontSize: '16px', cursor: 'pointer' }}
//           >
//             ×
//           </button>
//         )}
//       </div>

//       <p style={{ margin: '4px 0 8px', color: '#666', fontSize: '12px' }}>
//         Pop: {suburb.population_2025.toLocaleString()}
//       </p>

//       {suburb.commute_minutes != null ? (
//         <p style={{ margin: '4px 0 8px', color: '#666', fontSize: '12px' }}>
//           🚉 {suburb.commute_minutes.toFixed(0)} min to CBD (via {suburb.nearest_station})
//         </p>
//       ) : (
//         <p style={{ margin: '4px 0 8px', color: '#999', fontSize: '12px', fontStyle: 'italic' }}>
//           No direct train route to CBD
//         </p>
//       )}

//       <div
//         style={{
//           textAlign: 'center',
//           padding: '8px',
//           borderRadius: '6px',
//           background: getScoreColor(displayScore),
//           margin: '8px 0',
//         }}
//       >
//         <div style={{ fontSize: '11px' }}>City Soul Score</div>
//         <div style={{ fontSize: '22px', fontWeight: 'bold' }}>{displayScore.toFixed(2)}x</div>
//       </div>

//       <ScoreBar label="Safety" score={suburb.safety_score} />
//       <ScoreBar label="Amenities" score={suburb.amenity_score} />
//       <ScoreBar label="Green Space" score={suburb.green_space_score} />
//       <ScoreBar label="Transit" score={suburb.transit_score} />

//       {isPreview && (
//         <button
//           onClick={() => onAdd(suburb)}
//           style={{ width: '100%', marginTop: '8px', padding: '8px', cursor: 'pointer' }}
//         >
//           + Add to Compare
//         </button>
//       )}

//       <button
//         onClick={() => onShowCrimeForecast(suburb.suburb)}
//         style={{ width: '100%', marginTop: '8px', padding: '6px', cursor: 'pointer', fontSize: '12px' }}
//       >
//         📈 View Crime Forecast
//       </button>

//       <button
//         onClick={() => onShowDevelopmentApprovals(suburb.suburb)}
//         style={{ width: '100%', marginTop: '6px', padding: '6px', cursor: 'pointer', fontSize: '12px' }}
//       >
//         🏗️ View Development Approvals
//       </button>

//       <button
//         onClick={() => onShowRentForecast(suburb.suburb)}
//         style={{ width: '100%', marginTop: '6px', padding: '6px', cursor: 'pointer', fontSize: '12px' }}
//       >
//         🏠 View Rent Forecast
//       </button>

//       <button
//         onClick={() => onShowSimilarSuburbs(suburb.suburb)}
//         style={{ width: '100%', marginTop: '6px', padding: '6px', cursor: 'pointer', fontSize: '12px' }}
//       >
//         🔗 Similar Suburbs
//       </button>
//     </div>
//   );
// }

// function CompareTray({
//   compareList,
//   previewSuburb,
//   previewScore,
//   onAdd,
//   onRemove,
//   onClearAll,
//   onClosePreview,
//   onShowCrimeForecast,
//   onShowDevelopmentApprovals,
//   onShowRentForecast,
//   onShowSimilarSuburbs,
// }) {
//   const previewIsAlreadyAdded =
//     previewSuburb && compareList.some((s) => s.suburb === previewSuburb.suburb);

//   const showPreviewCard = previewSuburb && !previewIsAlreadyAdded;

//   if (compareList.length === 0 && !showPreviewCard) return null;

//   return (
//     <div
//       style={{
//         position: 'absolute',
//         top: 10,
//         right: 10,
//         zIndex: 1000,
//         background: 'white',
//         borderRadius: '8px',
//         padding: '16px',
//         boxShadow: '0 2px 10px rgba(0,0,0,0.3)',
//         display: 'flex',
//         gap: '16px',
//         maxWidth: '90vw',
//         maxHeight: '85vh',
//         overflowX: 'auto',
//         overflowY: 'auto',
//       }}
//     >
//       {compareList.map((suburb) => (
//         <SuburbCard
//           key={suburb.suburb}
//           suburb={suburb}
//           displayScore={suburb.city_soul_score}
//           isPreview={false}
//           onRemove={onRemove}
//           onShowCrimeForecast={onShowCrimeForecast}
//           onShowDevelopmentApprovals={onShowDevelopmentApprovals}
//           onShowRentForecast={onShowRentForecast}
//           onShowSimilarSuburbs={onShowSimilarSuburbs}
//         />
//       ))}

//       {showPreviewCard && (
//         <SuburbCard
//           suburb={previewSuburb}
//           displayScore={previewScore ?? previewSuburb.city_soul_score}
//           isPreview={true}
//           onAdd={onAdd}
//           onShowCrimeForecast={onShowCrimeForecast}
//           onShowDevelopmentApprovals={onShowDevelopmentApprovals}
//           onShowRentForecast={onShowRentForecast}
//           onShowSimilarSuburbs={onShowSimilarSuburbs}
//         />
//       )}

//       {compareList.length > 0 && (
//         <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
//           <button onClick={onClearAll} style={{ padding: '6px 10px', cursor: 'pointer' }}>
//             Clear all
//           </button>
//           {showPreviewCard && (
//             <button onClick={onClosePreview} style={{ padding: '6px 10px', cursor: 'pointer' }}>
//               Close preview
//             </button>
//           )}
//         </div>
//       )}
//     </div>
//   );
// }

// export default CompareTray;



import ScoreBar from './ScoreBar';
import { getScoreColor } from './scoreUtils';

function SuburbCard({ suburb, displayScore, isPreview, onAdd, onRemove, onShowCrimeForecast, onShowDevelopmentApprovals, onShowRentForecast, onShowSimilarSuburbs }) {
  return (
    <div
      style={{
        width: 220,
        flexShrink: 0,
        border: isPreview ? '2px dashed #999' : '1px solid #ddd',
        borderRadius: '8px',
        padding: '12px',
      }}
    >
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h3 style={{ margin: 0, fontSize: '15px' }}>{suburb.suburb}</h3>
        {!isPreview && (
          <button
            onClick={() => onRemove(suburb.suburb)}
            style={{ border: 'none', background: 'none', fontSize: '16px', cursor: 'pointer' }}
          >
            ×
          </button>
        )}
      </div>

      <p style={{ margin: '4px 0 8px', color: '#666', fontSize: '12px' }}>
        Pop: {suburb.population_2025.toLocaleString()}
      </p>

      {suburb.commute_minutes != null ? (
        <p style={{ margin: '4px 0 8px', color: '#666', fontSize: '12px' }}>
          🚉 {suburb.commute_minutes.toFixed(0)} min to CBD (via {suburb.nearest_station})
        </p>
      ) : (
        <p style={{ margin: '4px 0 8px', color: '#999', fontSize: '12px', fontStyle: 'italic' }}>
          No direct train route to CBD
        </p>
      )}

      <div
        style={{
          textAlign: 'center',
          padding: '8px',
          borderRadius: '6px',
          background: getScoreColor(displayScore),
          margin: '8px 0',
        }}
      >
        <div style={{ fontSize: '11px' }}>City Soul Score</div>
        <div style={{ fontSize: '22px', fontWeight: 'bold' }}>{displayScore.toFixed(2)}x</div>
      </div>

      <ScoreBar label="Safety" score={suburb.safety_score} />
      <ScoreBar label="Amenities" score={suburb.amenity_score} />
      <ScoreBar label="Green Space" score={suburb.green_space_score} />
      <ScoreBar label="Transit" score={suburb.transit_score} />

      {isPreview && (
        <button
          onClick={() => onAdd(suburb)}
          style={{ width: '100%', marginTop: '8px', padding: '8px', cursor: 'pointer' }}
        >
          + Add to Compare
        </button>
      )}

      <button
        onClick={() => onShowCrimeForecast(suburb.suburb)}
        style={{ width: '100%', marginTop: '8px', padding: '6px', cursor: 'pointer', fontSize: '12px' }}
      >
        📈 View Crime Forecast
      </button>

      <button
        onClick={() => onShowDevelopmentApprovals(suburb.suburb)}
        style={{ width: '100%', marginTop: '6px', padding: '6px', cursor: 'pointer', fontSize: '12px' }}
      >
        🏗️ View Development Approvals
      </button>

      <button
        onClick={() => onShowRentForecast(suburb.suburb)}
        style={{ width: '100%', marginTop: '6px', padding: '6px', cursor: 'pointer', fontSize: '12px' }}
      >
        🏠 View Rent Forecast
      </button>

      <button
        onClick={() => onShowSimilarSuburbs(suburb.suburb)}
        style={{ width: '100%', marginTop: '6px', padding: '6px', cursor: 'pointer', fontSize: '12px' }}
      >
        🔗 Similar Suburbs
      </button>
    </div>
  );
}

function CompareTray({
  compareList,
  previewSuburb,
  previewScore,
  onAdd,
  onRemove,
  onClearAll,
  onClosePreview,
  onShowCrimeForecast,
  onShowDevelopmentApprovals,
  onShowRentForecast,
  onShowSimilarSuburbs,
}) {
  const previewIsAlreadyAdded =
    previewSuburb && compareList.some((s) => s.suburb === previewSuburb.suburb);

  const showPreviewCard = previewSuburb && !previewIsAlreadyAdded;

  if (compareList.length === 0 && !showPreviewCard) return null;

  return (
    <div
      style={{
        position: 'absolute',
        top: 10,
        right: 10,
        zIndex: 1000,
        background: 'white',
        borderRadius: '8px',
        padding: '16px',
        boxShadow: '0 2px 10px rgba(0,0,0,0.3)',
        display: 'flex',
        gap: '16px',
        maxWidth: '90vw',
        maxHeight: '85vh',
        overflowX: 'auto',
        overflowY: 'auto',
      }}
    >
      {compareList.map((suburb) => (
        <SuburbCard
          key={suburb.suburb}
          suburb={suburb}
          displayScore={suburb.city_soul_score}
          isPreview={false}
          onRemove={onRemove}
          onShowCrimeForecast={onShowCrimeForecast}
          onShowDevelopmentApprovals={onShowDevelopmentApprovals}
          onShowRentForecast={onShowRentForecast}
          onShowSimilarSuburbs={onShowSimilarSuburbs}
        />
      ))}

      {showPreviewCard && (
        <SuburbCard
          suburb={previewSuburb}
          displayScore={previewScore ?? previewSuburb.city_soul_score}
          isPreview={true}
          onAdd={onAdd}
          onShowCrimeForecast={onShowCrimeForecast}
          onShowDevelopmentApprovals={onShowDevelopmentApprovals}
          onShowRentForecast={onShowRentForecast}
          onShowSimilarSuburbs={onShowSimilarSuburbs}
        />
      )}

      {compareList.length > 0 && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
          <button onClick={onClearAll} style={{ padding: '6px 10px', cursor: 'pointer' }}>
            Clear all
          </button>
          {showPreviewCard && (
            <button onClick={onClosePreview} style={{ padding: '6px 10px', cursor: 'pointer' }}>
              Close preview
            </button>
          )}
        </div>
      )}
    </div>
  );
}

export default CompareTray;