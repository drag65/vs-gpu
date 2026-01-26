import React from 'react';
import { Folder, FileImage, Layers } from 'lucide-react';

export const Sidebar: React.FC = () => {
  return (
    <div className="w-64 bg-slate-900 border-r border-slate-800 flex flex-col h-full text-sm select-none">
      <div className="p-3 border-b border-slate-800 font-semibold text-slate-300 bg-slate-950">
        Project Manager
      </div>

      <div className="flex-1 overflow-y-auto p-2 space-y-4">
        {/* Project Tree Mock */}
        <div>
          <div className="flex items-center gap-2 text-slate-400 mb-2 px-2 font-medium">
            <Folder size={14} />
            <span>Case 1</span>
          </div>
          <div className="pl-4 space-y-1">
            <div className="flex items-center gap-2 text-slate-200 bg-slate-800 p-1.5 rounded cursor-pointer hover:bg-slate-700 border border-slate-700">
              <FileImage size={14} className="text-blue-400" />
              <span>Active Series</span>
            </div>
            <div className="flex items-center gap-2 text-slate-500 p-1.5 pl-2">
              <Layers size={14} />
              <span>Masks (0)</span>
            </div>
          </div>
        </div>
      </div>

      <div className="p-2 border-t border-slate-800 text-xs text-slate-600 flex justify-between">
        <span>Ready</span>
        <span>Mem: 24MB</span>
      </div>
    </div>
  );
};
