import {
  ComposedChart, Line, Area, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer,
} from 'recharts';

function addYearsToDateString(dateStr, yearsToAdd) {
  const [year, month] = dateStr.split('-').map(Number);
  const date = new Date(year, month - 1 + yearsToAdd * 12, 1);
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}`;
}

function buildChartData(history, projection) {
  const historyData = history.map((h) => ({
    date: h.date,
    historical: h.value,
  }));

  const lastHistoryDate = history[history.length - 1].date;
  const lastHistoryValue = history[history.length - 1].value;

  // Bridge point: same date as last historical point, but also carries a
  // "projected" value equal to it, so the dashed line connects smoothly
  // with no visual gap.
  const bridgePoint = {
    date: lastHistoryDate,
    historical: lastHistoryValue,
    projected: lastHistoryValue,
    range: [lastHistoryValue, lastHistoryValue],
  };

  const projectionData = projection.map((p) => ({
    date: addYearsToDateString(lastHistoryDate, p.years_ahead),
    projected: p.projected,
    range: [p.low, p.high],
  }));

  return [...historyData, bridgePoint, ...projectionData];
}

function CrimeForecastChart({ history, projection }) {
  const data = buildChartData(history, projection);

  return (
    <ResponsiveContainer width="100%" height={280}>
      <ComposedChart data={data} margin={{ top: 10, right: 20, left: 0, bottom: 0 }}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="date" tick={{ fontSize: 11 }} interval={Math.floor(data.length / 8)} />
        <YAxis tick={{ fontSize: 11 }} />
        <Tooltip />
        <Legend />
        <Area
          type="monotone"
          dataKey="range"
          stroke="none"
          fill="#8884d8"
          fillOpacity={0.15}
          name="Uncertainty range"
          connectNulls
        />
        <Line
          type="monotone"
          dataKey="historical"
          stroke="#1a1a1a"
          strokeWidth={2}
          dot={false}
          name="Historical (actual)"
          connectNulls
        />
        <Line
          type="monotone"
          dataKey="projected"
          stroke="#d73027"
          strokeWidth={2}
          strokeDasharray="6 4"
          dot={false}
          name="Projected"
          connectNulls
        />
      </ComposedChart>
    </ResponsiveContainer>
  );
}

export default CrimeForecastChart;