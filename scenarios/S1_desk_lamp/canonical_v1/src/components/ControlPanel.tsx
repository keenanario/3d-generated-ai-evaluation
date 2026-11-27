import React from "react";
import { SCENARIO_CONFIG, type AnnotationSpec } from "../config/scenario";

interface ControlPanelProps {
  selectedColor: string;
  onSelectColor: (hex: string) => void;
  showAnnotations: boolean;
  onToggleAnnotations: () => void;
  activeAnnotation: AnnotationSpec | null;
  onResetCamera: () => void;
  onSelectCameraPreset: (preset: "front" | "side" | "top") => void;
}

export const ControlPanel: React.FC<ControlPanelProps> = ({
  selectedColor,
  onSelectColor,
  showAnnotations,
  onToggleAnnotations,
  activeAnnotation,
  onResetCamera,
  onSelectCameraPreset,
}) => {
  return (
    <aside className="control-panel">
      {/* V0: Object Information Panel */}
      <section data-testid="info-panel" className="panel-section">
        <span className="badge">{SCENARIO_CONFIG.category}</span>
        <h1 className="panel-title">{SCENARIO_CONFIG.title}</h1>
        <p className="panel-desc">{SCENARIO_CONFIG.description}</p>
      </section>

      {/* V0 & V1: Camera Controls & Presets */}
      <section className="panel-section">
        <h2 className="section-heading">Camera Controls</h2>
        <div className="btn-grid-3">
          <button
            type="button"
            data-testid="cam-preset-front"
            className="btn"
            onClick={() => onSelectCameraPreset("front")}
          >
            Front
          </button>
          <button
            type="button"
            data-testid="cam-preset-side"
            className="btn"
            onClick={() => onSelectCameraPreset("side")}
          >
            Side
          </button>
          <button
            type="button"
            data-testid="cam-preset-top"
            className="btn"
            onClick={() => onSelectCameraPreset("top")}
          >
            Top
          </button>
        </div>
        <button
          type="button"
          data-testid="reset-camera-btn"
          className="btn btn-secondary btn-full"
          onClick={onResetCamera}
        >
          Reset Camera
        </button>
      </section>

      {/* V1: Per-Part Material / Color Switcher */}
      <section data-testid="color-switcher" className="panel-section">
        <h2 className="section-heading">Finish Color</h2>
        <div className="color-list">
          {SCENARIO_CONFIG.colorPresets.map((preset) => {
            const isActive = selectedColor.toLowerCase() === preset.hex.toLowerCase();
            return (
              <button
                key={preset.id}
                type="button"
                data-testid={`color-preset-${preset.id}`}
                className={`color-btn ${isActive ? "active" : ""}`}
                onClick={() => onSelectColor(preset.hex)}
              >
                <span
                  className="color-swatch"
                  style={{ backgroundColor: preset.hex }}
                />
                <span>{preset.label}</span>
              </button>
            );
          })}
        </div>
      </section>

      {/* V1: Interactive 3D Annotations */}
      <section className="panel-section">
        <h2 className="section-heading">Annotations</h2>
        <button
          type="button"
          data-testid="toggle-annotations-btn"
          className={`btn btn-full ${showAnnotations ? "btn-primary" : ""}`}
          onClick={onToggleAnnotations}
        >
          {showAnnotations ? "Hide 3D Annotations" : "Show 3D Annotations"}
        </button>

        {showAnnotations && activeAnnotation && (
          <div data-testid="annotation-detail" className="annotation-card">
            <strong>{activeAnnotation.label}</strong>
            <p>{activeAnnotation.description}</p>
            <small>Target node: {activeAnnotation.targetNode}</small>
          </div>
        )}
      </section>
    </aside>
  );
};