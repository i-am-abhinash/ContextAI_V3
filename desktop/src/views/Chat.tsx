import React, { useState, useRef, useEffect } from 'react';
import { Send, Bot, User, Sparkles, MessageSquare } from 'lucide-react';

export default function Chat() {
  const [messages, setMessages] = useState<{ role: 'user' | 'assistant', content: string }[]>([]);
  const [input, setInput] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isTyping]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim()) return;

    const userMessage = input;
    setInput('');
    setMessages(prev => [...prev, { role: 'user', content: userMessage }]);
    setIsTyping(true);

    try {
      const response = await fetch('http://127.0.0.1:8000/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: userMessage, context_id: null })
      });

      if (!response.ok) {
        throw new Error('Network response was not ok');
      }

      // Add an empty assistant message to stream into
      setMessages(prev => [...prev, { role: 'assistant', content: '' }]);

      const reader = response.body?.getReader();
      const decoder = new TextDecoder('utf-8');

      if (reader) {
        let assistantContent = '';
        while (true) {
          const { done, value } = await reader.read();
          if (done) break;
          
          const chunk = decoder.decode(value, { stream: true });
          assistantContent += chunk;
          
          setMessages(prev => {
            const newMessages = [...prev];
            newMessages[newMessages.length - 1].content = assistantContent;
            return newMessages;
          });
        }
      }
    } catch (error) {
      console.error("Chat error:", error);
      setMessages(prev => [...prev, { role: 'assistant', content: "Sorry, I encountered an error communicating with the local engine." }]);
    } finally {
      setIsTyping(false);
    }
  };

  return (
    <div className="flex flex-col h-full animate-in fade-in duration-300">
      <header className="mb-6 flex justify-between items-end shrink-0">
        <div>
          <h2 className="text-3xl font-semibold tracking-tight text-zinc-100 flex items-center gap-3">
            <Sparkles className="text-purple-400" size={28} /> Context Chat
          </h2>
          <p className="text-sm font-medium uppercase tracking-wide text-zinc-500 mt-2">Talk to your emergent knowledge graph</p>
        </div>
      </header>

      <div className="flex-1 glass-panel rounded-3xl p-6 flex flex-col overflow-hidden relative">
        {messages.length === 0 && (
          <div className="absolute inset-0 flex flex-col items-center justify-center text-zinc-500 gap-4">
             <MessageSquare size={48} className="opacity-20" />
             <p className="font-medium text-zinc-400">What would you like to know about your data?</p>
          </div>
        )}
        
        <div className="flex-1 overflow-y-auto space-y-6 pr-4 custom-scrollbar z-10">
          {messages.map((msg, idx) => (
            <div key={idx} className={`flex items-start gap-4 ${msg.role === 'user' ? 'flex-row-reverse' : ''}`}>
              <div className={`w-10 h-10 rounded-2xl flex items-center justify-center shrink-0 shadow-sm ${msg.role === 'user' ? 'bg-indigo-600 text-white' : 'bg-[#1C1C1F] border border-zinc-800 text-purple-400'}`}>
                {msg.role === 'user' ? <User size={20} /> : <Bot size={20} />}
              </div>
              <div className={`flex flex-col max-w-[75%] ${msg.role === 'user' ? 'items-end' : 'items-start'}`}>
                <div className={`px-5 py-3.5 rounded-2xl text-[15px] leading-relaxed whitespace-pre-wrap ${msg.role === 'user' ? 'bg-indigo-600/10 text-indigo-100 border border-indigo-500/20 rounded-tr-sm' : 'bg-[#141416] text-zinc-200 border border-zinc-800 rounded-tl-sm'}`}>
                  {msg.content}
                </div>
              </div>
            </div>
          ))}
          {isTyping && (
             <div className="flex items-start gap-4">
                <div className="w-10 h-10 rounded-2xl bg-[#1C1C1F] border border-zinc-800 text-purple-400 flex items-center justify-center shrink-0 shadow-sm">
                  <Bot size={20} />
                </div>
                <div className="px-5 py-4 rounded-2xl bg-[#141416] border border-zinc-800 rounded-tl-sm flex items-center gap-1.5">
                   <div className="w-1.5 h-1.5 rounded-full bg-purple-400/50 animate-bounce" />
                   <div className="w-1.5 h-1.5 rounded-full bg-purple-400/50 animate-bounce" style={{ animationDelay: '0.15s' }} />
                   <div className="w-1.5 h-1.5 rounded-full bg-purple-400/50 animate-bounce" style={{ animationDelay: '0.3s' }} />
                </div>
             </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        <form onSubmit={handleSubmit} className="mt-4 pt-4 border-t border-white/5 shrink-0 z-10">
          <div className="relative flex items-center">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask about Project Titan, recent emails, or specific contexts..."
              className="w-full bg-[#141416] border border-zinc-800 focus:border-purple-500/50 rounded-2xl py-4 pl-6 pr-16 text-zinc-100 placeholder:text-zinc-600 focus:outline-none transition-colors shadow-inner text-[15px]"
            />
            <button
              type="submit"
              disabled={!input.trim() || isTyping}
              className="absolute right-2 w-10 h-10 flex items-center justify-center rounded-xl bg-purple-600 hover:bg-purple-500 disabled:opacity-50 disabled:hover:bg-purple-600 text-white transition-all shadow-md"
            >
              <Send size={18} />
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
