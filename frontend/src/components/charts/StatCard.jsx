function StatCard({ label, value, hint, className = "" }) {
  return (
    <article className={`p-5 rounded-2xl border border-line bg-gradient-to-br from-white to-surface-bg transition-shadow hover:shadow-card ${className}`}>
      <p className="text-text-muted font-body text-sm font-medium">{label}</p>
      <h3 className="my-2 text-3xl font-bold font-heading text-text">{value}</h3>
      <small className="text-text-muted/80 font-body text-xs">{hint}</small>
    </article>
  );
}

export default StatCard;
