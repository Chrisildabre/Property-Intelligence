// import { useState, useEffect, useRef } from 'react';
// import { MapContainer, TileLayer, CircleMarker, Popup, useMap } from 'react-leaflet';
// import 'leaflet/dist/leaflet.css';
// // import SuburbDetailPanel from './SuburbDetailPanel';
// import WeightAllocator from './WeightAllocator';
// // import ComparisonView from './ComparisonView';
// import CompareTray from './CompareTray';
// import POIToggle from './POIToggle';
// import { POI_CATEGORY_COLORS } from './scoreUtils';
// import CrimeForecastModal from './CrimeForecastModal';
// import DevelopmentApprovalsModal from './DevelopmentApprovalsModal';
// import RentForecastModal from './RentForecastModal';
// import SimilarSuburbsModal from './SimilarSuburbsModal';
// import UndervaluedSuburbsModal from './UndervaluedSuburbsModal';

// const API_URL = import.meta.env.VITE_API_URL;

// function getScoreColor(score) {
//   if (score < 0.7) return '#d73027';
//   if (score < 0.9) return '#fc8d59';
//   if (score < 1.1) return '#fee08b';
//   if (score < 1.4) return '#91cf60';
//   return '#1a9850';
// }

// // Lives inside the map: flies to the selected suburb, then opens its
// // popup once the animation finishes, so it's clear which dot is which.
// function FlyToSuburb({ selectedSuburb, markerRefs }) {
//   const map = useMap();

//   useEffect(() => {
//     if (!selectedSuburb) return;

//     map.flyTo([selectedSuburb.centroid_lat, selectedSuburb.centroid_lon], 14, {
//       duration: 1.2,
//     });

//     const openPopupWhenReady = () => {
//       const marker = markerRefs.current[selectedSuburb.suburb];
//       if (marker) marker.openPopup();
//       map.off('moveend', openPopupWhenReady);
//     };
//     map.on('moveend', openPopupWhenReady);

//     return () => map.off('moveend', openPopupWhenReady);
//   }, [selectedSuburb, map, markerRefs]);

//   return null;
// }

// function App() {
//   const [suburbs, setSuburbs] = useState([]);
//   const [loading, setLoading] = useState(true);
//   const [error, setError] = useState(null);
//   const [searchQuery, setSearchQuery] = useState('');
//   const [selectedSuburb, setSelectedSuburb] = useState(null);
//   const [compareList, setCompareList] = useState([]);
//   const markerRefs = useRef({}); // { suburbName: leafletMarkerInstance }
//   const [customScores, setCustomScores] = useState(null); // { suburbName: recomputedScore } or null = using defaults
//   const [poiData, setPoiData] = useState(null);
//   const [visibleCategories, setVisibleCategories] = useState({});
//   const [crimeForecastSuburb, setCrimeForecastSuburb] = useState(null);
//   const [developmentApprovalsSuburb, setDevelopmentApprovalsSuburb] = useState(null);
//   const [rentForecastSuburb, setRentForecastSuburb] = useState(null);
//   const [similarSuburbsSuburb, setSimilarSuburbsSuburb] = useState(null);
//   const [showUndervaluedSuburbs, setShowUndervaluedSuburbs] = useState(false);

// const handleTogglePOICategory = (category) => {
//   setVisibleCategories((prev) => ({ ...prev, [category]: !prev[category] }));
// };

// useEffect(() => {
//   if (!selectedSuburb) {
//     setPoiData(null);
//     return;
//   }
//   fetch(`${API_URL}/suburbs/${encodeURIComponent(selectedSuburb.suburb)}`)
//     .then((res) => res.json())
//     .then((data) => setPoiData(data.points_of_interest))
//     .catch(() => setPoiData(null));
// }, [selectedSuburb]);

//   useEffect(() => {
//     fetch(`${API_URL}/suburbs`)
//       .then((res) => {
//         if (!res.ok) throw new Error(`API error: ${res.status}`);
//         return res.json();
//       })
//       .then((data) => {
//         setSuburbs(data);
//         setLoading(false);
//       })
//       .catch((err) => {
//         setError(err.message);
//         setLoading(false);
//       });
//   }, []);

