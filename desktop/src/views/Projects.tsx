import { Mail, File, Plus, Calendar, Clock, Sparkles } from 'lucide-react';
import { useState, useEffect } from 'react';
import type { ViewType } from '../App';

interface ProjectsProps {
  navigateTo: (view: ViewType, projectId?: number) => void;
}

export default function Projects({ navigateTo }: ProjectsProps) {
  const [projects, setProjects] = useState<any[]>([]);

  useEffect(() => {
    fetch('http://127.0.0.1:8000/api/contexts')
      .then(res => res.json())
      .then(data => setProjects(data.contexts || []))
      .catch(e => console.error("Projects error", e));
  }, []);

  const handleNewProject = async () => {
    const name = window.prompt("Enter a name for your new manual workspace:");
    if (!name || name.trim() === '') return;
    
    try {
      await fetch('http://127.0.0.1:8000/api/contexts', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name: name.trim() })
      });
      // Refresh the contexts list
      fetch('http://127.0.0.1:8000/api/contexts')
        .then(res => res.json())
        .then(data => setProjects(data.contexts || []));
    } catch (e) {
      console.error("Failed to create workspace", e);
    }
  };

  return (
    <div className="flex flex-col h-full animate-in fade-in duration-300 w-full">
      <header className="mb-6 flex justify-between items-end">
        <div>
          <h2 className="text-3xl font-semibold tracking-tight text-zinc-100 flex items-center gap-2">
            Active Workspaces
          </h2>
          <p className="text-sm font-medium uppercase tracking-wide text-zinc-500 mt-2">Intelligently grouped by ContextAI</p>
        </div>
        <button 
          onClick={handleNewProject}
          className="bg-indigo-600/20 hover:bg-indigo-600/40 border border-indigo-500/30 text-indigo-300 px-4 py-2 rounded-lg text-sm font-medium flex items-center gap-2 transition-colors shadow-sm"
        >
          <Plus size={16} /> New Workspace
        </button>
      </header>

      {/* Responsive Grid: 2-4 cards depending on screen size */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4 pb-20">
        {projects.map((project: any) => {
          // Mock data for UI showcase since backend only has id, name, item_count, sources
          const itemCount = project.item_count || 3;
          const mockSummary = project.description || `AI grouped related items into this workspace.`;
          const mockEmails = Math.max(1, Math.floor(itemCount * 0.4));
          const mockFiles = itemCount - mockEmails;
          const mockDeadline = "Tomorrow";
          const mockUpdated = "Just now";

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
                  {mockSummary}
                </p>
              </div>

              {/* Source Counts */}
              <div className="flex items-center gap-3 mb-4">
                <div className="flex items-center gap-1.5 text-xs font-medium text-blue-400 bg-blue-500/10 px-2 py-1 rounded-md border border-blue-500/10">
                  <Mail size={12} /> {mockEmails}
                </div>
                <div className="flex items-center gap-1.5 text-xs font-medium text-orange-400 bg-orange-500/10 px-2 py-1 rounded-md border border-orange-500/10">
                  <File size={12} /> {mockFiles}
                </div>
              </div>

              {/* Deadline & Last Updated */}
              <div className="mt-auto pt-3 border-t border-white/5 flex items-center justify-between text-[11px] text-zinc-500 font-medium">
                <div className="flex items-center gap-1 text-amber-500/80">
                  <Calendar size={12} /> Deadline: {mockDeadline}
                </div>
                <div className="flex items-center gap-1">
                  <Clock size={12} /> {mockUpdated}
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  )
}
