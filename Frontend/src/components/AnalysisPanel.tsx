import { Gauge, Eye, Tag, BarChart3, Flag } from 'lucide-react';
import type { Message } from '../types';
import RiskBadge from './RiskBadge';
import ExplanationBox from './ExplanationBox';
import CorrectiveInfoPanel from './CorrectiveInfoPanel';

interface AnalysisPanelProps {
  message: Message | null;
}

export default function AnalysisPanel({ message }: AnalysisPanelProps) {
  if (!message) {
    return (
      <div className="flex-1 flex items-center justify-center text-text-muted text-sm p-8">
        <div className="text-center space-y-3">
          <div className="w-14 h-14 rounded-2xl bg-surface-3 flex items-center justify-center mx-auto">
            <Eye className="w-7 h-7 text-text-muted" />
          </div>
          <p className="font-medium">Select a message to view analysis</p>
          <p className="text-xs text-text-muted max-w-[220px]">
            Click on any message in the chat feed to see its full risk breakdown
          </p>
        </div>
      </div>
    );
  }

  const { analysis, sender, text, timestamp } = message;

  if (!analysis) {
    return (
      <div className="flex-1 flex items-center justify-center text-text-muted text-sm p-8">
        <div className="text-center space-y-3 animate-pulse">
          <div className="w-14 h-14 rounded-2xl bg-surface-3 flex items-center justify-center mx-auto">
             <div className="w-6 h-6 border-2 border-brand-base border-t-transparent rounded-full animate-spin"></div>
          </div>
          <p className="font-medium">Processing Risk Intelligence Data...</p>
        </div>
      </div>
    );
  }

  const progressColor =
    analysis.riskScore >= 70
      ? 'bg-risk-high'
      : analysis.riskScore >= 40
        ? 'bg-risk-medium'
        : 'bg-risk-low';

  const progressTrack =
    analysis.riskScore >= 70
      ? 'bg-risk-high/20'
      : analysis.riskScore >= 40
        ? 'bg-risk-medium/20'
        : 'bg-risk-low/20';

  return (
    <div className="flex-1 overflow-y-auto">
      <div className="p-5 space-y-4">
        {/* Header */}
        <div className="animate-slide-in-right">
          <div className="flex items-center justify-between mb-1">
            <h2 className="text-sm font-bold text-text-primary">AI Analysis Engine</h2>
            <span className="text-[10px] text-text-muted">{timestamp}</span>
          </div>
          <p className="text-xs text-text-secondary mb-3">
            <span className="font-semibold text-text-primary">{sender}:</span>{' '}
            {text.length > 80 ? text.slice(0, 80) + '…' : text}
          </p>
        </div>

        {/* Risk Score */}
        <div className="rounded-xl bg-surface-2 border border-border p-4 animate-slide-in-right">
          <div className="flex items-center justify-between mb-3">
            <div className="flex items-center gap-2">
              <Gauge className="w-4 h-4 text-text-muted" />
              <span className="text-sm font-semibold text-text-primary">Overall Risk Score</span>
            </div>
            <span className={`text-2xl font-extrabold ${
              analysis.riskScore >= 70
                ? 'text-risk-high'
                : analysis.riskScore >= 40
                  ? 'text-risk-medium'
                  : 'text-risk-low'
            }`}>
              {Math.round(analysis.riskScore)}
            </span>
          </div>
          <div className={`w-full h-2.5 rounded-full ${progressTrack}`}>
            <div
              className={`h-full rounded-full ${progressColor} transition-all duration-700 ease-out`}
              style={{ width: `${Math.round(analysis.riskScore)}%` }}
            />
          </div>
        </div>

        {/* Badges Grid */}
        <div className="grid grid-cols-2 gap-3 animate-slide-in-right">
          <MetricCard
            icon={<Eye className="w-4 h-4" />}
            label="Fear Signal"
            badge={<RiskBadge level={analysis.fearSignal} />}
          />
          <MetricCard
            icon={<BarChart3 className="w-4 h-4" />}
            label="Misinfo Risk"
            badge={<RiskBadge level={analysis.misinfoRisk} />}
          />
          <MetricCard
            icon={<Tag className="w-4 h-4" />}
            label="Claim Type"
            badge={
              <span className="text-xs font-semibold text-accent-light bg-accent/10 px-2.5 py-1 rounded-full">
                {analysis.claimType}
              </span>
            }
          />
          <MetricCard
            icon={<Flag className="w-4 h-4" />}
            label="Political Bias"
            badge={
              <span className={`text-xs font-semibold px-2.5 py-1 rounded-full ${
                analysis.politicalBias === 'Pro-BJP'
                  ? 'bg-orange-500/15 text-orange-400'
                  : analysis.politicalBias === 'Pro-TMC'
                    ? 'bg-green-500/15 text-green-400'
                    : 'bg-surface-4 text-text-secondary'
              }`}>
                {analysis.politicalBias}
              </span>
            }
          />
        </div>

        {/* Explanation */}
        <ExplanationBox explanations={analysis.explanations} />

        {/* Corrective Info */}
        <CorrectiveInfoPanel info={analysis.correctiveInfo} />
      </div>
    </div>
  );
}

function MetricCard({
  icon,
  label,
  badge,
}: {
  icon: React.ReactNode;
  label: string;
  badge: React.ReactNode;
}) {
  return (
    <div className="rounded-xl bg-surface-2 border border-border p-3 flex flex-col gap-2">
      <div className="flex items-center gap-1.5 text-text-muted">
        {icon}
        <span className="text-[11px] font-medium uppercase tracking-wider">{label}</span>
      </div>
      {badge}
    </div>
  );
}
