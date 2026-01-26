import React from 'react';
import { Folder, FileImage, Layers, Eye, EyeOff } from 'lucide-react';
import { useStore } from '../utils/store';
import { segmentation } from '@cornerstonejs/tools';

export const Sidebar: React.FC = () => {
  const imageIds = useStore(state => state.imageIds);
  const masks = useStore(state => state.masks);
  const toggleMaskVisibility = useStore(state => state.toggleMaskVisibility);

  const handleToggle = (id: string, visible: boolean) => {
      toggleMaskVisibility(id);
      // Toggle visibility in Cornerstone
      // Using 'any' to bypass TS check if type definition is outdated
      // Function appears to be setSegmentationRepresentationVisibility in this version based on grep
      (segmentation.config.visibility as any).setSegmentationRepresentationVisibility(undefined, { segmentationId: id }, !visible);
  };

  return (
    <div className="w-64 bg-slate-900 border-r border-slate-800 flex flex-col h-full text-sm select-none">
      <div className="p-3 border-b border-slate-800 font-semibold text-slate-300 bg-slate-950">
        Project Manager
      </div>

      <div className="flex-1 overflow-y-auto p-2 space-y-4">
        <div>
          <div className="flex items-center gap-2 text-slate-400 mb-2 px-2 font-medium">
            <Folder size={14} />
            <span>Case 1</span>
          </div>
          <div className="pl-4 space-y-1">
            {imageIds.length > 0 && (
                <div className="flex items-center gap-2 text-slate-200 bg-slate-800 p-1.5 rounded cursor-pointer hover:bg-slate-700 border border-slate-700">
                <FileImage size={14} className="text-blue-400" />
                <span>Active Series</span>
                </div>
            )}

            <div className="space-y-1">
                <div className="flex items-center gap-2 text-slate-500 p-1.5 pl-2">
                    <Layers size={14} />
                    <span>Masks ({masks.length})</span>
                </div>
                <div className="pl-4 space-y-1">
                    {masks.map(mask => (
                        <div key={mask.id} className="flex items-center justify-between text-slate-300 p-1 hover:bg-slate-800 rounded">
                            <span>{mask.name}</span>
                            <button onClick={() => handleToggle(mask.id, mask.visible)} className="text-slate-500 hover:text-slate-300">
                                {mask.visible ? <Eye size={12}/> : <EyeOff size={12}/>}
                            </button>
                        </div>
                    ))}
                </div>
            </div>
          </div>
        </div>
      </div>

      <div className="p-2 border-t border-slate-800 text-xs text-slate-600 flex justify-between">
        <span>Ready</span>
        <span>{imageIds.length > 0 ? 'Loaded' : 'Idle'}</span>
      </div>
    </div>
  );
};