//   if (loading) return <p style={{ padding: '2rem' }}>Loading suburbs...</p>;
//   if (error) return <p style={{ padding: '2rem', color: 'red' }}>Error: {error}</p>;

//   const sydneyCenter = [-33.87, 151.15];

//   const searchResults =
//     searchQuery.trim().length > 0
//       ? suburbs
//           .filter((s) => s.suburb.toLowerCase().includes(searchQuery.toLowerCase()))
//           .slice(0, 8)
//       : [];

//   const handleSelect = (suburb) => {
//     setSelectedSuburb(suburb);
//     setSearchQuery(suburb.suburb);
//   };

//   const handleSelectFromSimilar = (suburbName) => {
//     const suburbObj = suburbs.find((s) => s.suburb === suburbName);
//     if (suburbObj) {
//       handleSelect(suburbObj);
//     }
//     setSimilarSuburbsSuburb(null);
//   };

//   const handleSelectFromUndervalued = (suburbName) => {
//     const suburbObj = suburbs.find((s) => s.suburb === suburbName);
//     if (suburbObj) {
//       handleSelect(suburbObj);
//     }
//     setShowUndervaluedSuburbs(false);
//   };

//   const handleApplyWeights = (weights) => {
//   fetch(`${API_URL}/score/recompute`, {
//     method: 'POST',
//     headers: { 'Content-Type': 'application/json' },
//     body: JSON.stringify(weights),
//   })
//     .then((res) => {
//       if (!res.ok) throw new Error(`API error: ${res.status}`);
//       return res.json();
//     })
//     .then((data) => {
//       console.log('Recompute response:', data); // TEMP DEBUG
//       const scoreMap = {};
//       data.forEach((row) => {
//         scoreMap[row.suburb] = row.city_soul_score;
//       });
//       console.log('Score map built:', scoreMap); // TEMP DEBUG
//       setCustomScores(scoreMap);
//     })
//     .catch((err) => setError(err.message));
//   };

//   const handleAddToCompare = (suburb) => {
//   setCompareList((prev) => {
//     if (prev.some((s) => s.suburb === suburb.suburb)) return prev; // no duplicates
//     if (prev.length >= 3) return prev; // cap at 3
//     return [...prev, suburb];
//   });
// };

// const handleRemoveFromCompare = (suburbName) => {
//   setCompareList((prev) => prev.filter((s) => s.suburb !== suburbName));
// };

// const handleClearCompare = () => setCompareList([]);

//   return (
//     <div style={{ height: '100vh', width: '100vw', position: 'relative' }}>
//       <div style={{ position: 'absolute', top: 10, left: 10, zIndex: 1000, width: 280 }}>
//         <input
//           type="text"
//           placeholder="Search a suburb..."
//           value={searchQuery}
//           onChange={(e) => setSearchQuery(e.target.value)}
//           style={{
//             width: '100%',
//             padding: '8px 10px',
//             fontSize: '14px',
//             border: '1px solid #ccc',
//             borderRadius: '4px',
//             boxShadow: '0 1px 4px rgba(0,0,0,0.3)',
//           }}
//         />
//         <POIToggle poiData={poiData} visibleCategories={visibleCategories} onToggle={handleTogglePOICategory} />

//         <button
//           onClick={() => setShowUndervaluedSuburbs(true)}
//           style={{
//             width: '100%',
//             marginTop: '8px',
//             padding: '8px 10px',
//             fontSize: '13px',
//             cursor: 'pointer',
//             border: '1px solid #ccc',
//             borderRadius: '4px',
//             background: 'white',
//             boxShadow: '0 1px 4px rgba(0,0,0,0.3)',
//           }}
//         >
//           💰 Undervalued Suburbs
//         </button>

//         {searchResults.length > 0 && (
//           <ul
//             style={{
//               listStyle: 'none',
//               margin: 0,
//               padding: 0,
//               background: 'white',
//               border: '1px solid #ccc',
//               borderRadius: '4px',
//               marginTop: '4px',
//               boxShadow: '0 1px 4px rgba(0,0,0,0.3)',
//               maxHeight: '250px',
//               overflowY: 'auto',
//             }}
//           >
//             {searchResults.map((s) => (
//               <li
//                 key={s.suburb}
//                 onClick={() => handleSelect(s)}
//                 onMouseDown={(e) => e.preventDefault()}
//                 style={{ padding: '8px 10px', cursor: 'pointer', borderBottom: '1px solid #eee' }}
//               >
//                 {s.suburb} <span style={{ color: '#888' }}>({s.city_soul_score})</span>
//               </li>
//             ))}
//           </ul>
//         )}
//       </div>

