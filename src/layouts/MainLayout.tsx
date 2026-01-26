import React from 'react';
import { Sidebar } from '../components/Sidebar';
import { Toolbar } from '../components/Toolbar';
import { ViewportGrid } from '../components/ViewportGrid';
import { Settings, Info } from 'lucide-react';

export const MainLayout: React.FC = () => {
  return (
    <div className="flex flex-col h-screen w-screen bg-slate-950 text-slate-200 overflow-hidden font-sans antialiased">
      <Toolbar />
      <div className="flex flex-1 overflow-hidden">
        <Sidebar />
        <main className="flex-1 flex flex-col min-w-0 bg-black relative">
           <ViewportGrid />
        </main>

        {/* Right Toolbar / Properties Stub */}
        <div className="w-12 bg-slate-900 border-l border-slate-800 flex flex-col items-center py-2 gap-4 z-20">
             <button className="p-2 text-slate-500 hover:text-slate-300 hover:bg-slate-800 rounded">
                <Settings size={20} />
             </button>
             <button className="p-2 text-slate-500 hover:text-slate-300 hover:bg-slate-800 rounded">
                <Info size={20} />
             </button>
        </div>
      </div>
    </div>
  );
};
