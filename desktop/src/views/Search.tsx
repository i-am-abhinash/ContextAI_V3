import { useState, useEffect } from 'react';
import { Search as SearchIcon, File, Mail, ChevronRight, FolderOpen, ExternalLink } from 'lucide-react';
import { revealInFolder, openFile } from '../utils/shell';
import type { ViewType } from '../App';

interface SearchProps {
  navigateTo: (view: ViewType, projectId?: any) => void;
  query: string;
  setQuery: (q: string) => void;
}

export default function Search({ navigateTo, query, setQuery }: SearchProps) {
  const [results, setResults] = useState<any[]>([]);

  useEffect(() => {
    const timer = setTimeout(() => {
      if (query.trim().length > 0) {
        handleSearch();
      }
    }, 300);
    return () => clearTimeout(timer);
  }, [query]);

  const handleSearch = () => {
    fetch('http://127.0.0.1:8000/api/search', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query })
    })
      .then(res => res.json())
      .then(data => {
        setResults(data.results || []);
      })
      .catch(e => console.error("Search error", e));
  };

  return (
    <div className="flex flex-col h-full animate-in fade-in duration-300">
      <header className="mb-8 flex justify-between items-end">
        <div className="w-full">
          <h2 className="text-3xl font-semibold tracking-tight text-zinc-100">Search</h2>
          <p className="text-sm font-medium uppercase tracking-wide text-zinc-500 mt-2">Find anything across your projects, emails, and files.</p>
        </div>
      </header>

      <div className="mb-8">
        <div className="relative">
          <SearchIcon className="absolute left-4 top-1/2 -translate-y-1/2 text-zinc-500" size={20} />
          <input 
            type="text" 
            placeholder="What are you looking for?" 
            value={query}
            onChange={e => setQuery(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && handleSearch()}
            className="w-full bg-[#141416] border border-zinc-800 rounded-xl pl-12 pr-4 py-4 text-base focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 transition-all outline-none text-zinc-100 placeholder-zinc-500 shadow-sm"
          />
        </div>
      </div>

      <div className="flex-1">
        {results.length > 0 && (
          <div className="space-y-4">
            <h3 className="text-sm font-medium uppercase tracking-wide text-zinc-500 mb-4">{results.length} Results</h3>
            {results.map(result => (
              <div key={result.id} onClick={() => result.type === 'context' && navigateTo('workspace', result.id)} className={`bg-[#141416] rounded-2xl p-5 hover:bg-[#1C1C1F] transition-colors duration-200 flex items-start gap-4 cursor-pointer group ${result.type === 'context' ? 'border border-indigo-500/30 bg-indigo-900/10 shadow-[0_0_15px_rgba(99,102,241,0.1)]' : ''}`}>
                <div className="w-10 h-10 rounded-lg bg-[#1C1C1F] border border-zinc-800 flex items-center justify-center mt-1 shrink-0">
                  {result.type === 'context' ? <FolderOpen size={18} className="text-indigo-400" /> : result.type === 'email' ? <Mail size={18} className="text-blue-400" /> : <File size={18} className="text-orange-400" />}
                </div>
                
                <div className="flex-1">
                    <div className="flex justify-between items-start mb-1">
                      <div className="flex items-center gap-2">
                        <h4 className="text-base font-medium text-zinc-100 group-hover:text-indigo-400 transition-colors">{result.title}</h4>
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
                      <span className="text-xs text-zinc-500 whitespace-nowrap ml-4">{result.date}</span>
                    </div>
                    <div className="flex flex-col gap-2 mb-2">
                        {result.context_name && result.context_name !== 'Unknown Context' && (
                            <div className="flex items-center gap-1.5 text-[11px] uppercase tracking-wider text-indigo-400 font-bold">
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
                
                <div className="self-center opacity-0 group-hover:opacity-100 transition-opacity ml-4 flex gap-2">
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
        
        {results.length === 0 && query.length > 0 && (
          <div className="bg-[#141416] rounded-2xl p-12 text-center">
            <p className="text-zinc-400 font-medium text-sm">No results found for "{query}"</p>
          </div>
        )}
      </div>
    </div>
  );
}