//       <MapContainer center={sydneyCenter} zoom={10} style={{ height: '100%', width: '100%' }}>
//         <TileLayer
//           attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
//           url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
//         />
//         <FlyToSuburb selectedSuburb={selectedSuburb} markerRefs={markerRefs} />
//         {suburbs.map((suburb) => {
//           const isSelected = selectedSuburb?.suburb === suburb.suburb;
//           const effectiveScore = customScores ? customScores[suburb.suburb] : suburb.city_soul_score;
//           return (
//             <CircleMarker
//               // key={suburb.suburb}
//               key={`${suburb.suburb}-${effectiveScore}`}
//               ref={(el) => {
//                 if (el) markerRefs.current[suburb.suburb] = el;
//               }}
//               center={[suburb.centroid_lat, suburb.centroid_lon]}
//               radius={isSelected ? 13 : 7}
//               fillColor={getScoreColor(effectiveScore)}
//               fillOpacity={0.9}
//               color={isSelected ? '#0033cc' : '#333'}
//               weight={isSelected ? 3 : 1}
//             >
//               <Popup>
//                 <strong>{suburb.suburb}</strong>
//                 <br />
//                 City Soul Score: {effectiveScore.toFixed(2)}
//                 <br />
//                 Population: {suburb.population_2025.toLocaleString()}
//               </Popup>
//             </CircleMarker>
            
//           );
//         })}
//         {poiData &&
//   Object.entries(poiData).map(([category, points]) =>
//     visibleCategories[category]
//       ? points.map((point, i) => (
//           <CircleMarker
//             key={`${category}-${i}`}
//             center={[point.lat, point.lon]}
//             radius={6}
//             fillColor={POI_CATEGORY_COLORS[category]}
//             fillOpacity={0.9}
//             color="#fff"
//             weight={1}
//           >
//             <Popup>
//               <strong>{point.name}</strong>
//               <br />
//               {category.replace('_', ' ')}
//             </Popup>
//           </CircleMarker>
//         ))
//       : null
//   )}
//       </MapContainer>
//       <CompareTray
//   compareList={compareList}
//   previewSuburb={selectedSuburb}
//   previewScore={selectedSuburb && customScores ? customScores[selectedSuburb.suburb] : null}
//   onAdd={handleAddToCompare}
//   onRemove={handleRemoveFromCompare}
//   onClearAll={handleClearCompare}
//   onClosePreview={() => setSelectedSuburb(null)}
//   onShowCrimeForecast={setCrimeForecastSuburb}
//   onShowDevelopmentApprovals={setDevelopmentApprovalsSuburb}
//   onShowRentForecast={setRentForecastSuburb}
//   onShowSimilarSuburbs={setSimilarSuburbsSuburb}
// />
//   {crimeForecastSuburb && (
//   <CrimeForecastModal suburbName={crimeForecastSuburb} onClose={() => setCrimeForecastSuburb(null)} />
// )}
//   {developmentApprovalsSuburb && (
//   <DevelopmentApprovalsModal suburbName={developmentApprovalsSuburb} onClose={() => setDevelopmentApprovalsSuburb(null)} />
// )}
//   {rentForecastSuburb && (
//   <RentForecastModal suburbName={rentForecastSuburb} onClose={() => setRentForecastSuburb(null)} />
// )}
//   {similarSuburbsSuburb && (
//   <SimilarSuburbsModal
//     suburbName={similarSuburbsSuburb}
//     onClose={() => setSimilarSuburbsSuburb(null)}
//     onSelectSuburb={handleSelectFromSimilar}
//   />
// )}
//   {showUndervaluedSuburbs && (
//   <UndervaluedSuburbsModal
//     onClose={() => setShowUndervaluedSuburbs(false)}
//     onSelectSuburb={handleSelectFromUndervalued}
//   />
// )}
//       <WeightAllocator onApply={handleApplyWeights} />

