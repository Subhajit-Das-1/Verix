import { useState, useEffect, useCallback, useRef } from 'react';
import { mockMessages } from './data/mockData';
import type { Message, Analysis } from './types';
import { createWebSocket, mapBackendMessage, type WSStatus } from './services/api';
import Navbar from './components/Navbar';
import StatsBar from './components/StatsBar';
import ChatInputPanel from './components/ChatInputPanel';
import ChatStream from './components/ChatStream';
import AnalysisPanel from './components/AnalysisPanel';

// Generate a random analysis for demo-mode messages
function generateRandomAnalysis(): Analysis {
  const levels = ['Low', 'Medium', 'High'] as const;
  const claims = ['Opinion', 'Fact', 'Unverified Claim', 'Prediction'] as const;
  const biases = ['Pro-TMC', 'Pro-BJP', 'Neutral', 'Unclear'] as const;
  const pick = <T,>(arr: readonly T[]): T => arr[Math.floor(Math.random() * arr.length)];

  const misinfo = pick(levels);
  const fear = pick(levels);
  const score =
    misinfo === 'High' || fear === 'High'
      ? 70 + Math.floor(Math.random() * 30)
      : misinfo === 'Medium' || fear === 'Medium'
        ? 35 + Math.floor(Math.random() * 35)
        : Math.floor(Math.random() * 30);

  return {
    fearSignal: fear,
    misinfoRisk: misinfo,
    claimType: pick(claims),
    riskScore: score,
    politicalBias: pick(biases),
    explanations:
      score > 50
        ? [
            'Contains language patterns associated with misinformation',
            'Urgency/emotional framing detected',
          ]
        : ['No significant risk patterns detected'],
    correctiveInfo:
      misinfo === 'High'
        ? [
            'No official confirmation found for this claim',
            'This appears to be an unverified statement',
          ]
        : [],
    isHateSpeech: false,
  };
}

export default function App() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [wsStatus, setWsStatus] = useState<WSStatus>('connecting');
  const [streamIndex, setStreamIndex] = useState(0);
  const wsRef = useRef<ReturnType<typeof createWebSocket> | null>(null);
  const isLive = wsStatus === 'connected';

  // ─── WebSocket connection ──────────────────────
  useEffect(() => {
    const userId = `user_${Math.random().toString(36).slice(2, 8)}`;
    const ws = createWebSocket('verix-dashboard', userId, {
      onStatusChange: setWsStatus,
      onMessage: (raw) => {
        const mapped = mapBackendMessage(raw);
        setMessages((prev) => {
          // If we already have this message ID, update it (raw → enriched)
          const idx = prev.findIndex((m) => m.id === mapped.id);
          if (idx >= 0) {
            const updated = [...prev];
            updated[idx] = mapped;
            return updated;
          }
          // Otherwise, add new message
          return [...prev, mapped];
        });
        // Auto-select the latest message when analysis arrives
        if (mapped.analysis) {
          setSelectedId(mapped.id);
        }
      },
    });

    wsRef.current = ws;
    return () => ws.close();
  }, []);

  // ─── Demo mode: stream mock messages when backend is offline ───
  useEffect(() => {
    if (isLive) return; // Don't stream mocks if connected
    if (wsStatus === 'connecting') return; // Wait for connection attempt to resolve
    if (streamIndex >= mockMessages.length) return;

    const timer = setTimeout(() => {
      setMessages((prev) => [...prev, mockMessages[streamIndex]]);
      setSelectedId(mockMessages[streamIndex].id);
      setStreamIndex((i) => i + 1);
    }, streamIndex === 0 ? 600 : 2500);

    return () => clearTimeout(timer);
  }, [streamIndex, isLive, wsStatus]);

  // ─── Handle message submission ─────────────────
  const handleSubmit = useCallback(
    (text: string) => {
      if (isLive && wsRef.current) {
        // Send via WebSocket — backend will broadcast raw + enriched events
        wsRef.current.send(text);
      } else {
        // Demo mode fallback
        const newMsg: Message = {
          id: `demo-${Date.now()}`,
          sender: 'You',
          text,
          timestamp: new Date().toLocaleTimeString('en-US', {
            hour: 'numeric',
            minute: '2-digit',
            hour12: true,
          }),
          analysis: generateRandomAnalysis(),
        };
        setMessages((prev) => [...prev, newMsg]);
        setSelectedId(newMsg.id);
      }
    },
    [isLive],
  );

  const selectedMessage = messages.find((m) => m.id === selectedId) ?? null;

  return (
    <div className="flex flex-col h-screen overflow-hidden bg-surface-0">
      <Navbar wsStatus={wsStatus} />
      <StatsBar messages={messages} />

      {/* Split View */}
      <div className="flex-1 flex min-h-0 mx-6 mb-6 gap-4">
        {/* LEFT — Chat */}
        <div className="w-[45%] flex flex-col rounded-2xl bg-surface-1 border border-border overflow-hidden">
          <div className="px-4 py-3 border-b border-border">
            <h2 className="text-sm font-bold text-text-primary">Live Chat Feed</h2>
            <p className="text-[11px] text-text-muted">
              {messages.length} message{messages.length !== 1 ? 's' : ''} ·{' '}
              {isLive ? 'Connected to backend' : 'Demo mode'}
            </p>
          </div>
          <ChatStream
            messages={messages}
            selectedId={selectedId}
            onSelect={setSelectedId}
          />
          <ChatInputPanel onSubmit={handleSubmit} />
        </div>

        {/* RIGHT — Analysis */}
        <div className="flex-1 flex flex-col rounded-2xl bg-surface-1 border border-border overflow-hidden">
          <div className="px-5 py-3 border-b border-border">
            <h2 className="text-sm font-bold text-text-primary">Risk Analysis</h2>
            <p className="text-[11px] text-text-muted">
              {selectedMessage
                ? selectedMessage.analysis
                  ? `Analyzing message from ${selectedMessage.sender}`
                  : 'Processing...'
                : 'Select a message to begin'}
            </p>
          </div>
          <AnalysisPanel message={selectedMessage} />
        </div>
      </div>
    </div>
  );
}
