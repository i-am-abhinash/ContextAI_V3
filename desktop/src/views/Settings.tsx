import { useState, useEffect } from 'react';
import { Settings as SettingsIcon, Link2, HardDrive, MessageCircle, Calendar, RefreshCw, Server, Mail, Folder, CheckCircle2, Trash2, Plus, Unplug, Zap } from 'lucide-react';
import { open } from '@tauri-apps/plugin-dialog';

interface SettingsProps {
  onConnectionChange?: () => void;
}

export default function Settings({ onConnectionChange }: SettingsProps) {
  const [connections, setConnections] = useState<{gmail_connected: boolean, watched_folders: string[]}>({
    gmail_connected: false,
    watched_folders: []
  });
  // Email Connect State
  const [isConnecting, setIsConnecting] = useState(false);

  const fetchConnections = () => {
    fetch('http://127.0.0.1:8000/api/connections')
      .then(res => res.json())
      .then(data => {
        setConnections(data);
        if (onConnectionChange) onConnectionChange();
      })
      .catch(err => console.error("Error fetching connections", err));
  };

  useEffect(() => {
    fetchConnections();
  }, []);



  const handleConnectGmail = async () => {
    setIsConnecting(true);
    try {
      const res = await fetch('http://127.0.0.1:8000/api/auth/gmail/connect', { method: 'POST' });
      const data = await res.json();
      if (data.status === 'error') {
        alert("Failed to connect: " + data.message);
      }
      fetchConnections();
    } catch (err) {
      console.error("Failed to connect Gmail", err);
      alert("Failed to connect to backend server.");
    }
    setIsConnecting(false);
  };

  const handleDisconnectGmail = async () => {
    setIsConnecting(true);
    try {
      await fetch('http://127.0.0.1:8000/api/auth/gmail/disconnect', { method: 'POST' });
      fetchConnections();
    } catch (err) {
      console.error("Failed to disconnect Gmail", err);
    }
    setIsConnecting(false);
  };

  const handleAddFolder = async () => {
    try {
      // Use Electron's IPC to open the native OS folder picker
      const { ipcRenderer } = (window as any).require('electron');
      const selectedPath = await ipcRenderer.invoke('dialog:openDirectory');
      
      if (selectedPath) {
        await fetch('http://127.0.0.1:8000/api/folders', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ path: selectedPath })
        });
        fetchConnections();
      }
    } catch (err) {
      console.error("Failed to add folder via native dialog", err);
    }
  };

  const handleRemoveFolder = async (path: string) => {
    try {
      await fetch('http://127.0.0.1:8000/api/folders', {
        method: 'DELETE',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ path })
      });
      fetchConnections();
    } catch (err) {
      console.error("Failed to remove folder", err);
    }
  };

  return (
    <div className="flex flex-col h-full animate-in fade-in duration-300">
      <header className="mb-8 flex justify-between items-end">
        <div>
          <h2 className="text-3xl font-semibold tracking-tight text-zinc-100">Settings</h2>
          <p className="text-sm font-medium uppercase tracking-wide text-zinc-500 mt-2">Manage your data connections and preferences.</p>
        </div>
      </header>

      <div className="space-y-6">
        
        {/* Data Sources */}
        <section className="bg-[#141416] rounded-2xl p-6">
          <h3 className="text-lg font-medium text-zinc-100 mb-6 flex items-center gap-2">
            <Server size={20} className="text-indigo-400" /> Connected Data Sources
          </h3>
          
          <div className="space-y-4">
            <div className="flex items-center justify-between p-4 rounded-xl border border-zinc-800 bg-[#1C1C1F]">
              <div className="flex items-center gap-4">
                <div className="w-10 h-10 rounded-lg bg-red-500/10 flex items-center justify-center text-red-400">
                  <Mail size={20} />
                </div>
                <div>
                  <h4 className="font-medium text-zinc-200">Gmail Workspace</h4>
                  <p className="text-sm text-zinc-500">Read-only access to analyze incoming emails.</p>
                </div>
              </div>
              <div className="flex items-center gap-4">
                {connections.gmail_connected ? (
                  <>
                    <span className="flex items-center gap-1.5 text-sm font-medium text-emerald-400 bg-emerald-500/10 px-3 py-1 rounded-full">
                      <CheckCircle2 size={16} /> Connected
                    </span>
                    <button 
                      onClick={handleDisconnectGmail}
                      disabled={isConnecting}
                      className="text-xs font-medium text-zinc-400 hover:text-red-400 transition-colors flex items-center gap-1 bg-zinc-800/50 hover:bg-zinc-800 px-3 py-1.5 rounded-lg"
                    >
                      <Unplug size={14} /> Disconnect
                    </button>
                  </>
                ) : (
                  <>
                    <span className="text-sm font-medium text-zinc-500 bg-zinc-800 px-3 py-1 rounded-full">Not Connected</span>
                    <button 
                      onClick={handleConnectGmail}
                      disabled={isConnecting}
                      className="text-sm font-medium text-white bg-indigo-600 hover:bg-indigo-500 transition-colors flex items-center gap-1.5 px-4 py-1.5 rounded-lg shadow-sm disabled:opacity-50"
                    >
                      <Zap size={14} /> {isConnecting ? 'Check browser...' : 'Sign In via Google'}
                    </button>
                  </>
                )}
              </div>
            </div>

            <div className="flex items-start justify-between p-4 rounded-xl border border-zinc-800 bg-[#1C1C1F]">
              <div className="flex items-start gap-4">
                <div className="w-10 h-10 rounded-lg bg-indigo-500/10 flex items-center justify-center text-indigo-400 shrink-0">
                  <Folder size={20} />
                </div>
                <div className="flex-1">
                  <h4 className="font-medium text-zinc-200">Local Folders</h4>
                  <p className="text-sm text-zinc-500 mb-3">Folders monitored for new context and project files.</p>
                  
                  {connections.watched_folders.length > 0 ? (
                    <ul className="space-y-2 mb-3">
                      {connections.watched_folders.map(f => (
                        <li key={f} className="flex items-center justify-between bg-[#141416] px-3 py-2 rounded-lg text-sm text-zinc-300 border border-zinc-800">
                          <span className="truncate">{f}</span>
                          <button onClick={() => handleRemoveFolder(f)} className="text-zinc-500 hover:text-red-400 ml-3 transition-colors">
                            <Trash2 size={14} />
                          </button>
                        </li>
                      ))}
                    </ul>
                  ) : (
                    <p className="text-sm text-zinc-500 italic mb-3">No folders added yet.</p>
                  )}
                  
                  <button onClick={handleAddFolder} className="text-sm font-medium text-indigo-400 hover:text-indigo-300 transition-colors flex items-center gap-1">
                    <Plus size={16} /> Add Folder
                  </button>
                </div>
              </div>
            </div>
          </div>
        </section>

      </div>

    </div>
  );
}
