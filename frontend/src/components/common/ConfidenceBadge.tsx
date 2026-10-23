export function ConfidenceBadge({ confidence }: { confidence: string }) {
  const styles: Record<string, string> = {
    high: "bg-emerald-100 text-emerald-700",
    moderate: "bg-blue-100 text-blue-700",
    low: "bg-amber-100 text-amber-700",
    very_low: "bg-red-100 text-red-700",
  };
  return (
    <span className={`inline-block px-2 py-0.5 rounded text-xs font-medium ${styles[confidence] || styles.low}`}>
      {confidence.replace("_", " ")}
    </span>
  );
}
