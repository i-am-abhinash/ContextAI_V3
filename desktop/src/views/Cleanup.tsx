import { useState, useEffect } from 'react';
import { Trash2, File, Mail, CheckCircle2, Archive, ExternalLink, FolderOpen } from 'lucide-react';
import { revealInFolder, openFile } from '../utils/shell';

export default function Cleanup() {
  const [items, setItems] = useState<any[]>([]);
  const [revealedIds, setRevealedIds] = useState<Set<string>>(new Set());

  useEffect(() => {
    fetch('http://127.0.0.1:8000/api/cleanup')
      .then(res => res.json())
      .then(data => setItems(data.items || []))
      .catch(err => console.error("Error fetching cleanup items:", err));
  }, []);

  const handleAction = async (groupId: string, copyId: string, action: 'keep' | 'archive' | 'delete') => {
    try {
      const res = await fetch('http://127.0.0.1:8000/api/cleanup/' + action, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ko_ids: [copyId] })
      });
      if (res.ok) {
        setItems(prevItems => {
          const newItems = [...prevItems];
          const groupIndex = newItems.findIndex(g => g.id === groupId);
          if (groupIndex > -1) {
            newItems[groupIndex].copies = newItems[groupIndex].copies.filter((c: any) => c.ko_id !== copyId);
            if (newItems[groupIndex].copies.length <= 1) {
              // Group is resolved
              newItems.splice(groupIndex, 1);
            }
          }
          return newItems;
        });
      }
    } catch (e) {
      console.error(e);
    }
  };

  const handleReveal = (path: string, ko_id: string) => {
    revealInFolder(path);
    setRevealedIds(prev => new Set(prev).add(ko_id));
  };
  
  const handleOpen = (path: string, ko_id: string) => {
    openFile(path);
    setRevealedIds(prev => new Set(prev).add(ko_id));
  };

  return (
    <div className="flex flex-col h-full animate-in fade-in duration-300">
      <header className="mb-8">
        <h2 className="text-3xl font-semibold tracking-tight text-zinc-100">Cleanup</h2>
        <p className="text-sm font-medium uppercase tracking-wide text-zinc-500 mt-2">Review and archive items that no longer need your attention.</p>
      </header>

      {items.length > 0 ? (
        <>
          <div className="bg-[#141416] rounded-2xl p-8 mb-6 text-center border border-indigo-500/20 relative overflow-hidden">
            <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-indigo-500 to-purple-500 opacity-50"></div>
            <div className="w-16 h-16 bg-indigo-500/10 rounded-full flex items-center justify-center mx-auto mb-4 text-indigo-400">
              <Trash2 size={28} />
            </div>
            <h3 className="text-xl font-medium text-zinc-100 mb-2">Ready for Cleanup</h3>
            <p className="text-zinc-400 max-w-md mx-auto mb-6 text-sm">
              You have {items.length} duplicate groups. Please verify them by clicking "Reveal" or "Open" before deleting.
            </p>
          </div>

          <div className="space-y-6">
            {items.map((group: any) => (
              <div key={group.id} className="bg-[#141416] rounded-2xl p-6 border border-white/5">
                <h4 className="text-md font-medium text-zinc-200 mb-4 flex items-center gap-2">
                    <File size={18} className="text-orange-400"/> {group.title}
                </h4>
                
                <div className="space-y-2 pl-2 border-l border-white/5">
                    {group.copies.map((copy: any) => {
                        const isRevealed = revealedIds.has(copy.ko_id);
                        return (
                            <div key={copy.ko_id} className="bg-[#1C1C1F] p-3 rounded-xl flex items-center gap-4">
                                <div className="flex-1 min-w-0">
                                    <p className="text-sm text-zinc-300 truncate" title={copy.path}>{copy.path}</p>
                                    <p className="text-xs text-zinc-500">
                                        {(copy.size / 1024).toFixed(1)} KB • {new Date(copy.mtime * 1000).toLocaleString()}
                                    </p>
                                </div>
                                <div className="flex items-center gap-1 shrink-0">
                                    <button onClick={() => handleReveal(copy.path, copy.ko_id)} className="p-2 text-zinc-500 hover:text-indigo-400 rounded-lg transition-colors" title="Reveal in Folder">
                                        <FolderOpen size={16} />
                                    </button>
                                    <button onClick={() => handleOpen(copy.path, copy.ko_id)} className="p-2 text-zinc-500 hover:text-indigo-400 rounded-lg transition-colors" title="Open File">
                                        <ExternalLink size={16} />
                                    </button>
                                    <button onClick={() => handleAction(group.id, copy.ko_id, 'keep')} className="p-2 text-zinc-500 hover:text-emerald-400 rounded-lg transition-colors" title="Keep">
                                        <CheckCircle2 size={16} />
                                    </button>
                                    <button onClick={() => handleAction(group.id, copy.ko_id, 'archive')} className="p-2 text-zinc-500 hover:text-amber-400 rounded-lg transition-colors" title="Archive">
                                        <Archive size={16} />
                                    </button>
                                    <button 
                                        disabled={!isRevealed} 
                                        onClick={() => handleAction(group.id, copy.ko_id, 'delete')} 
                                        className={`p-2 rounded-lg transition-colors ${!isRevealed ? 'text-zinc-700 cursor-not-allowed' : 'text-zinc-500 hover:text-red-400'}`}
                                        title={!isRevealed ? "You must reveal or open the file first to verify it" : "Delete"}
                                    >
                                        <Trash2 size={16} />
                                    </button>
                                </div>
                            </div>
                        );
                    })}
                </div>
              </div>
            ))}
          </div>
        </>
      ) : (
        <div className="bg-[#141416] rounded-2xl p-12 text-center flex flex-col items-center justify-center">
          <div className="w-16 h-16 bg-[#1C1C1F] rounded-full flex items-center justify-center mx-auto mb-4 text-zinc-500">
            <CheckCircle2 size={28} />
          </div>
          <h3 className="text-xl font-medium text-zinc-100 mb-2">All Caught Up</h3>
          <p className="text-zinc-500 text-sm">Your workspace is clean. No duplicates found.</p>
        </div>
      )}
    </div>
  );
}

