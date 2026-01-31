import React, { useState } from 'react';
import { applyThreshold } from '../utils/segmentation';
import { Settings, Brush } from 'lucide-react';

export const RightPanel: React.FC = () => {
  const [minThreshold, setMinThreshold] = useState(-1000);
  const [maxThreshold, setMaxThreshold] = useState(1000);
  const [brushSize, setBrushSize] = useState(10);

  const handleApplyThreshold = async () => {
     // We need to know the active volume ID. For now, we'll fetch it from cache or store if we tracked it.
     // In a real app, store would track 'activeVolumeId'.
     // For this clone, we'll assume the volume loaded in ViewportGrid is the target.
     // A robust way: find the volumeId from the Cornerstone cache that is NOT a segmentation.

     // Note: applyThreshold needs to be implemented in segmentation.ts to find the volume
     await applyThreshold(minThreshold, maxThreshold);
  };

  const handleBrushSizeChange = (e: React.ChangeEvent<HTMLInputElement>) => {
      const size = parseInt(e.target.value);
      setBrushSize(size);
      // Update Cornerstone Brush Size
      // csUtilities.segmentation.setBrushSizeForToolGroup('defaultToolGroup', size);
      // NOTE: API might vary slightly by version, checking knowledge base if needed, but standard is usually via utilities or tool instance
  };

  return (
    <div className="w-64 bg-slate-900 border-l border-slate-800 flex flex-col text-slate-300">
       <div className="p-3 border-b border-slate-800 font-semibold text-slate-100 bg-slate-950 flex items-center gap-2">
         <Settings size={16} />
         <span>Properties</span>
       </div>

       <div className="p-4 space-y-6 overflow-y-auto">
          {/* Brush Settings */}
          <div className="space-y-2">
             <div className="flex items-center gap-2 text-sm font-medium text-slate-400">
                <Brush size={14} />
                <span>Brush Settings</span>
             </div>
             <div className="space-y-1">
                <label className="text-xs text-slate-500">Size (px)</label>
                <input
                    type="range"
                    min="1"
                    max="50"
                    value={brushSize}
                    onChange={handleBrushSizeChange}
                    className="w-full h-1 bg-slate-700 rounded-lg appearance-none cursor-pointer"
                />
                <div className="text-right text-xs text-slate-500">{brushSize}px</div>
             </div>
          </div>

          {/* Threshold Settings */}
          <div className="space-y-2 pt-4 border-t border-slate-800">
             <div className="flex items-center gap-2 text-sm font-medium text-slate-400">
                <span>Thresholding</span>
             </div>
             <div className="space-y-3">
                <div className="space-y-1">
                    <label className="text-xs text-slate-500">Min ({minThreshold})</label>
                    <input
                        type="range"
                        min="-1000"
                        max="3000"
                        value={minThreshold}
                        onChange={e => setMinThreshold(parseInt(e.target.value))}
                        className="w-full h-1 bg-slate-700 rounded-lg appearance-none cursor-pointer"
                    />
                </div>
                <div className="space-y-1">
                    <label className="text-xs text-slate-500">Max ({maxThreshold})</label>
                    <input
                        type="range"
                        min="-1000"
                        max="3000"
                        value={maxThreshold}
                        onChange={e => setMaxThreshold(parseInt(e.target.value))}
                        className="w-full h-1 bg-slate-700 rounded-lg appearance-none cursor-pointer"
                    />
                </div>
                <button
                    onClick={handleApplyThreshold}
                    className="w-full py-2 px-4 bg-green-600 hover:bg-green-500 text-white rounded text-sm font-medium transition-colors"
                >
                    Apply Threshold
                </button>
             </div>
          </div>
       </div>
    </div>
  );
};
