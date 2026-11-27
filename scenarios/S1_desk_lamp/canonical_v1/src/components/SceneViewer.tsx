import React, { useEffect, useMemo, useRef, useState } from "react";
import { Canvas, useThree } from "@react-three/fiber";
import { Html, OrbitControls, useGLTF } from "@react-three/drei";
import * as THREE from "three";
import type { OrbitControls as OrbitControlsImpl } from "three-stdlib";
import { SCENARIO_CONFIG } from "../config/scenario";
import { Suspense } from "react";

interface SceneContentProps {
  selectedColor: string;
  showAnnotations: boolean;
  onSelectAnnotation: (id: string) => void;
  cameraCommand: { pos: [number, number, number]; target: [number, number, number]; seq: number } | null;
  onLoadError: (msg: string) => void;
  onLoaded: () => void;
}

const SceneContent: React.FC<SceneContentProps> = ({
  selectedColor,
  showAnnotations,
  onSelectAnnotation,
  cameraCommand,
  onLoaded,
}) => {
  const { scene } = useGLTF(SCENARIO_CONFIG.assetPath);
  const { camera } = useThree();
  const controlsRef = useRef<OrbitControlsImpl | null>(null);
  const [nodePositions, setNodePositions] = useState<Record<string, [number, number, number]>>({});

  // Clone material per mesh agar perubahan warna tidak merembet ke node lain secara tidak sengaja
  const clonedScene = useMemo(() => {
    const clone = scene.clone(true);
    clone.traverse((obj) => {
      if ((obj as THREE.Mesh).isMesh) {
        const mesh = obj as THREE.Mesh;
        mesh.castShadow = true;
        mesh.receiveShadow = true;
        if (mesh.material) {
          mesh.material = Array.isArray(mesh.material)
            ? mesh.material.map((m) => m.clone())
            : mesh.material.clone();
        }
      }
    });
    return clone;
  }, [scene]);

  // 1. Update warna hanya pada colorableNodes
  useEffect(() => {
    const targetColor = new THREE.Color(selectedColor);
    SCENARIO_CONFIG.colorableNodes.forEach((nodeName) => {
      const obj = clonedScene.getObjectByName(nodeName);
      if (obj) {
        obj.traverse((child) => {
          const mesh = child as THREE.Mesh;
          if (mesh.isMesh && mesh.material && "color" in mesh.material) {
            (mesh.material as THREE.MeshStandardMaterial).color.copy(targetColor);
          }
        });
      }
    });
  }, [clonedScene, selectedColor]);

  // 2. Hitung titik tengah (bounding box center) setiap targetNode untuk anotasi 3D
  useEffect(() => {
    clonedScene.updateMatrixWorld(true);
    const positions: Record<string, [number, number, number]> = {};
    SCENARIO_CONFIG.annotations.forEach((ann) => {
      const obj = clonedScene.getObjectByName(ann.targetNode);
      if (obj) {
        const box = new THREE.Box3().setFromObject(obj);
        const center = new THREE.Vector3();
        box.getCenter(center);
        positions[ann.targetNode] = [center.x, center.y, center.z];
      }
    });
    setNodePositions(positions);
  }, [clonedScene]);

  useEffect(() => {
    onLoaded();
  }, [clonedScene, onLoaded]);

  // 3. Eksekusi perintah Reset / Preset Kamera
  useEffect(() => {
    if (!cameraCommand || !controlsRef.current) return;
    const controls = controlsRef.current;
    const prevDamping = controls.enableDamping;

    // Flush sisa sphericalDelta & panOffset
    controls.enableDamping = false;
    controls.update();

    // Pindahkan kamera & target secara presisi
    camera.position.set(...cameraCommand.pos);
    controls.target.set(...cameraCommand.target);
    controls.update();

    // Kembalikan state damping
    controls.enableDamping = prevDamping;
  }, [camera, cameraCommand]);

  // 4. Daftarkan kontrak window.__SCENE_DEBUG__ untuk Playwright
  useEffect(() => {
    window.__SCENE_DEBUG__ = {
      getCameraPosition: () => [camera.position.x, camera.position.y, camera.position.z],
      getControlsTarget: () => {
        const t = controlsRef.current?.target ?? new THREE.Vector3();
        return [t.x, t.y, t.z];
      },
      getLoadedNodeNames: () => {
        const names: string[] = [];
        clonedScene.traverse((o) => {
          if (o.name) names.push(o.name);
        });
        return names;
      },
      getNodeMaterialColor: (nodeName: string) => {
        const obj = clonedScene.getObjectByName(nodeName);
        if (!obj) return null;
        let hex: string | null = null;
        obj.traverse((child) => {
          const mesh = child as THREE.Mesh;
          if (!hex && mesh.isMesh && mesh.material && "color" in mesh.material) {
            hex = `#${(mesh.material as THREE.MeshStandardMaterial).color.getHexString()}`;
          }
        });
        return hex;
      },
      getActiveAnnotations: () =>
        SCENARIO_CONFIG.annotations.map((a) => ({
          id: a.id,
          targetNode: a.targetNode,
          visible: showAnnotations,
        })),
      isModelLoaded: () => true,
      getLastError: () => null,
    };
  }, [camera, clonedScene, showAnnotations]);

  return (
    <>
      <color attach="background" args={["#F3F4F6"]} />
      <hemisphereLight intensity={0.7} groundColor="#d1d5db" />
      <directionalLight position={[3, 5, 4]} intensity={1.2} castShadow />
      <directionalLight position={[-3, 2, -2]} intensity={0.4} />
      <primitive object={clonedScene} />

      {showAnnotations &&
        SCENARIO_CONFIG.annotations.map((ann) => {
          const pos = nodePositions[ann.targetNode];
          if (!pos) return null;
          return (
            <Html key={ann.id} position={pos} center distanceFactor={2}>
              <button
                data-testid={`hotspot-${ann.id}`}
                onClick={() => onSelectAnnotation(ann.id)}
                style={{
                  background: "#111827",
                  color: "#fff",
                  border: "2px solid #fff",
                  borderRadius: "9999px",
                  padding: "2px 8px",
                  fontSize: "11px",
                  cursor: "pointer",
                  whiteSpace: "nowrap",
                }}
              >
                {ann.label}
              </button>
            </Html>
          );
        })}

      <OrbitControls
        ref={controlsRef}
        target={SCENARIO_CONFIG.camera.defaultTarget}
        enableDamping
        minDistance={0.3}
        maxDistance={4.0}
      />
    </>
  );
};

export interface SceneViewerProps {
  selectedColor: string;
  showAnnotations: boolean;
  onSelectAnnotation: (id: string) => void;
  cameraCommand: {
    pos: [number, number, number];
    target: [number, number, number];
    seq: number;
  } | null;
  onLoaded: () => void;
}

export const SceneViewer: React.FC<SceneViewerProps> = ({
  selectedColor,
  showAnnotations,
  onSelectAnnotation,
  cameraCommand,
  onLoaded,
}) => {
  return (
    <Canvas
      shadows
      dpr={[1, 2]}
      camera={{
        position: SCENARIO_CONFIG.camera.defaultPos,
        fov: 45,
        near: 0.01,
        far: 100,
      }}
      style={{ width: "100%", height: "100%" }}
    >
      <Suspense fallback={null}>
        <SceneContent
          selectedColor={selectedColor}
          showAnnotations={showAnnotations}
          onSelectAnnotation={onSelectAnnotation}
          cameraCommand={cameraCommand}
          onLoadError={() => {}}
          onLoaded={onLoaded}
        />
      </Suspense>
    </Canvas>
  );
};