//       {/* <SuburbDetailPanel 
//   // suburb={selectedSuburb}
//   // overrideScore={selectedSuburb && customScores ? customScores[selectedSuburb.suburb] : null}
//   // onClose={() => setSelectedSuburb(null)}
//   // onAddToCompare={handleAddToCompare}
//   // canAddToCompare={compareList.length < 3}
// {/* /> */}
// {/* <ComparisonView suburbs={compareList} onRemove={handleRemoveFromCompare} onClearAll={handleClearCompare} /> */}
//     </div>
//   );
// }

// export default App;



import { useState, useEffect, useRef } from 'react';
import { MapContainer, TileLayer, CircleMarker, Popup, useMap } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import WeightAllocator from './WeightAllocator';
import CompareTray from './CompareTray';
import POIToggle from './POIToggle';
import { POI_CATEGORY_COLORS } from './scoreUtils';
import CrimeForecastModal from './CrimeForecastModal';
import DevelopmentApprovalsModal from './DevelopmentApprovalsModal';
import RentForecastModal from './RentForecastModal';
import SimilarSuburbsModal from './SimilarSuburbsModal';
import UndervaluedSuburbsModal from './UndervaluedSuburbsModal';

const API_URL = import.meta.env.VITE_API_URL;

function getScoreColor(score) {
  if (score < 0.7) return '#d73027';
  if (score < 0.9) return '#fc8d59';
  if (score < 1.1) return '#fee08b';
  if (score < 1.4) return '#91cf60';
  return '#1a9850';
}

// Lives inside the map: flies to the selected suburb, then opens its
// popup once the animation finishes, so it's clear which dot is which.
function FlyToSuburb({ selectedSuburb, markerRefs }) {
  const map = useMap();

  useEffect(() => {
    if (!selectedSuburb) return;

    map.flyTo([selectedSuburb.centroid_lat, selectedSuburb.centroid_lon], 14, {
      duration: 1.2,
    });

    const openPopupWhenReady = () => {
      const marker = markerRefs.current[selectedSuburb.suburb];
      if (marker) marker.openPopup();
      map.off('moveend', openPopupWhenReady);
    };
    map.on('moveend', openPopupWhenReady);

    return () => map.off('moveend', openPopupWhenReady);
  }, [selectedSuburb, map, markerRefs]);

  return null;
}

