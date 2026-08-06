import { useState, useEffect } from 'react';
import { Trash2, AlertCircle, File, Mail, CheckCircle2, Archive } from 'lucide-react';

export default function Cleanup() {
  const [items, setItems] = useState<any[]>([]);

  useEffect(() => {
    fetch('http://127.0.0.1:8000/api/cleanup')
      .then(res => res.json())
      .then(data => setItems(data.items || []))
      .catch(err => console.error("Error fetching cleanup items:", err));
  }, []);

  const handleArchiveAll = () => {
    setItems([]);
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
              You have {items.length} items suggested for archiving based on inactivity and low priority.
            </p>
            <button 
              onClick={handleArchiveAll}
              className="bg-indigo-600 hover:bg-indigo-500 text-white px-6 py-2.5 rounded-lg font-medium flex items-center gap-2 mx-auto transition-colors"
            >
              <Archive size={18} /> Archive All Suggested
            </button>
          </div>

          <div className="space-y-4">
            {items.map((item: any) => (
              <div key={item.id} className="bg-[#141416] rounded-2xl p-5 hover:bg-[#1C1C1F] transition-colors duration-200 flex items-center gap-4">
                <div className="w-10 h-10 rounded-lg bg-[#1C1C1F] border border-zinc-800 flex items-center justify-center shrink-0">
                  {item.type === 'email' ? <Mail size={18} className="text-blue-400" /> : <File size={18} className="text-orange-400" />}
                </div>
                
                <div className="flex-1 min-w-0">
                  <h4 className="text-sm font-medium text-zinc-200 truncate mb-1">{item.title}</h4>
                  <p className="text-xs text-zinc-500 truncate">{item.reason}</p>
                </div>
                
                <div className="flex items-center gap-2 shrink-0">
                  <button className="p-2 text-zinc-500 hover:text-indigo-400 hover:bg-[#1C1C1F] rounded-lg transition-colors" title="Keep">
                    <CheckCircle2 size={18} />
                  </button>
                  <button className="p-2 text-zinc-500 hover:text-red-400 hover:bg-[#1C1C1F] rounded-lg transition-colors" title="Archive">
                    <Archive size={18} />
                  </button>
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
          <p className="text-zinc-500 text-sm">Your workspace is clean. No items suggested for archiving.</p>
        </div>
      )}
    </div>
  );
}
