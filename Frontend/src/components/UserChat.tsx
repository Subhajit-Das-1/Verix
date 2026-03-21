import { useState, useEffect, useCallback, useRef } from 'react';
import type { Message, Analysis } from '../types';
import ChatStream from './ChatStream';
import ChatInputPanel from './ChatInputPanel';

interface UserChatProps {
  userId: string;
  selectedId: string | null;
  onSelectMessage: (msg: Message) => void;
  onMessagesUpdate?: (messages: Message[]) => void;
}

export default function UserChat({ userId, selectedId, onSelectMessage, onMessagesUpdate }: UserChatProps) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isConnected, setIsConnected] = useState(false);
  const ws = useRef<WebSocket | null>(null);

  // Store callback in a ref so we always call the latest version
  // WITHOUT putting it in useEffect deps (which would cause infinite loops)
  const onMessagesUpdateRef = useRef(onMessagesUpdate);
  onMessagesUpdateRef.current = onMessagesUpdate;

  useEffect(() => {
    const socket = new WebSocket(`ws://127.0.0.1:8000/ws/chat/room_${userId}/${userId}`);
    ws.current = socket;

    socket.onopen = () => setIsConnected(true);

    socket.onmessage = (event) => {
      const data = JSON.parse(event.data);
      let reactAnalysis: Analysis | undefined = undefined;
      
      if (data.analysis) {
        reactAnalysis = {
          fearSignal: data.analysis.fear_signal,
          misinfoRisk: data.analysis.misinformation_risk,
          claimType: data.analysis.claim_type,
          politicalBias: data.analysis.political_bias,
          riskScore: data.analysis.risk_score * 100,
          explanations: data.analysis.explanation ? [data.analysis.explanation] : [],
          correctiveInfo: []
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
        analysis: reactAnalysis as any
      };
      
      if (!reactAnalysis) {
          parsedMessage.analysis = undefined as any;
      }

      setMessages((prev) => {
        const existingIdx = prev.findIndex(m => m.id === parsedMessage.id);
        let newMessages;
        if (existingIdx !== -1) {
          newMessages = [...prev];
          newMessages[existingIdx] = parsedMessage;
        } else {
          newMessages = [...prev, parsedMessage];
        }
        return newMessages;
      });
    };

    socket.onclose = () => setIsConnected(false);

    return () => socket.close();
  }, [userId]);

  // Notify parent of message changes — use ref to avoid infinite loop
  useEffect(() => {
    onMessagesUpdateRef.current?.(messages);
  }, [messages]);

  const handleSubmit = useCallback((text: string) => {
    if (ws.current && ws.current.readyState === WebSocket.OPEN) {
      ws.current.send(JSON.stringify({ text }));
    }
  }, []);

  return (
    <div className="flex-1 flex flex-col rounded-2xl bg-surface-1 border border-border overflow-hidden min-w-[280px]">
      <div className="px-4 py-3 border-b border-border flex justify-between items-center">
        <div>
          <h2 className="text-sm font-bold text-text-primary">Live Chat - {userId}</h2>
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
              {userId}
            </span>
        </div>
      </div>
      <ChatStream
        messages={messages}
        selectedId={selectedId}
        onSelect={(id) => {
          const msg = messages.find(m => m.id === id);
          if (msg) onSelectMessage(msg);
        }}
      />
      <ChatInputPanel onSubmit={handleSubmit} />
    </div>
  );
}

