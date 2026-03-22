import type { Analysis, RiskLevel } from '../types';

const WS_BASE = 'ws://localhost:8000';
const API_BASE = 'http://localhost:8000';

// ─── Backend → Frontend analysis mapping ────────

interface BackendAnalysis {
  fear_signal: string;
  misinformation_risk: string;
  claim_type: string;
  political_bias: string;
  risk_score: number; // 0–1 float
  explanation: string[];
  corrective_info: string[];
  is_hate_speech: boolean;
}

interface BackendMessage {
  id: string;
  sender: string;
  text: string;
  analysis: BackendAnalysis | null;
  timestamp: string;
}

function clampRisk(val: string): RiskLevel {
  if (val === 'High' || val === 'Medium' || val === 'Low') return val;
  return 'Low';
}

export function mapAnalysis(raw: BackendAnalysis): Analysis {
  return {
    fearSignal: clampRisk(raw.fear_signal),
    misinfoRisk: clampRisk(raw.misinformation_risk),
    claimType: raw.claim_type,
    riskScore: Math.round(raw.risk_score * 100), // 0–1 → 0–100
    politicalBias: raw.political_bias,
    explanations: raw.explanation,
    correctiveInfo: raw.corrective_info ?? [],
    isHateSpeech: raw.is_hate_speech ?? false,
  };
}

export function mapBackendMessage(raw: BackendMessage) {
  return {
    id: raw.id,
    sender: raw.sender,
    text: raw.text,
    timestamp: new Date(raw.timestamp).toLocaleTimeString('en-US', {
      hour: 'numeric',
      minute: '2-digit',
      hour12: true,
    }),
    analysis: raw.analysis ? mapAnalysis(raw.analysis) : null,
  };
}

// ─── REST API ────────────────────────────────────

export async function analyzeREST(text: string): Promise<Analysis> {
  const resp = await fetch(`${API_BASE}/analyze`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text }),
  });
  if (!resp.ok) throw new Error(`API error: ${resp.status}`);
  const data: BackendAnalysis = await resp.json();
  return mapAnalysis(data);
}

// ─── WebSocket ───────────────────────────────────

export type WSStatus = 'connecting' | 'connected' | 'disconnected';

export interface WSCallbacks {
  onMessage: (msg: BackendMessage) => void;
  onStatusChange: (status: WSStatus) => void;
}

export function createWebSocket(
  roomId: string,
  userId: string,
  callbacks: WSCallbacks,
) {
  const url = `${WS_BASE}/ws/chat/${roomId}/${userId}`;
  let ws: WebSocket | null = null;
  let reconnectTimer: ReturnType<typeof setTimeout> | null = null;
  let intentionallyClosed = false;

  function connect() {
    if (ws && (ws.readyState === WebSocket.OPEN || ws.readyState === WebSocket.CONNECTING)) return;

    callbacks.onStatusChange('connecting');
    ws = new WebSocket(url);

    ws.onopen = () => {
      callbacks.onStatusChange('connected');
    };

    ws.onmessage = (event) => {
      try {
        const data: BackendMessage = JSON.parse(event.data);
        callbacks.onMessage(data);
      } catch {
        // ignore malformed messages
      }
    };

    ws.onclose = () => {
      callbacks.onStatusChange('disconnected');
      if (!intentionallyClosed) {
        // Auto-reconnect after 3 seconds
        reconnectTimer = setTimeout(connect, 3000);
      }
    };

    ws.onerror = () => {
      ws?.close();
    };
  }

  function send(text: string) {
    if (ws?.readyState === WebSocket.OPEN) {
      ws.send(JSON.stringify({ text }));
    }
  }

  function close() {
    intentionallyClosed = true;
    if (reconnectTimer) clearTimeout(reconnectTimer);
    ws?.close();
  }

  connect();

  return { send, close };
}
