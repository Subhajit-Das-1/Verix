import type { RiskLevel } from '../types';

interface RiskBadgeProps {
  level: RiskLevel;
  label?: string;
}

const colorMap: Record<RiskLevel, { bg: string; text: string; dot: string }> = {
  High: { bg: 'bg-risk-high/15', text: 'text-risk-high', dot: 'bg-risk-high' },
  Medium: { bg: 'bg-risk-medium/15', text: 'text-risk-medium', dot: 'bg-risk-medium' },
  Low: { bg: 'bg-risk-low/15', text: 'text-risk-low', dot: 'bg-risk-low' },
};

export default function RiskBadge({ level, label }: RiskBadgeProps) {
  const c = colorMap[level];
  return (
    <span
      className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold tracking-wide ${c.bg} ${c.text}`}
    >
      <span className={`w-1.5 h-1.5 rounded-full ${c.dot}`} />
      {label ? `${label}: ${level}` : level}
    </span>
  );
}
