import { Home, Folder, Search, Trash2, Settings, Mail } from 'lucide-react';
import type { ViewType } from '../App';

interface SidebarProps {
  currentView: ViewType;
  navigateTo: (view: ViewType) => void;
  gmailConnected: boolean;
}

export default function Sidebar({ currentView, navigateTo, gmailConnected }: SidebarProps) {
  const navItems: { id: ViewType; label: string; icon: any }[] = [
    { id: 'dashboard', label: 'Dashboard', icon: Home },
    { id: 'projects', label: 'Workspaces', icon: Folder },
    { id: 'search', label: 'Search', icon: Search },
    { id: 'cleanup', label: 'Cleanup', icon: Trash2 },
  ];

  return (
    <aside className="w-64 border-r border-zinc-800 bg-[#0A0A0B] flex flex-col shrink-0">
      <div className="p-6">
        <h1 className="text-xl font-bold tracking-tight text-zinc-100 flex items-center gap-2">
          <div className="w-8 h-8 rounded-xl bg-indigo-600 flex items-center justify-center text-white shadow-[0_0_15px_rgba(99,102,241,0.3)]">
            <span className="font-bold text-sm">C</span>
          </div>
          ContextAI
        </h1>
      </div>

      <nav className="flex-1 px-4 space-y-1 mt-4">
        {navItems.map(item => {
          const Icon = item.icon;
          const isActive = currentView === item.id || (item.id === 'projects' && currentView === 'projectWorkspace');
          
          return (
            <button
              key={item.id}
              onClick={() => navigateTo(item.id)}
              className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-all duration-200 ${
                isActive 
                  ? 'bg-indigo-500/10 text-indigo-400' 
                  : 'text-zinc-400 hover:bg-[#141416] hover:text-zinc-200'
              }`}
            >
              <Icon size={18} className={isActive ? 'text-indigo-400' : 'text-zinc-500'} />
              {item.label}
            </button>
          );
        })}
      </nav>

      <div className="px-4 mb-4">
        <button
          onClick={() => navigateTo('settings')}
          className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-all duration-200 ${
            currentView === 'settings' 
              ? 'bg-indigo-500/10 text-indigo-400' 
              : 'text-zinc-400 hover:bg-[#141416] hover:text-zinc-200'
          }`}
        >
          <Settings size={18} className={currentView === 'settings' ? 'text-indigo-400' : 'text-zinc-500'} />
          Settings
        </button>
      </div>
      
      <div className="p-4 border-t border-zinc-800 bg-[#0A0A0B]">
        <div className="flex items-center justify-between px-2">
          <div className="flex items-center gap-2 text-xs font-medium text-zinc-500">
            <Mail size={14} className="text-zinc-500" /> {gmailConnected ? "Inbox Synced" : "Inbox Disconnected"}
          </div>
          {gmailConnected ? (
            <div className="w-1.5 h-1.5 rounded-full bg-emerald-500 shadow-[0_0_8px_rgba(16,185,129,0.5)]"></div>
          ) : (
            <div className="w-1.5 h-1.5 rounded-full bg-zinc-600"></div>
          )}
        </div>
      </div>
    </aside>
  );
}
