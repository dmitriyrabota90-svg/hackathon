export function ProgressBar({ value }: { value: number }) {
  const width = `${Math.max(0, Math.min(100, Math.round(value * 100)))}%`;
  return (
    <div className="h-2 overflow-hidden rounded-full bg-profpat-secondary">
      <div className="h-full rounded-full bg-gradient-to-r from-profpat-blue to-profpat-green" style={{ width }} />
    </div>
  );
}
