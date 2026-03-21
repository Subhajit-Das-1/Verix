export type RiskLevel = 'Low' | 'Medium' | 'High';
export type ClaimType = 'Opinion' | 'Fact' | 'Unverified Claim' | 'Satire' | 'Prediction';
export type PoliticalBias = 'Pro-TMC' | 'Pro-BJP' | 'Neutral' | 'Unclear';

export interface Analysis {
  fearSignal: RiskLevel;
  misinfoRisk: RiskLevel;
  claimType: ClaimType;
  riskScore: number; // 0–100
  politicalBias: PoliticalBias;
  explanations: string[];
  correctiveInfo: string[];
}

export interface Message {
  id: string;
  sender: string;
  text: string;
  timestamp: string;
  analysis: Analysis;
}
