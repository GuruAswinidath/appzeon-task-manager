export default function StatusBadge({ value }) {
  const normalized = String(value || "").toLowerCase().replace(/\s+/g, "-").replace(/_/g, "-");
  return <span className={`badge badge-${normalized}`}>{value}</span>;
}
