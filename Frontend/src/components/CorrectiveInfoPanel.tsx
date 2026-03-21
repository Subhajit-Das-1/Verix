import { ShieldCheck } from 'lucide-react';

interface CorrectiveInfoPanelProps {
  info: string[];
}

export default function CorrectiveInfoPanel({ info }: CorrectiveInfoPanelProps) {
  if (info.length === 0) return null;

  return (
    <div className="rounded-xl bg-accent/[0.06] border border-accent/20 p-4 animate-slide-in-right">
      <div className="flex items-center gap-2 mb-3">
        <ShieldCheck className="w-4 h-4 text-accent-light" />
        <h3 className="text-sm font-semibold text-text-primary">
          Suggested Context / Verification Hint
        </h3>
      </div>
      <ul className="space-y-2">
        {info.map((item, i) => (
          <li key={i} className="flex items-start gap-2 text-sm text-text-secondary">
            <span className="mt-1.5 w-1.5 h-1.5 rounded-full bg-accent shrink-0" />
            <span>{item}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
