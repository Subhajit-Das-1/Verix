export type RiskLevel = 'Low' | 'Medium' | 'High';
export type ClaimType = 'Opinion' | 'Fact' | 'Fact Claim' | 'Unverified Claim' | 'Satire' | 'Prediction' | 'Threat' | 'Call to Action' | 'Hate Speech' | 'Rumor' | 'Conspiracy' | 'Statement' | 'Chatter' | 'Question';
export type PoliticalBias = 'Pro-TMC' | 'Anti-TMC' | 'Pro-BJP' | 'Anti-BJP' | 'Pro-AAP' | 'Anti-Establishment' | 'Neutral' | 'Unclear';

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
