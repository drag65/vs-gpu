import {
  init as csInit,
  volumeLoader,
  metaData,
} from '@cornerstonejs/core';
import { cornerstoneStreamingImageVolumeLoader } from '@cornerstonejs/streaming-image-volume-loader';
import {
  init as csToolsInit,
  PanTool,
  WindowLevelTool,
  StackScrollTool,
  ZoomTool,
  TrackballRotateTool,
  BrushTool,
  addTool,
} from '@cornerstonejs/tools';
import cornerstoneDICOMImageLoader from '@cornerstonejs/dicom-image-loader';

let initialized = false;

export async function initCornerstone() {
  if (initialized) return;

  await csInit();
  await csToolsInit();

  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  volumeLoader.registerVolumeLoader('cornerstoneStreamingImageVolume', cornerstoneStreamingImageVolumeLoader as any);

  metaData.addProvider(
    (type, imageId) => {
      return cornerstoneDICOMImageLoader.wadouri.metaData.metaDataProvider(type, imageId);
    },
    10000
  );

  addTool(PanTool);
  addTool(WindowLevelTool);
  addTool(StackScrollTool);
  addTool(ZoomTool);
  addTool(TrackballRotateTool);
  addTool(BrushTool);

  cornerstoneDICOMImageLoader.init({
    maxWebWorkers: navigator.hardwareConcurrency || 1,
  });

  initialized = true;
}
