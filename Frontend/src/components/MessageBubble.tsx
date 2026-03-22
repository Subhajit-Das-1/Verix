import { AlertTriangle, Loader2 } from 'lucide-react';
import type { Message } from '../types';

interface MessageBubbleProps {
  message: Message;
  isSelected: boolean;
  onClick: () => void;
}

export default function MessageBubble({ message, isSelected, onClick }: MessageBubbleProps) {
  const { analysis } = message;

  // Still analyzing (null analysis)
  if (!analysis) {
    return (
      <button
        onClick={onClick}
        className="w-full text-left p-3 rounded-xl border-l-[3px] border-l-accent/40 bg-surface-2/40 animate-fade-in-up cursor-pointer"
      >
        <div className="flex items-start justify-between gap-2 mb-1">
          <span className="text-xs font-semibold text-text-secondary">{message.sender}</span>
          <div className="flex items-center gap-1.5 shrink-0">
            <Loader2 className="w-3.5 h-3.5 text-accent-light animate-spin" />
            <span className="text-[10px] text-text-muted">{message.timestamp}</span>
          </div>
        </div>
        <p className="text-sm text-text-primary leading-relaxed">{message.text}</p>
        <div className="mt-2">
          <span className="text-[10px] font-medium text-accent-light bg-accent/10 px-1.5 py-0.5 rounded">
            Analyzing...
          </span>
        </div>
      </button>
    );
  }

  const overallRisk =
    analysis.misinfoRisk === 'High' || analysis.fearSignal === 'High'
      ? 'High'
      : analysis.misinfoRisk === 'Medium' || analysis.fearSignal === 'Medium'
        ? 'Medium'
        : 'Low';

  const riskStyles: Record<string, string> = {
    High: 'border-l-risk-high bg-risk-high/[0.06] hover:bg-risk-high/[0.10]',
    Medium: 'border-l-risk-medium bg-risk-medium/[0.04] hover:bg-risk-medium/[0.08]',
    Low: 'border-l-transparent bg-surface-2/60 hover:bg-surface-2',
  };

  const selectedRing =
    overallRisk === 'High'
      ? 'ring-risk-high/30'
      : overallRisk === 'Medium'
        ? 'ring-risk-medium/30'
        : 'ring-accent/20';

  return (
    <button
      onClick={onClick}
      className={`w-full text-left p-3 rounded-xl border-l-[3px] transition-all duration-200 cursor-pointer group animate-fade-in-up ${
        riskStyles[overallRisk]
      } ${isSelected ? `ring-2 ${selectedRing}` : ''}`}
    >
      <div className="flex items-start justify-between gap-2 mb-1">
        <span className="text-xs font-semibold text-text-secondary">{message.sender}</span>
        <div className="flex items-center gap-1.5 shrink-0">
          {overallRisk === 'High' && (
            <AlertTriangle className="w-3.5 h-3.5 text-risk-high animate-pulse-glow" />
          )}
          {analysis.isHateSpeech && (
            <span className="text-[9px] font-bold bg-risk-high/20 text-risk-high px-1 py-0.5 rounded">
              HATE
            </span>
          )}
          <span className="text-[10px] text-text-muted">{message.timestamp}</span>
        </div>
      </div>
      <p className="text-sm text-text-primary leading-relaxed">{message.text}</p>
      <div className="flex items-center gap-2 mt-2">
        <span
          className={`text-[10px] font-semibold px-1.5 py-0.5 rounded ${
            overallRisk === 'High'
              ? 'bg-risk-high/15 text-risk-high'
              : overallRisk === 'Medium'
                ? 'bg-risk-medium/15 text-risk-medium'
                : 'bg-risk-low/15 text-risk-low'
          }`}
        >
          Risk {analysis.riskScore}%
        </span>
        {analysis.politicalBias !== 'Neutral' && (
          <span className="text-[10px] font-medium text-text-muted px-1.5 py-0.5 rounded bg-surface-3">
            {analysis.politicalBias}
          </span>
        )}
      </div>
    </button>
  );
}
