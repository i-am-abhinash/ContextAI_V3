import { useState, useEffect } from 'react';
import FloatingDock from './components/FloatingDock';
import Dashboard from './views/Dashboard';
import Projects from './views/Projects';
import Search from './views/Search';
import Cleanup from './views/Cleanup';
import Settings from './views/Settings';
import ProjectWorkspace from './views/ProjectWorkspace';
import Chat from './views/Chat';

export type ViewType = 'dashboard' | 'projects' | 'search' | 'cleanup' | 'settings' | 'projectWorkspace' | 'chat';

function App() {
  const [currentView, setCurrentView] = useState<ViewType>('dashboard');
  const [activeProjectId, setActiveProjectId] = useState<number | null>(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [gmailConnected, setGmailConnected] = useState(false);

  const fetchConnections = () => {
    fetch('http://127.0.0.1:8000/api/connections')
      .then(res => res.json())
      .then(data => setGmailConnected(data.gmail_connected))
      .catch(() => {});
  };

  const [toasts, setToasts] = useState<{id: number, message: string}[]>([]);

  useEffect(() => {
    fetchConnections();
    
    // Connect to ContextAI V3 Realtime Event Bus
    const ws = new WebSocket('ws://127.0.0.1:8000/ws/events');
    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        const toastId = Date.now();
        let message = `Event: ${data.event}`;
        if (data.event === "NotificationRequired") {
            message = `Notification: ${data.payload.reason}`;
        } else if (data.event === "ContextEvolved") {
            message = `Context Evolved: ${data.payload.context_id} has updated.`;
        }
        
        setToasts(prev => [...prev, { id: toastId, message }]);
        
        // Auto remove after 5 seconds
        setTimeout(() => {
          setToasts(prev => prev.filter(t => t.id !== toastId));
        }, 5000);
      } catch (e) {}
    };
    
    return () => {
      ws.close();
    };
  }, []);

  const navigateTo = (view: ViewType, projectId?: number) => {
    setCurrentView(view);
    if (projectId) setActiveProjectId(projectId);
  };

  const renderView = () => {
    switch (currentView) {
      case 'dashboard':
        return <Dashboard navigateTo={navigateTo} />;
      case 'projects':
        return <Projects navigateTo={navigateTo} />;
      case 'search':
        return <Search navigateTo={navigateTo} query={searchQuery} setQuery={setSearchQuery} />;
      case 'cleanup':
        return <Cleanup />;
      case 'settings':
        return <Settings onConnectionChange={fetchConnections} />;
      case 'projectWorkspace':
        return <ProjectWorkspace projectId={activeProjectId} navigateTo={navigateTo} />;
      case 'chat':
        return <Chat />;
      default:
        return <Dashboard navigateTo={navigateTo} />;
    }
  };

  return (
    <div className="flex h-screen bg-transparent text-zinc-100 overflow-hidden font-sans relative">
      <div className="ambient-bg"></div>
      
      <main className="flex-1 overflow-y-auto pb-32">
        <div className="max-w-6xl mx-auto p-6 md:p-12 min-h-full">
          {renderView()}
        </div>
      </main>
      
      {/* Toast Container */}
      <div className="absolute bottom-24 right-8 z-50 flex flex-col gap-3">
        {toasts.map(toast => (
          <div key={toast.id} className="glass-card bg-indigo-900/40 border border-indigo-500/30 text-white px-6 py-4 rounded-xl shadow-2xl animate-in slide-in-from-right-8 fade-in duration-300">
            <div className="flex items-center gap-3">
              <div className="w-2 h-2 rounded-full bg-indigo-400 animate-pulse"></div>
              <p className="text-sm font-medium">{toast.message}</p>
            </div>
          </div>
        ))}
      </div>
      
      <FloatingDock currentView={currentView} navigateTo={navigateTo} />
    </div>
  );
}

export default App;
