export type ScenarioId = "S1_desk_lamp" | "S2_office_chair" | "S3_robot_arm";

export interface ScenarioTestMeta {
  id: ScenarioId;
  requiredNodes: string[];
  colorableNodes: string[];
  untouchedNode: string; // Node yang warnanya TIDAK BOLEH berubah saat ganti warna
  colorPresets: Array<{ id: string; hex: string }>;
  annotations: Array<{ id: string; targetNode: string; label: string }>;
}

export const SCENARIO_META: Record<ScenarioId, ScenarioTestMeta> = {
  S1_desk_lamp: {
    id: "S1_desk_lamp",
    requiredNodes: [
      "lamp_base",
      "lamp_stem_lower",
      "lamp_joint",
      "lamp_stem_upper",
      "lamp_shade",
      "lamp_bulb",
    ],
    colorableNodes: ["lamp_base", "lamp_shade"],
    untouchedNode: "lamp_stem_lower",
    colorPresets: [
      { id: "charcoal", hex: "#2b2d42" },
      { id: "crimson", hex: "#c1121f" },
      { id: "sage", hex: "#4f772d" },
    ],
    annotations: [
      { id: "ann-base", targetNode: "lamp_base", label: "Weighted Base" },
      { id: "ann-joint", targetNode: "lamp_joint", label: "Articulated Hinge" },
      { id: "ann-shade", targetNode: "lamp_shade", label: "Directional Shade" },
    ],
  },
  S2_office_chair: {
    id: "S2_office_chair",
    requiredNodes: [
      "chair_base",
      "chair_cylinder",
      "chair_seat",
      "chair_backrest",
      "chair_armrest_left",
      "chair_armrest_right",
    ],
    colorableNodes: ["chair_seat", "chair_backrest"],
    untouchedNode: "chair_base",
    colorPresets: [
      { id: "charcoal", hex: "#2b2d42" },
      { id: "crimson", hex: "#c1121f" },
      { id: "sage", hex: "#4f772d" },
    ],
    annotations: [
      { id: "ann-seat", targetNode: "chair_seat", label: "Contoured Seat" },
      { id: "ann-backrest", targetNode: "chair_backrest", label: "Lumbar Backrest" },
      { id: "ann-base", targetNode: "chair_base", label: "5-Star Caster Base" },
    ],
  },
  S3_robot_arm: {
    id: "S3_robot_arm",
    requiredNodes: [
      "robot_base",
      "robot_turret",
      "robot_joint_shoulder",
      "robot_arm_lower",
      "robot_joint_elbow",
      "robot_arm_upper",
      "robot_wrist",
      "robot_gripper_left",
      "robot_gripper_right",
    ],
    colorableNodes: ["robot_turret", "robot_arm_lower", "robot_arm_upper"],
    untouchedNode: "robot_base",
    colorPresets: [
      { id: "orange", hex: "#e85d04" },
      { id: "charcoal", hex: "#2b2d42" },
      { id: "sage", hex: "#4f772d" },
    ],
    annotations: [
      { id: "ann-base", targetNode: "robot_base", label: "Pedestal Base" },
      { id: "ann-elbow", targetNode: "robot_joint_elbow", label: "Elbow Actuator" },
      { id: "ann-wrist", targetNode: "robot_wrist", label: "Wrist & Gripper Mount" },
    ],
  },
};

export function getActiveScenario(): ScenarioTestMeta {
  const id = (process.env.SCENARIO_ID || "S1_desk_lamp") as ScenarioId;
  if (!SCENARIO_META[id]) {
    throw new Error(`Unknown SCENARIO_ID: ${id}`);
  }
  return SCENARIO_META[id];
}