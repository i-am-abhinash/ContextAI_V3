import { Home, Search, Folder, Trash2, Settings, MessageSquare } from 'lucide-react';
import type { ViewType } from '../App';

interface FloatingDockProps {
  currentView: ViewType;
  navigateTo: (view: ViewType) => void;
}

export default function FloatingDock({ currentView, navigateTo }: FloatingDockProps) {
  const items = [
    { id: 'dashboard', icon: Home, label: 'Home' },
    { id: 'search', icon: Search, label: 'Search' },
    { id: 'projects', icon: Folder, label: 'Workspaces' },
    { id: 'chat', icon: MessageSquare, label: 'Chat' },
    { id: 'cleanup', icon: Trash2, label: 'Cleanup' },
    { id: 'settings', icon: Settings, label: 'Settings' }
  ];

  return (
    <div className="fixed bottom-6 left-1/2 -translate-x-1/2 z-50">
      <div className="glass-dock px-4 py-3 rounded-full flex items-center gap-2">
        {items.map((item) => {
          const isActive = currentView === item.id || (item.id === 'projects' && currentView === 'projectWorkspace');
          const Icon = item.icon;
          
          return (
            <button
              key={item.id}
              onClick={() => navigateTo(item.id as ViewType)}
              className={`relative group px-4 py-2 rounded-full transition-all duration-300 flex flex-col items-center justify-center min-w-[64px]
                ${isActive ? 'text-indigo-400 bg-indigo-500/10' : 'text-zinc-400 hover:text-zinc-200 hover:bg-white/5'}`}
            >
              <Icon size={isActive ? 22 : 20} className={`transition-all duration-300 ${isActive ? 'scale-110' : 'group-hover:scale-110'}`} />
              
              {/* Tooltip on hover */}
              <div className="absolute -top-10 scale-0 group-hover:scale-100 transition-transform origin-bottom bg-zinc-800 text-zinc-200 text-xs py-1 px-3 rounded-lg whitespace-nowrap shadow-xl">
                {item.label}
              </div>
              
              {/* Active Dot */}
              {isActive && (
                <div className="absolute -bottom-1 w-1 h-1 bg-indigo-400 rounded-full animate-in zoom-in" />
              )}
            </button>
          );
        })}
      </div>
    </div>
  );
}
