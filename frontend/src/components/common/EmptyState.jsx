export default function EmptyState({ title = "No records found", description = "Try adjusting your filters or create a new item." }) {
  return (
    <div className="empty-state">
      <h3 style={{ marginBottom: 6, color: "#0f172a" }}>{title}</h3>
      <p style={{ fontSize: "0.9rem" }}>{description}</p>
    </div>
  );
}
