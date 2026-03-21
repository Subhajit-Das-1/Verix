import { useState, useRef } from 'react';
import { Send, Upload, FileText } from 'lucide-react';

interface ChatInputPanelProps {
  onSubmit: (text: string) => void;
}

export default function ChatInputPanel({ onSubmit }: ChatInputPanelProps) {
  const [value, setValue] = useState('');
  const fileRef = useRef<HTMLInputElement>(null);

  const handleSubmit = () => {
    const trimmed = value.trim();
    if (!trimmed) return;
    onSubmit(trimmed);
    setValue('');
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  const handleFile = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      const text = reader.result as string;
      if (text.trim()) onSubmit(text.trim());
    };
    reader.readAsText(file);
    e.target.value = '';
  };

  return (
    <div className="px-4 pt-4 pb-3 border-b border-border">
      <div className="flex items-end gap-2">
        <div className="flex-1 relative">
          <textarea
            id="chat-input"
            value={value}
            onChange={(e) => setValue(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Paste WhatsApp chat or message..."
            rows={2}
            className="w-full resize-none rounded-xl bg-surface-2 border border-border text-sm text-text-primary placeholder:text-text-muted px-4 py-3 pr-10 focus:outline-none focus:border-accent/50 focus:ring-1 focus:ring-accent/25 transition-all"
          />
        </div>

        <input
          ref={fileRef}
          type="file"
          accept=".txt"
          className="hidden"
          onChange={handleFile}
        />

        <button
          id="upload-btn"
          onClick={() => fileRef.current?.click()}
          className="shrink-0 w-10 h-10 rounded-xl bg-surface-2 border border-border flex items-center justify-center text-text-muted hover:text-text-secondary hover:border-border-light transition-colors"
          title="Upload .txt file"
        >
          <Upload className="w-4 h-4" />
        </button>

        <button
          id="send-btn"
          onClick={handleSubmit}
          disabled={!value.trim()}
          className="shrink-0 w-10 h-10 rounded-xl bg-accent text-white flex items-center justify-center hover:bg-accent-light disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
          title="Analyze"
        >
          <Send className="w-4 h-4" />
        </button>
      </div>

      <div className="flex items-center gap-1.5 mt-2 text-[11px] text-text-muted">
        <FileText className="w-3 h-3" />
        <span>Supports .txt files &middot; Press Enter to analyze</span>
      </div>
    </div>
  );
}
