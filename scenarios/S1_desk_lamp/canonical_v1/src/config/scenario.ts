export type ScenarioId = "S1_desk_lamp" | "S2_office_chair" | "S3_robot_arm";

export interface AnnotationSpec {
  id: string;
  targetNode: string;
  label: string;
  description: string;
}

export interface ScenarioConfig {
  id: ScenarioId;
  title: string;
  category: string;
  description: string;
  assetPath: string;
  colorableNodes: string[];
  colorPresets: Array<{ id: string; label: string; hex: string }>;
  annotations: AnnotationSpec[];
  camera: {
    defaultPos: [number, number, number];
    defaultTarget: [number, number, number];
    presets: {
      front: [number, number, number];
      side: [number, number, number];
      top: [number, number, number];
    };
  };
}

export const SCENARIOS: Record<ScenarioId, ScenarioConfig> = {
  S1_desk_lamp: {
    id: "S1_desk_lamp",
    title: "Articulated Desk Lamp",
    category: "Lighting / Low Complexity",
    description:
      "Minimalist adjustable desk lamp with matte finish and directional shade.",
    assetPath: "/assets/desk_lamp_ref.glb",
    colorableNodes: ["lamp_base", "lamp_shade"],
    colorPresets: [
      { id: "charcoal", label: "Charcoal", hex: "#2b2d42" },
      { id: "crimson", label: "Crimson Red", hex: "#c1121f" },
      { id: "sage", label: "Sage Green", hex: "#4f772d" },
    ],
    annotations: [
      {
        id: "ann-base",
        targetNode: "lamp_base",
        label: "Weighted Base",
        description: "Stable circular base with beveled top edge.",
      },
      {
        id: "ann-joint",
        targetNode: "lamp_joint",
        label: "Articulated Hinge",
        description: "Central pivot connecting lower and upper stems.",
      },
      {
        id: "ann-shade",
        targetNode: "lamp_shade",
        label: "Directional Shade",
        description: "Hollow frustum shade housing warm emissive bulb.",
      },
    ],
    camera: {
      defaultPos: [0.55, 0.42, 0.65],
      defaultTarget: [0, 0.21, 0],
      presets: {
        front: [0, 0.25, 0.85],
        side: [0.85, 0.25, 0],
        top: [0, 0.95, 0.15],
      },
    },
  },

  S2_office_chair: {
    id: "S2_office_chair",
    title: "Ergonomic Office Chair",
    category: "Furniture / Medium Complexity",
    description:
      "Swivel task chair with 5-star caster base, gas-lift cylinder, contoured seat, and dual armrests.",
    assetPath: "/assets/office_chair_ref.glb",
    colorableNodes: ["chair_seat", "chair_backrest"],
    colorPresets: [
      { id: "charcoal", label: "Charcoal Fabric", hex: "#2b2d42" },
      { id: "crimson", label: "Crimson Fabric", hex: "#c1121f" },
      { id: "sage", label: "Sage Fabric", hex: "#4f772d" },
    ],
    annotations: [
      {
        id: "ann-seat",
        targetNode: "chair_seat",
        label: "Contoured Seat",
        description: "Padded fabric seat cushion mounted on the gas-lift mechanism.",
      },
      {
        id: "ann-backrest",
        targetNode: "chair_backrest",
        label: "Lumbar Backrest",
        description: "Reclined ergonomic backrest connected via rear support spine.",
      },
      {
        id: "ann-base",
        targetNode: "chair_base",
        label: "5-Star Caster Base",
        description: "Symmetric five-leg rolling base for floor stability.",
      },
    ],
    camera: {
      defaultPos: [1.15, 0.95, 1.35],
      defaultTarget: [0, 0.5, 0],
      presets: {
        front: [0, 0.55, 1.85],
        side: [1.85, 0.55, 0],
        top: [0, 2.05, 0.25],
      },
    },
  },

  S3_robot_arm: {
    id: "S3_robot_arm",
    title: "Articulated Robot Arm",
    category: "Robotics / High Complexity",
    description:
      "Multi-joint industrial manipulator arm with rotating turret, dual linkage segments, and parallel jaw gripper.",
    assetPath: "/assets/robot_arm_ref.glb",
    colorableNodes: ["robot_turret", "robot_arm_lower", "robot_arm_upper"],
    colorPresets: [
      { id: "orange", label: "Industrial Orange", hex: "#e85d04" },
      { id: "charcoal", label: "Stealth Charcoal", hex: "#2b2d42" },
      { id: "sage", label: "Olive Green", hex: "#4f772d" },
    ],
    annotations: [
      {
        id: "ann-base",
        targetNode: "robot_base",
        label: "Pedestal Base",
        description: "Heavy flanged base anchoring the manipulator to the floor.",
      },
      {
        id: "ann-elbow",
        targetNode: "robot_joint_elbow",
        label: "Elbow Actuator",
        description: "High-torque cylindrical joint linking lower and upper arms.",
      },
      {
        id: "ann-wrist",
        targetNode: "robot_wrist",
        label: "Wrist & Gripper Mount",
        description: "Articulated wrist flange supporting the dual-jaw end effector.",
      },
    ],
    camera: {
      defaultPos: [0.82, 0.62, 0.95],
      defaultTarget: [0, 0.3, 0.05],
      presets: {
        front: [0, 0.35, 1.25],
        side: [1.25, 0.35, 0.05],
        top: [0, 1.35, 0.2],
      },
    },
  },
};

// Ganti nilai default di bawah ini atau atur lewat .env (VITE_SCENARIO=S2_office_chair)
const ACTIVE_SCENARIO_ID: ScenarioId =
  (import.meta.env.VITE_SCENARIO as ScenarioId) || "S1_desk_lamp";

export const SCENARIO_CONFIG: ScenarioConfig = SCENARIOS[ACTIVE_SCENARIO_ID];