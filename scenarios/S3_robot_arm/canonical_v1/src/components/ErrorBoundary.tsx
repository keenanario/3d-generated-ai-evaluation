import { Component, type ErrorInfo, type ReactNode } from "react";

interface ErrorBoundaryProps {
  children: ReactNode;
  onRetry: () => void;
}

interface ErrorBoundaryState {
  hasError: boolean;
  errorMessage: string | null;
}

export class ErrorBoundary extends Component<ErrorBoundaryProps, ErrorBoundaryState> {
  constructor(props: ErrorBoundaryProps) {
    super(props);
    this.state = {
      hasError: false,
      errorMessage: null,
    };
  }

  static getDerivedStateFromError(error: Error): ErrorBoundaryState {
    return {
      hasError: true,
      errorMessage: error.message || "Failed to load 3D asset.",
    };
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    console.error("[3D Viewer ErrorBoundary]", error, info);

    // Pastikan kontrak debug tetap tersedia saat aset gagal dimuat
    window.__SCENE_DEBUG__ = {
      getCameraPosition: () => [0, 0, 0],
      getControlsTarget: () => [0, 0, 0],
      getLoadedNodeNames: () => [],
      getNodeMaterialColor: () => null,
      getActiveAnnotations: () => [],
      isModelLoaded: () => false,
      getLastError: () => error.message || "Failed to load 3D asset.",
    };
  }

  handleRetry = () => {
    this.setState({ hasError: false, errorMessage: null });
    this.props.onRetry();
  };

  render() {
    if (this.state.hasError) {
      return (
        <div data-testid="error-fallback" className="error-fallback">
          <h3>Failed to Load 3D Scene</h3>
          <p>{this.state.errorMessage}</p>
          <button
            type="button"
            data-testid="retry-btn"
            className="btn btn-primary"
            onClick={this.handleRetry}
          >
            Retry Loading
          </button>
        </div>
      );
    }

    return this.props.children;
  }
}