function App() {
  const [suburbs, setSuburbs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedSuburb, setSelectedSuburb] = useState(null);
  const [compareList, setCompareList] = useState([]);
  const markerRefs = useRef({}); // { suburbName: leafletMarkerInstance }
  const [customScores, setCustomScores] = useState(null); // { suburbName: recomputedScore } or null = using defaults
  const [poiData, setPoiData] = useState(null);
  const [visibleCategories, setVisibleCategories] = useState({});
  const [crimeForecastSuburb, setCrimeForecastSuburb] = useState(null);
  const [developmentApprovalsSuburb, setDevelopmentApprovalsSuburb] = useState(null);
  const [rentForecastSuburb, setRentForecastSuburb] = useState(null);
  const [similarSuburbsSuburb, setSimilarSuburbsSuburb] = useState(null);
  const [showUndervaluedSuburbs, setShowUndervaluedSuburbs] = useState(false);

  const handleTogglePOICategory = (category) => {
    setVisibleCategories((prev) => ({ ...prev, [category]: !prev[category] }));
  };

  useEffect(() => {
    if (!selectedSuburb) {
      setPoiData(null);
      return;
    }
    fetch(`${API_URL}/suburbs/${encodeURIComponent(selectedSuburb.suburb)}`)
      .then((res) => res.json())
      .then((data) => setPoiData(data.points_of_interest))
      .catch(() => setPoiData(null));
  }, [selectedSuburb]);

  useEffect(() => {
    fetch(`${API_URL}/suburbs`)
      .then((res) => {
        if (!res.ok) throw new Error(`API error: ${res.status}`);
        return res.json();
      })
      .then((data) => {
        setSuburbs(data);
        setLoading(false);
      })
      .catch((err) => {
        setError(err.message);
        setLoading(false);
      });
  }, []);

  if (loading) return <p style={{ padding: '2rem' }}>Loading suburbs...</p>;
  if (error) return <p style={{ padding: '2rem', color: 'red' }}>Error: {error}</p>;

  const sydneyCenter = [-33.87, 151.15];

  const searchResults =
    searchQuery.trim().length > 0
      ? suburbs
          .filter((s) => s.suburb.toLowerCase().includes(searchQuery.toLowerCase()))
          .slice(0, 8)
      : [];

  const handleSelect = (suburb) => {
    setSelectedSuburb(suburb);
    setSearchQuery(suburb.suburb);
  };

  const handleSelectFromSimilar = (suburbName) => {
    const suburbObj = suburbs.find((s) => s.suburb === suburbName);
    if (suburbObj) {
      handleSelect(suburbObj);
    }
    setSimilarSuburbsSuburb(null);
  };

  const handleSelectFromUndervalued = (suburbName) => {
    const suburbObj = suburbs.find((s) => s.suburb === suburbName);
    if (suburbObj) {
      handleSelect(suburbObj);
    }
    setShowUndervaluedSuburbs(false);
  };

  const handleApplyWeights = (weights) => {
    fetch(`${API_URL}/score/recompute`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(weights),
    })
      .then((res) => {
        if (!res.ok) throw new Error(`API error: ${res.status}`);
        return res.json();
      })
      .then((data) => {
        const scoreMap = {};
        data.forEach((row) => {
          scoreMap[row.suburb] = row.city_soul_score;
        });
        setCustomScores(scoreMap);
      })
      .catch((err) => setError(err.message));
  };

  const handleAddToCompare = (suburb) => {
    setCompareList((prev) => {
      if (prev.some((s) => s.suburb === suburb.suburb)) return prev; // no duplicates
      if (prev.length >= 3) return prev; // cap at 3
      return [...prev, suburb];
    });
  };

  const handleRemoveFromCompare = (suburbName) => {
    setCompareList((prev) => prev.filter((s) => s.suburb !== suburbName));
  };

  const handleClearCompare = () => setCompareList([]);

  return (
    <div style={{ height: '100vh', width: '100%', display: 'flex', flexDirection: 'row' }}>
      {/* --- Left sidebar: search, POI toggle, Undervalued Suburbs, score weighting --- */}
      <div
        style={{
          width: 320,
          flexShrink: 0,
          height: '100%',
          overflowY: 'auto',
          padding: '16px',
          boxSizing: 'border-box',
          borderRight: '1px solid #e5e4e7',
          background: '#fafafa',
          display: 'flex',
          flexDirection: 'column',
          gap: '12px',
        }}
      >
        <div style={{ position: 'relative' }}>
          <input
            type="text"
            placeholder="Search a suburb..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            style={{
              width: '100%',
              padding: '8px 10px',
              fontSize: '14px',
              border: '1px solid #ccc',
              borderRadius: '4px',
              boxSizing: 'border-box',
            }}
          />
          {searchResults.length > 0 && (
            <ul
              style={{
                listStyle: 'none',
                margin: 0,
                padding: 0,
                position: 'absolute',
                top: '100%',
                left: 0,
                right: 0,
                background: 'white',
                border: '1px solid #ccc',
                borderRadius: '4px',
                marginTop: '4px',
                boxShadow: '0 2px 8px rgba(0,0,0,0.15)',
                maxHeight: '250px',
                overflowY: 'auto',
                zIndex: 1000,
              }}
            >
              {searchResults.map((s) => (
                <li
                  key={s.suburb}
                  onClick={() => handleSelect(s)}
                  onMouseDown={(e) => e.preventDefault()}
                  style={{ padding: '8px 10px', cursor: 'pointer', borderBottom: '1px solid #eee' }}
                >
                  {s.suburb} <span style={{ color: '#888' }}>({s.city_soul_score})</span>
                </li>
              ))}
            </ul>
          )}
        </div>

        <POIToggle poiData={poiData} visibleCategories={visibleCategories} onToggle={handleTogglePOICategory} />

        <button
          onClick={() => setShowUndervaluedSuburbs(true)}
          style={{
            width: '100%',
            padding: '8px 10px',
            fontSize: '13px',
            cursor: 'pointer',
            border: '1px solid #ccc',
            borderRadius: '4px',
            background: 'white',
          }}
        >
          Undervalued Suburbs
        </button>

        <WeightAllocator onApply={handleApplyWeights} />
      </div>

      {/* --- Right side: map fills the remaining space --- */}
      <div style={{ flex: 1, height: '100%', position: 'relative' }}>
        <MapContainer
          center={sydneyCenter}
          zoom={10}
          zoomControl={false}
          style={{ height: '100%', width: '100%' }}
        >
          <TileLayer
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          />
          <FlyToSuburb selectedSuburb={selectedSuburb} markerRefs={markerRefs} />
          {suburbs.map((suburb) => {
            const isSelected = selectedSuburb?.suburb === suburb.suburb;
            const effectiveScore = customScores ? customScores[suburb.suburb] : suburb.city_soul_score;
            return (
              <CircleMarker
                key={`${suburb.suburb}-${effectiveScore}`}
                ref={(el) => {
                  if (el) markerRefs.current[suburb.suburb] = el;
                }}
                center={[suburb.centroid_lat, suburb.centroid_lon]}
                radius={isSelected ? 13 : 7}
                fillColor={getScoreColor(effectiveScore)}
                fillOpacity={0.9}
                color={isSelected ? '#0033cc' : '#333'}
                weight={isSelected ? 3 : 1}
              >
                <Popup>
                  <strong>{suburb.suburb}</strong>
                  <br />
                  City Soul Score: {effectiveScore.toFixed(2)}
                  <br />
                  Population: {suburb.population_2025.toLocaleString()}
                </Popup>
              </CircleMarker>
            );
          })}
          {poiData &&
            Object.entries(poiData).map(([category, points]) =>
              visibleCategories[category]
                ? points.map((point, i) => (
                    <CircleMarker
                      key={`${category}-${i}`}
                      center={[point.lat, point.lon]}
                      radius={6}
                      fillColor={POI_CATEGORY_COLORS[category]}
                      fillOpacity={0.9}
                      color="#fff"
                      weight={1}
                    >
                      <Popup>
                        <strong>{point.name}</strong>
                        <br />
                        {category.replace('_', ' ')}
                      </Popup>
                    </CircleMarker>
                  ))
                : null
            )}
        </MapContainer>

        <CompareTray
          compareList={compareList}
          previewSuburb={selectedSuburb}
          previewScore={selectedSuburb && customScores ? customScores[selectedSuburb.suburb] : null}
          onAdd={handleAddToCompare}
          onRemove={handleRemoveFromCompare}
          onClearAll={handleClearCompare}
          onClosePreview={() => setSelectedSuburb(null)}
          onShowCrimeForecast={setCrimeForecastSuburb}
          onShowDevelopmentApprovals={setDevelopmentApprovalsSuburb}
          onShowRentForecast={setRentForecastSuburb}
          onShowSimilarSuburbs={setSimilarSuburbsSuburb}
        />
      </div>

      {crimeForecastSuburb && (
        <CrimeForecastModal suburbName={crimeForecastSuburb} onClose={() => setCrimeForecastSuburb(null)} />
      )}
      {developmentApprovalsSuburb && (
        <DevelopmentApprovalsModal suburbName={developmentApprovalsSuburb} onClose={() => setDevelopmentApprovalsSuburb(null)} />
      )}
      {rentForecastSuburb && (
        <RentForecastModal suburbName={rentForecastSuburb} onClose={() => setRentForecastSuburb(null)} />
      )}
      {similarSuburbsSuburb && (
        <SimilarSuburbsModal
          suburbName={similarSuburbsSuburb}
          onClose={() => setSimilarSuburbsSuburb(null)}
          onSelectSuburb={handleSelectFromSimilar}
        />
      )}
      {showUndervaluedSuburbs && (
        <UndervaluedSuburbsModal
          onClose={() => setShowUndervaluedSuburbs(false)}
          onSelectSuburb={handleSelectFromUndervalued}
        />
      )}
    </div>
  );
}

export default App;