import { useState, useEffect, useCallback } from 'react';
import { mockMessages } from './data/mockData';
import type { Message, Analysis } from './types';
import Navbar from './components/Navbar';
import StatsBar from './components/StatsBar';
import ChatInputPanel from './components/ChatInputPanel';
import ChatStream from './components/ChatStream';
import AnalysisPanel from './components/AnalysisPanel';

// Generate a random analysis for user-submitted messages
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
  };
}

export default function App() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [streamIndex, setStreamIndex] = useState(0);

  // Simulate streaming — add a new mock message every 2.5 seconds
  useEffect(() => {
    if (streamIndex >= mockMessages.length) return;

    const timer = setTimeout(() => {
      setMessages((prev) => [...prev, mockMessages[streamIndex]]);
      // Auto-select the latest message
      setSelectedId(mockMessages[streamIndex].id);
      setStreamIndex((i) => i + 1);
    }, streamIndex === 0 ? 600 : 2500);

    return () => clearTimeout(timer);
  }, [streamIndex]);

  const handleSubmit = useCallback((text: string) => {
    const newMsg: Message = {
      id: `user-${Date.now()}`,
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
  }, []);

  const selectedMessage = messages.find((m) => m.id === selectedId) ?? null;

  return (
    <div className="flex flex-col h-screen overflow-hidden bg-surface-0">
      <Navbar />
      <StatsBar messages={messages} />

      {/* Split View */}
      <div className="flex-1 flex min-h-0 mx-6 mb-6 gap-4">
        {/* LEFT — Chat */}
        <div className="w-[45%] flex flex-col rounded-2xl bg-surface-1 border border-border overflow-hidden">
          <div className="px-4 py-3 border-b border-border">
            <h2 className="text-sm font-bold text-text-primary">Live Chat Feed</h2>
            <p className="text-[11px] text-text-muted">
              {messages.length} message{messages.length !== 1 ? 's' : ''} · Streaming{streamIndex < mockMessages.length ? '...' : ' complete'}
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
                ? `Analyzing message from ${selectedMessage.sender}`
                : 'Select a message to begin'}
            </p>
          </div>
          <AnalysisPanel message={selectedMessage} />
        </div>
      </div>
    </div>
  );
}
