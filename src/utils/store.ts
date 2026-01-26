import { create } from 'zustand';

interface AppState {
  activeTool: string;
  setActiveTool: (tool: string) => void;
  imageIds: string[];
  setImageIds: (ids: string[]) => void;
}

export const useStore = create<AppState>((set) => ({
  activeTool: 'WindowLevel',
  setActiveTool: (tool) => set({ activeTool: tool }),
  imageIds: [],
  setImageIds: (ids) => set({ imageIds: ids }),
}));
