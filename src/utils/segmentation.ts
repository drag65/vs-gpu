import {
  segmentation,
  Enums as csToolsEnums,
} from '@cornerstonejs/tools';
import { volumeLoader } from '@cornerstonejs/core';
import type { Types } from '@cornerstonejs/core';
import { useStore } from './store';

export async function createSegmentationForVolume(volumeId: string) {
  const segmentationId = `SEGMENTATION_${volumeId}`;

  // Create a segmentation volume derived from the source volume
  // This operation is generally fast but we should ensure no duplicate segmentation is created if called twice
  // though volumeLoader usually handles caching.
  await volumeLoader.createAndCacheDerivedVolume(volumeId, {
    volumeId: segmentationId,
  });

  // Add the segmentation to the state
  segmentation.addSegmentations([
    {
      segmentationId,
      representation: {
        type: csToolsEnums.SegmentationRepresentations.Labelmap,
        data: {
          volumeId: segmentationId,
        },
      },
    },
  ]);

  return segmentationId;
}

export async function addSegmentationToToolGroup(toolGroupId: string, segmentationId: string) {
  await segmentation.addSegmentationRepresentations(toolGroupId, [
    {
      segmentationId,
      type: csToolsEnums.SegmentationRepresentations.Labelmap,
    },
  ]);

  // Set segment 1 as active by default for drawing
  segmentation.segmentIndex.setActiveSegmentIndex(segmentationId, 1);
}

export async function applyThreshold(min: number, max: number) {
  try {
    // Get active volume from store
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    const volumeId = (useStore.getState() as any).activeVolumeId;

    if (!volumeId) {
        console.warn("Threshold action skipped: No active volume loaded.");
        return;
    }

    const segmentationId = `SEGMENTATION_${volumeId}`;

  // Cast to specific type if needed, or use any. ImageVolume interface in 4.x has getScalarData on implementation but maybe not in type def if mismatch.
  // Using any to bypass TS error for now as we know it works at runtime for CPU volumes
  const volume = await volumeLoader.loadVolume(volumeId) as Types.IImageVolume;
  const segVolume = await volumeLoader.loadVolume(segmentationId) as Types.IImageVolume;

  if (!volume || !segVolume) return;

  // Use 'any' to access scalar data if types are restrictive
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const scalarData = (volume as any).getScalarData();
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const segData = (segVolume as any).getScalarData();

  // Simple thresholding
  // Note: Optimizations (web workers) usually needed for large volumes
  for (let i = 0; i < scalarData.length; i++) {
    const value = scalarData[i];
    if (value >= min && value <= max) {
      segData[i] = 1; // Segment 1
    } else {
      // Only overwrite if we want to clear. For additive thresholding, remove this else.
      // For now, let's say thresholding REPLACES the mask.
      segData[i] = 0;
    }
  }

  // Trigger update
  segmentation.triggerSegmentationEvents.triggerSegmentationDataModified(segmentationId);
  } catch (e) {
      console.error("Error in applyThreshold:", e);
  }
}
