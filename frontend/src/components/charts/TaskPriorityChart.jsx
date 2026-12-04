const PRIORITY_COLORS = {
  Low: "#4f46e5",
  Medium: "#0ea5e9",
  High: "#f59e0b",
  Critical: "#ef4444",
};

export default function TaskPriorityChart({ items = [] }) {
  const max = Math.max(1, ...items.map((i) => i.count));

  return (
    <div className="card">
      <h3 style={{ marginBottom: 14, fontSize: "1rem" }}>Tasks by Priority</h3>
      <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
        {items.map((item) => {
          const widthPct = Math.round((item.count / max) * 100);
          return (
            <div key={item.label}>
              <div style={{ display: "flex", justifyContent: "space-between", fontSize: "0.86rem", marginBottom: 4 }}>
                <span>{item.label}</span>
                <strong>{item.count}</strong>
              </div>
              <div style={{ height: 10, background: "#f1f5f9", borderRadius: 999, overflow: "hidden" }}>
                <div
                  style={{
                    width: `${widthPct}%`,
                    height: "100%",
                    background: PRIORITY_COLORS[item.label] || "#4f46e5",
                    borderRadius: 999,
                    transition: "width 0.3s ease",
                  }}
                />
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
