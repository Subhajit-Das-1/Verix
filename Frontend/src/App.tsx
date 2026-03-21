import { useState, useEffect, useCallback, useRef } from 'react';
import type { Message, Analysis } from './types';
import Navbar from './components/Navbar';
import StatsBar from './components/StatsBar';
import ChatInputPanel from './components/ChatInputPanel';
import ChatStream from './components/ChatStream';
import AnalysisPanel from './components/AnalysisPanel';

export default function App() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [isConnected, setIsConnected] = useState(false);
  
  // Extract user ID from URL path (e.g., /user1). Default to 'guest' if root.
  const path = window.location.pathname.slice(1);
  const userId = path ? path : 'guest';
  
  const ws = useRef<WebSocket | null>(null);

  useEffect(() => {
    // Connect to global chat room as the specific user
    const socket = new WebSocket(`ws://127.0.0.1:8000/ws/chat/global/${userId}`);
    ws.current = socket;

    socket.onopen = () => {
      setIsConnected(true);
    };

    socket.onmessage = (event) => {
      const data = JSON.parse(event.data);
      
      // Adapt Python snake_case to React camelCase
      let reactAnalysis: Analysis | undefined = undefined;
      
      if (data.analysis) {
        reactAnalysis = {
          fearSignal: data.analysis.fear_signal,
          misinfoRisk: data.analysis.misinformation_risk,
          claimType: data.analysis.claim_type,
          politicalBias: data.analysis.political_bias,
          riskScore: data.analysis.risk_score * 100, // if backend yields 0-1, scale to 0-100
          explanations: data.analysis.explanation ? [data.analysis.explanation] : [],
          correctiveInfo: [] // backend doesn't provide this currently, keeping it empty array
        };
      }

      const parsedMessage: Message = {
        id: data.id,
        sender: data.sender,
        text: data.text,
        timestamp: new Date(data.timestamp).toLocaleTimeString('en-US', {
            hour: 'numeric',
            minute: '2-digit',
            hour12: true,
        }),
        analysis: reactAnalysis as any // Use as any or leave undefined if null
      };
      
      if (!reactAnalysis) {
          // It's a raw unanalyzed message — wait for analysis
          // We cast undefined as any to bypass strict type here temporarily
          parsedMessage.analysis = undefined as any;
      }

      setMessages((prev) => {
        // If message already exists (from initial raw broadcast), replace it with the analyzed one
        const existingIdx = prev.findIndex(m => m.id === parsedMessage.id);
        if (existingIdx !== -1) {
          const newMessages = [...prev];
          newMessages[existingIdx] = parsedMessage;
          return newMessages;
        }
        
        // Otherwise append new message
        return [...prev, parsedMessage];
      });

      // Auto-select if it's new
      setSelectedId((currentSelected) => currentSelected === null ? parsedMessage.id : currentSelected);
    };

    socket.onclose = () => {
      console.log("WebSocket connection closed.");
      setIsConnected(false);
    };

    return () => {
      socket.close();
    };
  }, [userId]);

  const handleSubmit = useCallback((text: string) => {
    if (ws.current && ws.current.readyState === WebSocket.OPEN) {
      ws.current.send(JSON.stringify({ text }));
      // Do NOT setMessages locally — the server will echo the broadcast immediately
    } else {
      console.error("WebSocket is not connected.");
    }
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
          <div className="px-4 py-3 border-b border-border flex justify-between items-center">
            <div>
              <h2 className="text-sm font-bold text-text-primary">Live Chat Feed</h2>
              <p className="text-[11px] text-text-muted">
                {messages.length} message{messages.length !== 1 ? 's' : ''}
              </p>
            </div>
            <div className="flex items-center gap-2">
                <span className="relative flex h-2 w-2">
                  {isConnected ? (
                      <>
                        <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                        <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-500"></span>
                      </>
                  ) : (
                      <span className="relative inline-flex rounded-full h-2 w-2 bg-red-500"></span>
                  )}
                </span>
                <span className="text-xs font-mono text-text-muted border border-border px-2 py-1 rounded bg-surface-base">
                  Logged in as <span className="text-brand-base font-bold">{userId}</span>
                </span>
            </div>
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
