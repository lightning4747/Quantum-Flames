import "./LoadingSpinner.css";

export function LoadingSpinner() {
  return (
    <div className="spinner-container">
      <div className="quantum-rings">
        <div className="ring ring-1" />
        <div className="ring ring-2" />
        <div className="ring ring-3" />
        <div className="particle" />
      </div>
      <p className="spinner-label">Consulting the quantum realm…</p>
    </div>
  );
}
