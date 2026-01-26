import React from 'react';
import { MousePointer2, Move, Search, Sun, ImagePlus, Rotate3d, FolderOpen, Pencil } from 'lucide-react';
import { useStore } from '../utils/store';
import { PanTool, WindowLevelTool, ZoomTool, StackScrollTool, TrackballRotateTool, BrushTool, ToolGroupManager } from '@cornerstonejs/tools';

const toolGroupId = 'defaultToolGroup';
const toolGroup3DId = '3DToolGroup';

export const Toolbar: React.FC = () => {
  const activeTool = useStore(state => state.activeTool);
  const setActiveTool = useStore(state => state.setActiveTool);
  const setImageIds = useStore(state => state.setImageIds);

  const handleOpen = async () => {
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    if ((window as any).electronAPI) {
      // eslint-disable-next-line @typescript-eslint/no-explicit-any
      const paths = await (window as any).electronAPI.openDirectory();
      if (paths && paths.length > 0) {
        const imageIds = paths.map((p: string) => `wadouri:${p}`);
        setImageIds(imageIds);
      }
    }
  };

  const handleToolClick = (toolName: string) => {
    setActiveTool(toolName);

    // Activate tool in toolGroups
    const toolGroup = ToolGroupManager.getToolGroup(toolGroupId);
    if (toolGroup) {
        // Deactivate others or set active strategy
        // Usually Left Mouse Button (1) is the primary binding we change
        toolGroup.setToolActive(toolName, { bindings: [ { mouseButton: 1 } ] });

        // Reset others to passive or whatever if needed, but Cornerstone handles some conflict
        // Ideally we should set others to passive if they share the binding.
        const tools = [WindowLevelTool.toolName, PanTool.toolName, ZoomTool.toolName, StackScrollTool.toolName, BrushTool.toolName];
        tools.forEach(t => {
            if (t !== toolName) {
                toolGroup.setToolPassive(t);
            }
        });
    }

    const toolGroup3D = ToolGroupManager.getToolGroup(toolGroup3DId);
    if (toolGroup3D) {
         if (toolName === TrackballRotateTool.toolName || toolName === ZoomTool.toolName || toolName === PanTool.toolName) {
             toolGroup3D.setToolActive(toolName, { bindings: [ { mouseButton: 1 } ] });
             const tools3d = [TrackballRotateTool.toolName, PanTool.toolName, ZoomTool.toolName];
             tools3d.forEach(t => {
                 if (t !== toolName) toolGroup3D?.setToolPassive(t);
             });
         }
    }
  };

  return (
    <div className="h-14 bg-slate-900 border-b border-slate-800 flex items-center px-4 gap-4 select-none shadow-sm z-10">
      <div className="flex items-center gap-2">
         <button
           onClick={handleOpen}
           className="flex items-center gap-2 px-3 py-1.5 bg-blue-600 hover:bg-blue-500 text-white rounded text-sm font-medium transition-colors"
         >
           <FolderOpen size={16}/>
           <span>Import</span>
         </button>
      </div>

      <div className="h-8 w-px bg-slate-800 mx-2"></div>

      <div className="flex items-center gap-1 bg-slate-800/50 p-1 rounded-lg border border-slate-700/50">
        <ToolButton
            icon={<MousePointer2 size={18}/>}
            active={activeTool === 'Selection'}
            onClick={() => handleToolClick('Selection')}
            title="Select"
        />
        <ToolButton
            icon={<Move size={18}/>}
            active={activeTool === PanTool.toolName}
            onClick={() => handleToolClick(PanTool.toolName)}
            title="Pan"
        />
        <ToolButton
            icon={<Search size={18}/>}
            active={activeTool === ZoomTool.toolName}
            onClick={() => handleToolClick(ZoomTool.toolName)}
            title="Zoom"
        />
        <ToolButton
            icon={<Sun size={18}/>}
            active={activeTool === WindowLevelTool.toolName}
            onClick={() => handleToolClick(WindowLevelTool.toolName)}
            title="Window Level"
        />
         <ToolButton
            icon={<ImagePlus size={18}/>}
            active={activeTool === StackScrollTool.toolName}
            onClick={() => handleToolClick(StackScrollTool.toolName)}
            title="Scroll"
        />
        <ToolButton
            icon={<Rotate3d size={18}/>}
            active={activeTool === TrackballRotateTool.toolName}
            onClick={() => handleToolClick(TrackballRotateTool.toolName)}
            title="Rotate 3D"
        />
        <ToolButton
            icon={<Pencil size={18}/>}
            active={activeTool === BrushTool.toolName}
            onClick={() => handleToolClick(BrushTool.toolName)}
            title="Brush"
        />
      </div>
    </div>
  );
};

const ToolButton = ({ icon, active, onClick, title }: { icon: React.ReactNode, active?: boolean, onClick?: () => void, title?: string }) => (
  <button
    onClick={onClick}
    title={title}
    className={`p-2 rounded transition-colors ${active ? 'bg-blue-600/20 text-blue-400' : 'hover:bg-slate-800 text-slate-400 hover:text-slate-200'}`}
  >
    {icon}
  </button>
);
