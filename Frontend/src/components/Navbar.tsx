import { Shield, Activity, Zap, Sun, Moon, Wifi, WifiOff } from 'lucide-react';
import { useTheme } from '../context/ThemeContext';
import type { WSStatus } from '../services/api';

interface NavbarProps {
  wsStatus: WSStatus;
}

export default function Navbar({ wsStatus }: NavbarProps) {
  const { theme, toggle } = useTheme();

  const statusConfig: Record<WSStatus, { icon: typeof Wifi; label: string; color: string }> = {
    connected: { icon: Wifi, label: 'Live', color: 'text-risk-low' },
    connecting: { icon: Activity, label: 'Connecting...', color: 'text-risk-medium' },
    disconnected: { icon: WifiOff, label: 'Demo Mode', color: 'text-text-muted' },
  };

  const status = statusConfig[wsStatus];
  const StatusIcon = status.icon;

  return (
    <nav className="flex items-center justify-between px-6 py-3 border-b border-border bg-surface-1/80 backdrop-blur-md sticky top-0 z-50">
      {/* Left — Brand */}
      <div className="flex items-center gap-3">
        <div className="w-9 h-9 rounded-lg bg-accent/20 flex items-center justify-center">
          <Shield className="w-5 h-5 text-accent-light" />
        </div>
        <div>
          <h1 className="text-lg font-bold text-text-primary tracking-tight leading-none">
            Verix
          </h1>
          <p className="text-[11px] text-text-muted font-medium tracking-wide">
            Real-time Risk Intelligence for Social Content
          </p>
        </div>
      </div>

      {/* Right — Status + Theme Toggle */}
      <div className="flex items-center gap-3">
        <div className={`flex items-center gap-1.5 text-xs ${status.color}`}>
          <StatusIcon className={`w-3.5 h-3.5 ${wsStatus === 'connected' ? 'animate-pulse' : ''}`} />
          <span>{status.label}</span>
        </div>
        <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-surface-3 text-xs text-text-secondary">
          <Zap className="w-3.5 h-3.5 text-accent-light" />
          <span>AI Engine {wsStatus === 'connected' ? 'Active' : 'Mock'}</span>
        </div>
        <button
          id="theme-toggle"
          onClick={toggle}
          className="w-9 h-9 rounded-lg bg-surface-3 border border-border flex items-center justify-center text-text-secondary hover:text-text-primary hover:border-border-light transition-colors cursor-pointer"
          title={`Switch to ${theme === 'dark' ? 'light' : 'dark'} mode`}
        >
          {theme === 'dark' ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
        </button>
      </div>
    </nav>
  );
}
