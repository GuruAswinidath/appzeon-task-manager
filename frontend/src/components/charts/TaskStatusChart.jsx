const COLORS = ["#64748b", "#0ea5e9", "#f59e0b", "#10b981"];

export default function TaskStatusChart({ items = [] }) {
  const total = items.reduce((sum, item) => sum + item.count, 0);
  const radius = 56;
  const circumference = 2 * Math.PI * radius;
  let cumulative = 0;

  return (
    <div className="card">
      <h3 style={{ marginBottom: 14, fontSize: "1rem" }}>Tasks by Status</h3>
      {total === 0 ? (
        <p style={{ color: "#64748b", fontSize: "0.9rem" }}>No task data available yet.</p>
      ) : (
        <div style={{ display: "flex", alignItems: "center", gap: 24, flexWrap: "wrap" }}>
          <svg width="144" height="144" viewBox="0 0 144 144">
            <g transform="rotate(-90 72 72)">
              {items.map((item, idx) => {
                const fraction = item.count / total;
                const dash = fraction * circumference;
                const offset = -cumulative * circumference;
                cumulative += fraction;
                return (
                  <circle
                    key={item.label}
                    cx="72"
                    cy="72"
                    r={radius}
                    fill="transparent"
                    stroke={COLORS[idx % COLORS.length]}
                    strokeWidth="20"
                    strokeDasharray={`${dash} ${circumference}`}
                    strokeDashoffset={offset}
                  />
                );
              })}
            </g>
            <text x="72" y="76" textAnchor="middle" fontSize="18" fontWeight="700" fill="#0f172a">
              {total}
            </text>
          </svg>

          <div style={{ display: "flex", flexDirection: "column", gap: 8, flex: 1 }}>
            {items.map((item, idx) => (
              <div
                key={item.label}
                style={{ display: "flex", justifyContent: "space-between", alignItems: "center", fontSize: "0.88rem" }}
              >
                <span style={{ display: "flex", alignItems: "center", gap: 8 }}>
                  <span
                    style={{
                      width: 10,
                      height: 10,
                      borderRadius: "50%",
                      background: COLORS[idx % COLORS.length],
                      display: "inline-block",
                    }}
                  />
                  {item.label}
                </span>
                <strong>{item.count}</strong>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
