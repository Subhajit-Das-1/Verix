import { Info } from 'lucide-react';

interface ExplanationBoxProps {
  explanations: string[];
}

export default function ExplanationBox({ explanations }: ExplanationBoxProps) {
  if (explanations.length === 0) return null;

  return (
    <div className="rounded-xl bg-surface-2 border border-border p-4 animate-slide-in-right">
      <div className="flex items-center gap-2 mb-3">
        <Info className="w-4 h-4 text-accent-light" />
        <h3 className="text-sm font-semibold text-text-primary">Why This Message Is Flagged</h3>
      </div>
      <ul className="space-y-2">
        {explanations.map((exp, i) => (
          <li key={i} className="flex items-start gap-2 text-sm text-text-secondary">
            <span className="mt-1.5 w-1.5 h-1.5 rounded-full bg-accent-light shrink-0" />
            <span>{exp}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
