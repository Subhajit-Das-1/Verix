import { BarChart3, AlertTriangle, TrendingUp, MessageSquare } from 'lucide-react';
import type { Message } from '../types';

interface StatsBarProps {
  messages: Message[];
}

export default function StatsBar({ messages }: StatsBarProps) {
  const total = messages.length;
  const analyzedMessages = messages.filter((m) => m.analysis !== null && m.analysis !== undefined);
  const totalAnalyzed = analyzedMessages.length;
  
  const highRisk = analyzedMessages.filter(
    (m) => m.analysis.misinfoRisk === 'High' || m.analysis.fearSignal === 'High'
  ).length;
  
  const highPct = totalAnalyzed > 0 ? Math.round((highRisk / totalAnalyzed) * 100) : 0;
  
  const avgScore =
    totalAnalyzed > 0
      ? Math.round(analyzedMessages.reduce((sum, m) => sum + m.analysis.riskScore, 0) / totalAnalyzed)
      : 0;

  const cards = [
    {
      icon: MessageSquare,
      label: 'Messages Analyzed',
      value: total.toString(),
      color: 'text-accent-light',
      bg: 'bg-accent/10',
    },
    {
      icon: AlertTriangle,
      label: 'High-Risk',
      value: `${highRisk} (${highPct}%)`,
      color: 'text-risk-high',
      bg: 'bg-risk-high/10',
    },
    {
      icon: TrendingUp,
      label: 'Avg Risk Score',
      value: `${avgScore}/100`,
      color: 'text-risk-medium',
      bg: 'bg-risk-medium/10',
    },
    {
      icon: BarChart3,
      label: 'Safe Messages',
      value: (total - highRisk).toString(),
      color: 'text-risk-low',
      bg: 'bg-risk-low/10',
    },
  ];

  return (
    <div className="grid grid-cols-4 gap-3 px-6 py-4">
      {cards.map((c) => (
        <div
          key={c.label}
          className="flex items-center gap-3 px-4 py-3 rounded-xl bg-surface-1 border border-border hover:border-border-light transition-colors"
        >
          <div className={`w-9 h-9 rounded-lg ${c.bg} flex items-center justify-center shrink-0`}>
            <c.icon className={`w-4.5 h-4.5 ${c.color}`} />
          </div>
          <div className="min-w-0">
            <p className="text-[11px] text-text-muted font-medium uppercase tracking-wider">{c.label}</p>
            <p className="text-lg font-bold text-text-primary leading-tight">{c.value}</p>
          </div>
        </div>
      ))}
    </div>
  );
}
