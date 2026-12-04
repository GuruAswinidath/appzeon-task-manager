export default function LoadingSpinner({ label = "Loading..." }) {
  return (
    <div className="spinner-wrap" role="status" aria-label={label}>
      <div className="spinner" />
    </div>
  );
}
