import React from 'react';
import { Sidebar } from '../components/Sidebar';
import { Toolbar } from '../components/Toolbar';
import { ViewportGrid } from '../components/ViewportGrid';
import { RightPanel } from '../components/RightPanel';

export const MainLayout: React.FC = () => {
  return (
    <div className="flex flex-col h-screen w-screen bg-slate-950 text-slate-200 overflow-hidden font-sans antialiased">
      <Toolbar />
      <div className="flex flex-1 overflow-hidden">
        <Sidebar />
        <main className="flex-1 flex flex-col min-w-0 bg-black relative">
           <ViewportGrid />
        </main>
        <RightPanel />
      </div>
    </div>
  );
};
