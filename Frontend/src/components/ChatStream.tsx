import { useRef, useEffect } from 'react';
import type { Message } from '../types';
import MessageBubble from './MessageBubble';

interface ChatStreamProps {
  messages: Message[];
  selectedId: string | null;
  onSelect: (id: string) => void;
}

export default function ChatStream({ messages, selectedId, onSelect }: ChatStreamProps) {
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages.length]);

  return (
    <div className="flex-1 overflow-y-auto px-4 py-3 space-y-2">
      {messages.length === 0 && (
        <div className="flex items-center justify-center h-full text-text-muted text-sm">
          Messages will appear here as they stream in...
        </div>
      )}
      {messages.map((msg) => (
        <MessageBubble
          key={msg.id}
          message={msg}
          isSelected={selectedId === msg.id}
          onClick={() => onSelect(msg.id)}
        />
      ))}
      <div ref={endRef} />
    </div>
  );
}
