import { create } from 'zustand';

export interface AppState {
  activeTool: string;
  setActiveTool: (tool: string) => void;
  imageIds: string[];
  setImageIds: (ids: string[]) => void;
  masks: { id: string, name: string, visible: boolean }[];
  addMask: (mask: { id: string, name: string }) => void;
  toggleMaskVisibility: (id: string) => void;
}

export const useStore = create<AppState>((set) => ({
  activeTool: 'WindowLevel',
  setActiveTool: (tool) => set({ activeTool: tool }),
  imageIds: [],
  setImageIds: (ids) => set({ imageIds: ids }),
  masks: [],
  addMask: (mask) => set((state) => ({ masks: [...state.masks, { ...mask, visible: true }] })),
  toggleMaskVisibility: (id) => set((state) => ({
    masks: state.masks.map(m => m.id === id ? { ...m, visible: !m.visible } : m)
  })),
}));
