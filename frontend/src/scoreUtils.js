export function getScoreColor(score) {
  if (score < 0.7) return '#d73027';
  if (score < 0.9) return '#fc8d59';
  if (score < 1.1) return '#fee08b';
  if (score < 1.4) return '#91cf60';
  return '#1a9850';
}

// Turns a ratio score (0 = worst, 1.0 = average, higher = better) into a
// 0-100% bar width for display. Caps visually at 2.5x average so one
// extreme suburb doesn't make every bar look tiny by comparison.
export function scoreToBarWidth(score) {
  const capped = Math.min(score, 2.5);
  return (capped / 2.5) * 100;
}



export const POI_CATEGORY_COLORS = {
  schools: '#4575b4',
  hospitals: '#d73027',
  fire_stations: '#f46d43',
  police_stations: '#313695',
  libraries: '#762a83',
};