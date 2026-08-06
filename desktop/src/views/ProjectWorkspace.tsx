import { useState, useEffect } from 'react';
import { ArrowLeft, Mail, File, Info, FolderOpen, ExternalLink } from 'lucide-react';
import { revealInFolder, openFile } from '../utils/shell';
import type { ViewType } from '../App';

interface ProjectWorkspaceProps {
  projectId: number | null;
  navigateTo: (view: ViewType) => void;
}

export default function ProjectWorkspace({ projectId, navigateTo }: ProjectWorkspaceProps) {
  const [activeReasoningId, setActiveReasoningId] = useState<number | null>(null);

  const [project, setProject] = useState<any>(null);
  const [items, setItems] = useState<any[]>([]);

  useEffect(() => {
    if (projectId !== null) {
      fetch(`http://127.0.0.1:8000/api/projects/${projectId}`)
        .then(res => res.json())
        .then(data => {
          if (!data.error) {
            setProject(data.project);
            setItems(data.items || []);
          }
        })
        .catch(e => console.error("Project error", e));
    }
  }, [projectId]);

  if (!project) return <div className="p-8 text-zinc-400">Loading workspace...</div>;

  return (
    <div className="flex flex-col h-full max-w-4xl mx-auto w-full animate-in fade-in duration-300">
      <header className="mb-10 flex items-center gap-4 pb-6 border-b border-zinc-800">
        <button 
          onClick={() => navigateTo('dashboard')}
          className="p-2.5 bg-[#141416] text-zinc-400 rounded-full hover:bg-[#1C1C1F] hover:text-zinc-100 transition-all duration-200 border border-zinc-800 hover:-translate-x-0.5"
        >
          <ArrowLeft size={18} />
        </button>
        <div>
          <h2 className="text-3xl font-semibold tracking-tight text-zinc-100" contentEditable suppressContentEditableWarning>
            {project.name}
          </h2>
          <p className="text-sm font-medium uppercase tracking-wide text-zinc-500 mt-2">
            {items.length} items linked
          </p>
        </div>
      </header>

      <div className="relative flex-1 pl-4">
        {/* Vertical Timeline Line */}
        <div className="absolute left-10 top-4 bottom-10 w-0.5 bg-zinc-800"></div>

        <div className="space-y-8 relative z-10">
          {items.map((item, index) => (
            <div key={item.id} className="flex gap-6 group">
              <div className="flex flex-col items-center">
                <div className={`w-12 h-12 rounded-full border-4 border-[#0A0A0B] flex items-center justify-center z-10 transition-transform duration-200 group-hover:scale-110 ${item.type === 'email' ? 'bg-indigo-500/20 text-indigo-400' : 'bg-orange-500/20 text-orange-400'}`}>
                  {item.type === 'email' ? <Mail size={18} /> : <File size={18} />}
                </div>
              </div>
              
              <div className="flex-1 bg-[#141416] rounded-2xl p-6 hover:bg-[#1C1C1F] transition-all duration-200 mt-1">
                <div className="flex justify-between items-start mb-3">
                  <h4 className="text-base font-medium text-zinc-100">{item.title}</h4>
                  <span className="text-xs font-medium text-zinc-500">{item.date}</span>
                </div>
                <p className="text-sm text-zinc-400 leading-relaxed mb-5">
                  {item.context}
                </p>
                
                <div className="relative flex items-center justify-between">
                  <button 
                    onClick={() => setActiveReasoningId(activeReasoningId === item.id ? null : item.id)}
                    className="text-xs font-medium text-indigo-400 hover:text-indigo-300 flex items-center gap-1.5 transition-colors"
                  >
                    <Info size={14} /> Why is this included?
                  </button>

                  {item.source && item.type === 'file' && (
                    <div className="flex gap-2">
                        <button onClick={(e) => { e.stopPropagation(); revealInFolder(item.source); }} className="text-xs font-medium text-zinc-400 hover:text-indigo-400 flex items-center gap-1.5 transition-colors" title="Reveal in folder">
                            <FolderOpen size={14} /> Reveal
                        </button>
                        <button onClick={(e) => { e.stopPropagation(); openFile(item.source); }} className="text-xs font-medium text-zinc-400 hover:text-indigo-400 flex items-center gap-1.5 transition-colors" title="Open file">
                            <ExternalLink size={14} /> Open
                        </button>
                    </div>
                  )}
                  
                  {activeReasoningId === item.id && (
                    <div className="absolute top-full left-0 mt-2 w-72 bg-[#1C1C1F] shadow-2xl border border-zinc-800 rounded-xl p-4 z-20 animate-in fade-in zoom-in-95 duration-150 text-xs">
                      <div className="flex items-center justify-between border-b border-zinc-800 pb-2 mb-3">
                        <span className="font-medium text-zinc-200 text-sm">Context & Reasoning</span>
                        <button onClick={() => setActiveReasoningId(null)} className="text-zinc-500 hover:text-zinc-300 transition-colors">&times;</button>
                      </div>
                      <div className="text-zinc-400 leading-relaxed flex gap-2 items-start">
                        <span>{item.context || "Related item matched by the Workspace Engine"}</span>
                      </div>
                    </div>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
