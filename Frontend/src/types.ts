export type RiskLevel = 'Low' | 'Medium' | 'High';
export type ClaimType = string; // Backend sends varied types: Opinion, Fact Claim, Threat, Call to Action, etc.
export type PoliticalBias = string; // Backend sends: Pro-TMC, Pro-BJP, Anti-BJP, Anti-TMC, Neutral, Unclear, etc.

export interface Analysis {
  fearSignal: RiskLevel;
  misinfoRisk: RiskLevel;
  claimType: ClaimType;
  riskScore: number; // 0–100
  politicalBias: PoliticalBias;
  explanations: string[];
  correctiveInfo: string[];
  isHateSpeech: boolean;
}

export interface Message {
  id: string;
  sender: string;
  text: string;
  timestamp: string;
  analysis: Analysis | null; // null = still analyzing
}
