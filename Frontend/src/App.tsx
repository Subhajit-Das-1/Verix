import { useState, useCallback, useEffect } from 'react';
import { Users } from 'lucide-react';
import type { Message } from './types';
import Navbar from './components/Navbar';
import StatsBar from './components/StatsBar';
import AnalysisPanel from './components/AnalysisPanel';
import UserChat from './components/UserChat';

export default function App() {
  const [messagesByUser, setMessagesByUser] = useState<Record<string, Message[]>>({});
  // Store selected message per user so switching tabs also switches the analysis
  const [selectedByUser, setSelectedByUser] = useState<Record<string, Message | null>>({});

  const [activeUser, setActiveUser] = useState<string>(() => {
    const path = window.location.pathname.slice(1);
    return path ? path : 'user1';
  });

  useEffect(() => {
    const handlePopState = () => {
      const path = window.location.pathname.slice(1);
      setActiveUser(path ? path : 'user1');
    };
    window.addEventListener('popstate', handlePopState);
    return () => window.removeEventListener('popstate', handlePopState);
  }, []);

  // The currently displayed selected message is the one for the active user
  const selectedMessage = selectedByUser[activeUser] ?? null;

  const handleSelectMessage = useCallback((userId: string, msg: Message) => {
    setSelectedByUser(prev => ({
      ...prev,
      [userId]: msg
    }));
  }, []);

  const handleMessagesUpdate = useCallback((userId: string, messages: Message[]) => {
    setMessagesByUser(prev => ({
      ...prev,
      [userId]: messages
    }));
    
    // Always auto-select the latest message that has analysis,
    // so the analytics panel updates live as new messages arrive
    setSelectedByUser(prev => {
      // Find the latest message with completed analysis
      const latestAnalyzed = [...messages].reverse().find(m => m.analysis !== undefined && m.analysis !== null);
      if (latestAnalyzed) {
        return { ...prev, [userId]: latestAnalyzed };
      }
      // If no analyzed messages yet, pick the latest message
      if (messages.length > 0) {
        return { ...prev, [userId]: messages[messages.length - 1] };
      }
      return prev;
    });
  }, []);

  const defaultUsers = [
    { id: 'user1', name: 'User 1', avatar: 'U1' },
    { id: 'user2', name: 'User 2', avatar: 'U2' },
  ];

  // If someone goes to /user3, we still want to render them in the sidebar
  const users = defaultUsers.some(u => u.id === activeUser) 
    ? defaultUsers 
    : [...defaultUsers, { id: activeUser, name: `User ${activeUser.replace('user', '')}`, avatar: activeUser.slice(0, 2).toUpperCase() }];

  const activeUsersToRender = Array.from(new Set(users.map(u => u.id)));
  
  // The stats bar should reflect the currently active chat tab
  const currentMessages = messagesByUser[activeUser] || [];

  return (
    <div className="flex flex-col h-screen overflow-hidden bg-surface-0">
      <Navbar />
      <StatsBar messages={currentMessages} />

      {/* Main Layout: 3 Columns - Sidebar / Chat / Analysis */}
      <div className="flex-1 flex min-h-0 mx-6 mb-6 gap-4">
        
        {/* LEFT COLUMN — WhatsApp-style Sidebar */}
        <div className="w-64 flex flex-col rounded-2xl bg-surface-1 border border-border overflow-hidden shrink-0">
          <div className="px-5 py-4 border-b border-border bg-surface-2 flex items-center gap-2">
            <Users className="w-5 h-5 text-accent" />
            <h2 className="text-sm font-bold text-text-primary">Accounts</h2>
          </div>
          <div className="flex-1 overflow-y-auto p-2 space-y-1">
            {users.map((u) => (
              <button
                key={u.id}
                onClick={() => {
                  window.history.pushState({}, '', `/${u.id}`);
                  setActiveUser(u.id);
                }}
                className={`w-full flex items-center gap-3 px-3 py-3 rounded-xl text-left transition-all ${
                  activeUser === u.id 
                    ? 'bg-accent/10 border border-accent/20 text-accent cursor-default' 
                    : 'hover:bg-surface-2 text-text-secondary border border-transparent'
                }`}
              >
                <div className={`w-10 h-10 rounded-full flex items-center justify-center font-bold text-sm ${
                  activeUser === u.id ? 'bg-accent text-white' : 'bg-surface-base text-text-muted'
                }`}>
                  {u.avatar}
                </div>
                <div className="flex-1 overflow-hidden">
                  <h3 className={`text-sm font-semibold ${activeUser === u.id ? 'text-text-primary' : 'text-text-secondary'}`}>
                    {u.name}
                  </h3>
                  <p className="text-[11px] text-text-muted truncate">
                    Click to match {u.name}'s chat
                  </p>
                </div>
              </button>
            ))}
          </div>
        </div>

        {/* MIDDLE COLUMN — The Chat Interface for Active User */}
        {/* We keep all mounted but hide the inactive ones to maintain the WebSocket connection */}
        {activeUsersToRender.map((userId) => (
          <div key={userId} className={`flex-1 flex min-w-0 ${activeUser === userId ? '' : 'hidden'}`}>
            <UserChat 
              userId={userId} 
              selectedId={(selectedByUser[userId])?.id ?? null} 
              onSelectMessage={(msg) => handleSelectMessage(userId, msg)} 
              onMessagesUpdate={(messages) => handleMessagesUpdate(userId, messages)}
            />
          </div>
        ))}

        {/* RIGHT COLUMN — Analysis for Active User */}
        <div className="w-[350px] flex flex-col rounded-2xl bg-surface-1 border border-border overflow-hidden shrink-0">
          <div className="px-5 py-4 border-b border-border bg-surface-2">
            <h2 className="text-sm font-bold text-text-primary">Risk Analysis</h2>
            <p className="text-[11px] text-text-muted mt-1">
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

