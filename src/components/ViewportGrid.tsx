import React, { useEffect, useRef } from 'react';
import { RenderingEngine, Enums, volumeLoader, getRenderingEngine } from '@cornerstonejs/core';
import { ToolGroupManager, WindowLevelTool, PanTool, ZoomTool, StackScrollTool, TrackballRotateTool, BrushTool, Enums as csToolsEnums } from '@cornerstonejs/tools';
import { initCornerstone } from '../utils/cornerstone';
import { useStore } from '../utils/store';
import { createSegmentationForVolume, addSegmentationToToolGroup } from '../utils/segmentation';

const renderingEngineId = 'mimicsRenderingEngine';
const toolGroupId = 'defaultToolGroup';
const toolGroup3DId = '3DToolGroup';

export const ViewportGrid: React.FC = () => {
  const elementRef1 = useRef<HTMLDivElement>(null);
  const elementRef2 = useRef<HTMLDivElement>(null);
  const elementRef3 = useRef<HTMLDivElement>(null);
  const elementRef4 = useRef<HTMLDivElement>(null);
  const runningRef = useRef(false);

  const imageIds = useStore(state => state.imageIds);

  useEffect(() => {
    if (runningRef.current) return;
    runningRef.current = true;

    const setup = async () => {
      await initCornerstone();

      const renderingEngine = new RenderingEngine(renderingEngineId);

      const viewportInput = [
        {
          viewportId: 'AXIAL',
          type: Enums.ViewportType.ORTHOGRAPHIC,
          element: elementRef1.current!,
          defaultOptions: {
            orientation: Enums.OrientationAxis.AXIAL,
          },
        },
        {
          viewportId: 'SAGITTAL',
          type: Enums.ViewportType.ORTHOGRAPHIC,
          element: elementRef2.current!,
          defaultOptions: {
            orientation: Enums.OrientationAxis.SAGITTAL,
          },
        },
        {
          viewportId: 'CORONAL',
          type: Enums.ViewportType.ORTHOGRAPHIC,
          element: elementRef3.current!,
          defaultOptions: {
            orientation: Enums.OrientationAxis.CORONAL,
          },
        },
        {
          viewportId: '3D',
          type: Enums.ViewportType.VOLUME_3D,
          element: elementRef4.current!,
        },
      ];

      renderingEngine.setViewports(viewportInput);

      // Setup ToolGroups
      let toolGroup = ToolGroupManager.getToolGroup(toolGroupId);
      if (!toolGroup) {
        toolGroup = ToolGroupManager.createToolGroup(toolGroupId);
        if (toolGroup) {
            toolGroup.addTool(WindowLevelTool.toolName);
            toolGroup.addTool(PanTool.toolName);
            toolGroup.addTool(ZoomTool.toolName);
            toolGroup.addTool(StackScrollTool.toolName);
            toolGroup.addTool(BrushTool.toolName);

            toolGroup.setToolActive(WindowLevelTool.toolName, { bindings: [ { mouseButton: csToolsEnums.MouseBindings.Primary } ] }); // Left
            toolGroup.setToolActive(PanTool.toolName, { bindings: [ { mouseButton: csToolsEnums.MouseBindings.Secondary } ] }); // Right
            toolGroup.setToolActive(ZoomTool.toolName, { bindings: [ { mouseButton: csToolsEnums.MouseBindings.Primary, modifierKey: csToolsEnums.KeyboardBindings.Shift } ] });
            toolGroup.setToolActive(StackScrollTool.toolName, { bindings: [ { mouseButton: csToolsEnums.MouseBindings.Primary, modifierKey: csToolsEnums.KeyboardBindings.Ctrl } ] });
        }
      }

      toolGroup?.addViewport('AXIAL', renderingEngineId);
      toolGroup?.addViewport('SAGITTAL', renderingEngineId);
      toolGroup?.addViewport('CORONAL', renderingEngineId);

      let toolGroup3D = ToolGroupManager.getToolGroup(toolGroup3DId);
      if (!toolGroup3D) {
          toolGroup3D = ToolGroupManager.createToolGroup(toolGroup3DId);
          if (toolGroup3D) {
              toolGroup3D.addTool(TrackballRotateTool.toolName);
              toolGroup3D.addTool(ZoomTool.toolName);
              toolGroup3D.addTool(PanTool.toolName);

              toolGroup3D.setToolActive(TrackballRotateTool.toolName, { bindings: [ { mouseButton: csToolsEnums.MouseBindings.Primary } ] });
              toolGroup3D.setToolActive(PanTool.toolName, { bindings: [ { mouseButton: csToolsEnums.MouseBindings.Secondary } ] });
              toolGroup3D.setToolActive(ZoomTool.toolName, { bindings: [ { mouseButton: csToolsEnums.MouseBindings.Primary, modifierKey: csToolsEnums.KeyboardBindings.Shift } ] });
          }
      }
      toolGroup3D?.addViewport('3D', renderingEngineId);

      renderingEngine.render();
    };

    setup();
  }, []);

  useEffect(() => {
    const loadVolume = async () => {
      if (imageIds.length === 0) return;

      const volumeId = 'cornerstoneStreamingImageVolume:myVolume_' + Date.now();

      try {
        const volume = await volumeLoader.createAndCacheVolume(volumeId, {
          imageIds,
        });

        volume.load();

        // Create Segmentation
        const segmentationId = await createSegmentationForVolume(volumeId);
        await addSegmentationToToolGroup(toolGroupId, segmentationId);
        await addSegmentationToToolGroup(toolGroup3DId, segmentationId);

        // Update Store
        useStore.getState().addMask({ id: segmentationId, name: 'Mask 1' });

        const renderingEngine = getRenderingEngine(renderingEngineId);
        if (renderingEngine) {
            const viewportIds = ['AXIAL', 'SAGITTAL', 'CORONAL', '3D'];
            // Using unknown cast to bypass strict check if methods exist but types are missing
            // or iterating manually
            for (const viewportId of viewportIds) {
                const viewport = renderingEngine.getViewport(viewportId);
                // eslint-disable-next-line @typescript-eslint/no-explicit-any
                if (viewport && (viewport as any).setVolumes) {
                     // eslint-disable-next-line @typescript-eslint/no-explicit-any
                     await (viewport as any).setVolumes([{ volumeId }]);
                }
            }
            renderingEngine.render();
        }
      } catch (e) {
          console.error("Failed to load volume", e);
      }
    };

    if (imageIds.length > 0) {
        loadVolume();
    }
  }, [imageIds]);

  return (
    <div className="flex-1 bg-black grid grid-cols-2 grid-rows-2 gap-1 p-1 overflow-hidden">
      <div className="relative w-full h-full bg-black border border-slate-900/50">
        <div ref={elementRef1} className="w-full h-full" onContextMenu={e => e.preventDefault()} />
        <span className="absolute top-2 left-2 text-blue-500 font-bold text-xs pointer-events-none">AXIAL</span>
      </div>
      <div className="relative w-full h-full bg-black border border-slate-900/50">
        <div ref={elementRef2} className="w-full h-full" onContextMenu={e => e.preventDefault()} />
        <span className="absolute top-2 left-2 text-green-500 font-bold text-xs pointer-events-none">SAGITTAL</span>
      </div>
      <div className="relative w-full h-full bg-black border border-slate-900/50">
        <div ref={elementRef3} className="w-full h-full" onContextMenu={e => e.preventDefault()} />
        <span className="absolute top-2 left-2 text-red-500 font-bold text-xs pointer-events-none">CORONAL</span>
      </div>
      <div className="relative w-full h-full bg-black border border-slate-900/50">
        <div ref={elementRef4} className="w-full h-full" onContextMenu={e => e.preventDefault()} />
        <span className="absolute top-2 left-2 text-yellow-500 font-bold text-xs pointer-events-none">3D</span>
      </div>
    </div>
  );
};
