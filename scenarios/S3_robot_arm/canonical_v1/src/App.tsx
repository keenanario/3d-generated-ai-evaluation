import { useCallback, useMemo, useState } from "react";
import { useGLTF } from "@react-three/drei";
import { SCENARIO_CONFIG } from "./config/scenario";
import { ErrorBoundary } from "./components/ErrorBoundary";
import { SceneViewer } from "./components/SceneViewer";
import { ControlPanel } from "./components/ControlPanel";
import "./App.css";

interface CameraCommand {
  pos: [number, number, number];
  target: [number, number, number];
  seq: number;
}

export function App() {
  const [selectedColor, setSelectedColor] = useState<string>(
    SCENARIO_CONFIG.colorPresets[0].hex
  );
  const [showAnnotations, setShowAnnotations] = useState<boolean>(false);
  const [activeAnnotationId, setActiveAnnotationId] = useState<string | null>(null);
  const [cameraCommand, setCameraCommand] = useState<CameraCommand | null>(null);
  const [retryKey, setRetryKey] = useState<number>(0);
  const [isLoaded, setIsLoaded] = useState<boolean>(false);

  const handleModelLoaded = useCallback(() => {
    setIsLoaded(true);
  }, []);

  const activeAnnotation = useMemo(() => {
    if (!activeAnnotationId) return null;
    return SCENARIO_CONFIG.annotations.find((a) => a.id === activeAnnotationId) ?? null;
  }, [activeAnnotationId]);

  const handleResetCamera = useCallback(() => {
    setCameraCommand((prev) => ({
      pos: SCENARIO_CONFIG.camera.defaultPos,
      target: SCENARIO_CONFIG.camera.defaultTarget,
      seq: (prev?.seq ?? 0) + 1,
    }));
  }, []);

  const handleSelectCameraPreset = useCallback((preset: "front" | "side" | "top") => {
    setCameraCommand((prev) => ({
      pos: SCENARIO_CONFIG.camera.presets[preset],
      target: SCENARIO_CONFIG.camera.defaultTarget,
      seq: (prev?.seq ?? 0) + 1,
    }));
  }, []);

  const handleToggleAnnotations = useCallback(() => {
    setShowAnnotations((prev) => {
      const next = !prev;
      if (!next) setActiveAnnotationId(null);
      return next;
    });
  }, []);

  const handleRetry = useCallback(() => {
    setIsLoaded(false);
    useGLTF.clear(SCENARIO_CONFIG.assetPath);
    setRetryKey((k) => k + 1);
  }, []);

  return (
    <main className="app-layout">
      <div className="viewport-container">
        {!isLoaded && (
          <div
            data-testid="loading-indicator"
            className="loading-indicator"
            style={{
              position: "absolute",
              top: "50%",
              left: "50%",
              transform: "translate(-50%, -50%)",
              zIndex: 10,
              pointerEvents: "none",
            }}
          >
            Loading 3D Model...
          </div>
        )}

        <ErrorBoundary key={retryKey} onRetry={handleRetry}>
          <SceneViewer
            selectedColor={selectedColor}
            showAnnotations={showAnnotations}
            onSelectAnnotation={setActiveAnnotationId}
            cameraCommand={cameraCommand}
            onLoaded={handleModelLoaded}
          />
        </ErrorBoundary>
      </div>

      <ControlPanel
        selectedColor={selectedColor}
        onSelectColor={setSelectedColor}
        showAnnotations={showAnnotations}
        onToggleAnnotations={handleToggleAnnotations}
        activeAnnotation={activeAnnotation}
        onResetCamera={handleResetCamera}
        onSelectCameraPreset={handleSelectCameraPreset}
      />
    </main>
  );
}

export default App;