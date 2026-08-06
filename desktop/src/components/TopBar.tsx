import { useState } from 'react';
import { Bell, Search, User, LogOut, Settings as SettingsIcon } from 'lucide-react';
import type { ViewType } from '../App';

interface TopBarProps {
  navigateTo: (view: ViewType) => void;
  searchQuery: string;
  setSearchQuery: (query: string) => void;
  gmailConnected: boolean;
}

export default function TopBar({ navigateTo, searchQuery, setSearchQuery, gmailConnected }: TopBarProps) {
  const [isProfileOpen, setIsProfileOpen] = useState(false);

  const handleSearchKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter') {
      navigateTo('search');
    }
  };

  return (
    <header className="h-16 bg-[#0A0A0B]/80 backdrop-blur-md flex items-center justify-between px-8 sticky top-0 z-10">
      <div className="flex-1 max-w-xl">
        <div className="relative group">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-zinc-500 group-focus-within:text-indigo-500 transition-colors" size={18} />
          <input 
            type="text" 
            placeholder="Search projects, emails, or files..." 
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            onKeyDown={handleSearchKeyDown}
            className="w-full bg-[#141416] border border-transparent rounded-full pl-10 pr-4 py-2 text-sm focus:ring-1 focus:ring-indigo-500/50 transition-all outline-none text-zinc-100 placeholder-zinc-500"
          />
        </div>
      </div>
      
      <div className="flex items-center gap-4 ml-4">
        <button className="relative p-2 text-zinc-500 hover:text-zinc-100 transition-colors rounded-full hover:bg-[#1C1C1F]">
          <Bell size={20} />
          <span className="absolute top-1 right-1 w-2 h-2 rounded-full bg-indigo-500 border-2 border-[#0A0A0B]"></span>
        </button>
        <div className="relative">
          <div 
            onClick={() => setIsProfileOpen(!isProfileOpen)}
            className="w-8 h-8 rounded-full bg-[#1C1C1F] border border-zinc-800 flex items-center justify-center text-zinc-300 font-medium text-sm cursor-pointer hover:bg-zinc-800 transition-all"
          >
            <User size={16} />
          </div>
          
          {isProfileOpen && (
            <div className="absolute right-0 mt-3 w-56 bg-[#141416] rounded-xl shadow-2xl shadow-black/50 border border-zinc-800 py-2 z-50 animate-in fade-in slide-in-from-top-2 duration-150">
              <div className="px-4 py-2 border-b border-zinc-800 mb-1">
                <p className="text-xs font-semibold text-zinc-500 uppercase tracking-wider mb-1">Account</p>
                <p className="text-sm font-medium text-zinc-200 truncate">
                  {gmailConnected ? "Connected (Gmail)" : "Not signed in"}
                </p>
              </div>
              
              <button 
                onClick={() => { navigateTo('settings'); setIsProfileOpen(false); }}
                className="w-full text-left px-4 py-2 text-sm text-zinc-300 hover:bg-[#1C1C1F] hover:text-indigo-400 flex items-center gap-2 transition-colors"
              >
                <SettingsIcon size={16} /> Settings
              </button>
              
              <button 
                onClick={() => setIsProfileOpen(false)}
                className="w-full text-left px-4 py-2 text-sm text-zinc-300 hover:bg-[#1C1C1F] hover:text-red-400 flex items-center gap-2 transition-colors"
              >
                <LogOut size={16} /> Log out
              </button>
            </div>
          )}
        </div>
      </div>
    </header>
  );
}
