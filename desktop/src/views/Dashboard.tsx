import { useState, useEffect } from 'react';
import { Search, Folder, Mail, MessageSquare, ChevronRight, Sparkles, Clock, File, ShieldAlert, FolderOpen, ExternalLink } from 'lucide-react';
import { revealInFolder, openFile } from '../utils/shell';
import type { ViewType } from '../App';

interface DashboardProps {
  navigateTo: (view: ViewType, projectId?: number) => void;
}

export default function Dashboard({ navigateTo }: DashboardProps) {
  const [data, setData] = useState<any>(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState<any[]>([]);
  const [isSearching, setIsSearching] = useState(false);

  useEffect(() => {
    fetch('http://127.0.0.1:8000/api/contexts')
      .then(res => res.json())
      .then(json => {
         setData({
           today: json.today || [],
           projects: json.contexts || [],
           upcoming: json.upcoming || [],
           flagged: json.flagged || [],
           connections: { gmail_connected: false, watched_folders: [] }
         });
      })
      .catch(err => {
        setData({
          today: [],
          projects: [],
          upcoming: [],
          flagged: [],
          connections: { gmail_connected: false, watched_folders: [] }
        });
      });
  }, []);

  useEffect(() => {
    const timer = setTimeout(() => {
      if (searchQuery.trim().length > 2) {
        setIsSearching(true);
        fetch('http://127.0.0.1:8000/api/search', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ query: searchQuery })
        })
          .then(res => res.json())
          .then(data => {
            setSearchResults(data.results || []);
            setIsSearching(false);
          })
          .catch(() => setIsSearching(false));
      } else {
        setSearchResults([]);
        setIsSearching(false);
      }
    }, 300);
    return () => clearTimeout(timer);
  }, [searchQuery]);

  if (!data) return <div className="p-8 flex justify-center items-center h-full"><div className="w-8 h-8 border-4 border-indigo-500 border-t-transparent rounded-full animate-spin"></div></div>;

  return (
    <div className="flex flex-col h-full animate-in fade-in duration-500 w-full max-w-5xl mx-auto">
      
      {/* Search Hero Section */}
      <div className="flex flex-col items-center justify-center pt-8 md:pt-16 pb-12 w-full">
        <h1 className="text-4xl md:text-5xl font-bold tracking-tight text-transparent bg-clip-text bg-gradient-to-r from-zinc-100 to-zinc-400 mb-8 text-center">
          Good Afternoon, Abhinash 👋
        </h1>
        
        <div className="relative w-full max-w-2xl group">
          <div className="absolute inset-0 bg-gradient-to-r from-indigo-500 to-purple-500 rounded-2xl blur opacity-20 group-hover:opacity-40 transition duration-500"></div>
          <div className="relative flex items-center glass-card rounded-2xl p-2 px-5 shadow-2xl">
            <Search className="text-indigo-400 mr-3" size={24} />
            <input 
              type="text" 
              placeholder="Search emails, files, projects or ask AI..."
              className="w-full bg-transparent border-none outline-none text-zinc-100 placeholder-zinc-500 text-lg py-3"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
            />
            {isSearching && <div className="w-5 h-5 border-2 border-indigo-500 border-t-transparent rounded-full animate-spin ml-3"></div>}
          </div>
        </div>
      </div>

      {/* Dynamic Search Results */}
      {searchQuery.trim().length > 2 ? (
        <div className="w-full max-w-4xl mx-auto mt-2 animate-in slide-in-from-top-4 fade-in duration-300">
          <div className="glass-panel rounded-3xl p-8">
            <h3 className="text-sm font-medium uppercase tracking-wide text-zinc-400 mb-6 flex items-center gap-2">
              <Sparkles size={16} className="text-indigo-400" /> Search Results
            </h3>
            {searchResults.length === 0 && !isSearching ? (
               <p className="text-zinc-500 text-center py-8">No results found for "{searchQuery}"</p>
            ) : (
              <div className="space-y-4">
                {searchResults.map(result => (
                  <div key={result.id} className="glass-card p-5 rounded-2xl flex items-start gap-4 group">
                    <div className={`p-3 rounded-xl flex items-center justify-center shrink-0 ${result.type === 'email' ? 'bg-blue-500/10 text-blue-400' : 'bg-orange-500/10 text-orange-400'}`}>
                      {result.type === 'email' ? <Mail size={18}/> : <File size={18}/>}
                    </div>
                    <div className="flex-1">
                      <div className="flex justify-between items-center mb-1">
                        <div className="flex items-center gap-2">
                          <h4 className="font-semibold text-zinc-100">{result.title}</h4>
                          {result.matched_via && (
                            <span className={`px-2 py-0.5 rounded-md text-[10px] font-medium uppercase tracking-wider ${
                              result.matched_via === 'filename' ? 'bg-indigo-500/20 text-indigo-400' :
                              result.matched_via === 'semantic' ? 'bg-emerald-500/20 text-emerald-400' :
                              'bg-zinc-800 text-zinc-400'
                            }`}>
                              {result.matched_via} match
                            </span>
                          )}
                        </div>
                        <span className="text-xs font-medium text-zinc-500">{result.date}</span>
                      </div>
                      <div className="flex flex-col gap-2 mb-2">
                          {result.context_name && result.context_name !== 'Unknown Context' && (
                              <div className="flex items-center gap-1.5 text-[11px] uppercase tracking-wider text-indigo-400 font-bold mt-1">
                                  <FolderOpen size={12} /> {result.context_name}
                              </div>
                          )}
                          {result.snippet && (
                              <p className="text-xs text-zinc-400 line-clamp-2 leading-relaxed bg-black/40 p-3 rounded-xl border border-white/5 font-mono break-all">
                                  {result.snippet}
                              </p>
                          )}
                      </div>
                    </div>
                    <div className="self-center opacity-0 group-hover:opacity-100 transition-opacity ml-4 flex gap-2 shrink-0">
                      {result.source && result.type === 'file' && (
                          <>
                              <button onClick={(e) => { e.stopPropagation(); revealInFolder(result.source); }} className="p-2 hover:bg-zinc-800 rounded-md text-zinc-400 hover:text-indigo-400" title="Reveal in folder">
                                  <FolderOpen size={18} />
                              </button>
                              <button onClick={(e) => { e.stopPropagation(); openFile(result.source); }} className="p-2 hover:bg-zinc-800 rounded-md text-zinc-400 hover:text-indigo-400" title="Open file">
                                  <ExternalLink size={18} />
                              </button>
                          </>
                      )}
                      <ChevronRight size={20} className="text-zinc-500 self-center ml-2" />
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      ) : (
        /* Asymmetric Bento Box Layout */
        <div className="grid grid-cols-1 md:grid-cols-12 gap-6 w-full animate-in fade-in zoom-in-95 duration-500 delay-100">
          
          {/* Workspaces Hero (Takes up 8 columns) */}
          <div className="md:col-span-8 flex flex-col gap-6">
            <div className="glass-panel rounded-3xl p-8 flex-1 flex flex-col">
              <div className="flex items-center justify-between mb-8">
                <h2 className="text-xl font-semibold tracking-tight flex items-center gap-2">
                  <Folder className="text-indigo-400" size={20} /> Active Workspaces
                </h2>
                <button onClick={() => navigateTo('projects')} className="text-sm font-medium text-zinc-400 hover:text-zinc-200 flex items-center gap-1 transition-colors">
                  View All <ChevronRight size={16} />
                </button>
              </div>
              
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 flex-1">
                {data.projects.slice(0, 4).map((project: any) => {
                  return (
                    <div 
                      key={project.id} 
                      onClick={() => navigateTo('projectWorkspace', project.id)}
                      className="glass-card rounded-2xl p-4 cursor-pointer group flex flex-col transition-all hover:bg-white/5"
                    >
                      {/* Workspace Title & Icon */}
                      <div className="flex justify-between items-start mb-2">
                        <h3 className="text-base font-semibold text-zinc-100 group-hover:text-indigo-400 transition-colors leading-tight line-clamp-1">
                          {project.name}
                        </h3>
                      </div>
                      
                      {/* AI Summary - 1 line */}
                      <div className="flex items-center gap-1.5 mb-4">
                        <Sparkles size={12} className="text-purple-400 shrink-0" />
                        <p className="text-xs text-zinc-400 line-clamp-1">
                          {project.state === 'MERGED' ? 'Evolved Context' : 'New Context'}
                        </p>
                      </div>

                      {/* Source Counts */}
                      <div className="flex items-center gap-3 mb-4">
                        <div className="flex items-center gap-1.5 text-xs font-medium text-blue-400 bg-blue-500/10 px-2 py-1 rounded-md border border-blue-500/10">
                          <File size={12} /> State: {project.state}
                        </div>
                      </div>

                      {/* Deadline & Last Updated */}
                      <div className="mt-auto pt-3 border-t border-white/5 flex items-center justify-between text-[11px] text-zinc-500 font-medium">
                        <div className="flex items-center gap-1">
                          <Clock size={12} /> Just now
                        </div>
                      </div>
                    </div>
                  );
                })}
                {data.projects.length === 0 && (
                  <div className="col-span-2 py-8 text-center text-zinc-500 flex flex-col items-center justify-center h-full">
                     No active workspaces. ContextAI will automatically group your related projects here.
                  </div>
                )}
              </div>
            </div>
            
            {/* Context Intelligence Panel */}
            <div className="glass-panel rounded-3xl p-8">
               <h2 className="text-lg font-semibold tracking-tight mb-5 flex items-center gap-2 text-zinc-100">
                  <Sparkles className="text-purple-400" size={18} /> Context Intelligence
               </h2>
               <div className="space-y-4">
                 <div className="flex items-start gap-3 text-sm">
                   <div className="w-1.5 h-1.5 rounded-full bg-purple-400 mt-2 shrink-0 shadow-[0_0_8px_rgba(192,132,252,0.6)]" />
                   <p className="text-zinc-300 leading-relaxed">Your <span className="font-semibold text-white">ACADESK</span> presentation has been successfully grouped with its related assets.</p>
                 </div>
                 <div className="flex items-start gap-3 text-sm">
                   <div className="w-1.5 h-1.5 rounded-full bg-amber-400 mt-2 shrink-0 shadow-[0_0_8px_rgba(251,191,36,0.6)]" />
                   <p className="text-zinc-300 leading-relaxed">Found 3 duplicate certificates in your local files.</p>
                 </div>
                 <div className="flex items-start gap-3 text-sm">
                   <div className="w-1.5 h-1.5 rounded-full bg-blue-400 mt-2 shrink-0 shadow-[0_0_8px_rgba(96,165,250,0.6)]" />
                   <p className="text-zinc-300 leading-relaxed">Resume hasn't been updated since last year. Consider updating it for your upcoming applications.</p>
                 </div>
               </div>
            </div>
          </div>

          {/* Right Column: What Matters Now & Alerts (4 columns) */}
          <div className="md:col-span-4 flex flex-col gap-6">
            
            {/* What Matters Now */}
            <div className="glass-panel rounded-3xl p-8 flex-1">
              <h2 className="text-lg font-semibold tracking-tight mb-6 flex items-center gap-2 text-zinc-100">
                <Clock className="text-amber-400" size={18} /> What Matters Now
              </h2>
              <div className="space-y-5">
                {data.today.slice(0, 4).map((item: any) => (
                  <div key={item.id} className="border-b border-white/5 pb-5 last:border-0 last:pb-0">
                    <div className="flex justify-between items-start mb-2">
                      <span className="text-[10px] uppercase font-bold tracking-wider text-indigo-400">{item.category}</span>
                      <span className="text-[11px] font-semibold text-amber-500 bg-amber-500/10 px-2 py-0.5 rounded-md">{item.days_remaining}d left</span>
                    </div>
                    <h4 className="text-sm font-medium text-zinc-100 leading-relaxed">{item.title}</h4>
                  </div>
                ))}
                {data.today.length === 0 && <p className="text-zinc-500 text-sm">All caught up.</p>}
              </div>
            </div>

            {/* Security Alerts */}
            {data.flagged.length > 0 && (
              <div className="glass-panel !bg-red-500/5 !border-red-500/20 rounded-3xl p-8">
                <h2 className="text-lg font-semibold tracking-tight mb-5 flex items-center gap-2 text-red-400">
                  <ShieldAlert size={18} /> Review Required
                </h2>
                <div className="space-y-4">
                  {data.flagged.map((item: any) => (
                    <div key={item.id} className="border-b border-red-500/10 pb-4 last:border-0 last:pb-0">
                      <h4 className="text-sm font-medium text-red-300 mb-1">{item.title}</h4>
                      <p className="text-xs text-red-300/70 leading-relaxed">{item.reason}</p>
                    </div>
                  ))}
                </div>
              </div>
            )}
            
            {/* Priority Communications */}
            {data.upcoming.length > 0 && (
              <div className="glass-panel rounded-3xl p-8 mt-6">
                <h2 className="text-lg font-semibold tracking-tight mb-5 flex items-center gap-2 text-indigo-400">
                  <Mail size={18} /> Priority Communications
                </h2>
                <div className="space-y-4">
                  {data.upcoming.map((item: any) => (
                    <div key={item.id} className="border-b border-white/5 pb-4 last:border-0 last:pb-0 flex flex-col">
                      <div className="flex justify-between items-start mb-1">
                        <h4 className="text-sm font-medium text-zinc-100 line-clamp-1">{item.title}</h4>
                        {item.importance_score >= 0.8 ? (
                           <span className="text-[10px] font-bold tracking-wider uppercase bg-red-500/20 text-red-400 px-2 py-0.5 rounded ml-2 whitespace-nowrap">High Priority</span>
                        ) : item.importance_score >= 0.5 ? (
                           <span className="text-[10px] font-bold tracking-wider uppercase bg-amber-500/20 text-amber-400 px-2 py-0.5 rounded ml-2 whitespace-nowrap">Medium</span>
                        ) : null}
                      </div>
                      <div className="flex justify-between items-center mt-1">
                        <span className="text-[11px] text-zinc-500">{item.time}</span>
                        <span 
                          onClick={() => {
                            let url = 'https://mail.google.com/mail/u/0/#inbox';
                            if (item.external_id) {
                              url += `/${item.external_id}`;
                            } else if (item.title) {
                              url = `https://mail.google.com/mail/u/0/#search/${encodeURIComponent(item.title)}`;
                            }
                            fetch('http://127.0.0.1:8000/api/open-url', {
                              method: 'POST',
                              headers: { 'Content-Type': 'application/json' },
                              body: JSON.stringify({ url })
                            }).catch(console.error);
                          }}
                          className="text-[11px] text-indigo-400 font-medium cursor-pointer hover:underline"
                        >
                          {item.action}
                        </span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
            
          </div>
        </div>
      )}
    </div>
  );
}
