export interface SceneDebugHandle {
  getCameraPosition: () => [number, number, number];
  getControlsTarget: () => [number, number, number];
  getLoadedNodeNames: () => string[];
  getNodeMaterialColor: (nodeName: string) => string | null; // hex string e.g. "#2b2d42"
  getActiveAnnotations: () => Array<{ id: string; targetNode: string; visible: boolean }>;
  isModelLoaded: () => boolean;
  getLastError: () => string | null;
}

declare global {
  interface Window {
    __SCENE_DEBUG__?: SceneDebugHandle;
  }
}