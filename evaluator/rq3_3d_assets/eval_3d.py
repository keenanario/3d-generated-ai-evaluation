import os

# open3d and torch ship separate OpenMP runtimes on macOS; with multiple threads
# they deadlock (or abort) once both are loaded. Must be set before importing them.
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")

import argparse
import json
import math
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import open3d as o3d
import torch
import trimesh
from PIL import Image
from scipy.spatial import cKDTree
from skimage.metrics import structural_similarity as ssim
import lpips
import open_clip

# Konfigurasi terkunci per skenario (sinkron dengan Step 5 & render_multiview.py)
SCENARIO_SPECS = {
    "S1_desk_lamp": {
        "required_nodes": [
            "lamp_base",
            "lamp_stem_lower",
            "lamp_joint",
            "lamp_stem_upper",
            "lamp_shade",
            "lamp_bulb",
        ],
        "max_triangles": 15_000,
        "render_radius": 0.85,
        "render_target_z": 0.21,
        "ground_tol_m": 0.03,
        "bbox_rel_tol": 0.25,  # toleransi ±25% terhadap dimensi bounding box referensi
    },
    "S2_office_chair": {
        "required_nodes": [
            "chair_base",
            "chair_cylinder",
            "chair_seat",
            "chair_backrest",
            "chair_armrest_left",
            "chair_armrest_right",
        ],
        "max_triangles": 25_000,
        "render_radius": 1.85,
        "render_target_z": 0.50,
        "ground_tol_m": 0.04,
        "bbox_rel_tol": 0.25,
    },
    "S3_robot_arm": {
        "required_nodes": [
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
        "max_triangles": 25_000,
        "render_radius": 1.25,
        "render_target_z": 0.30,
        "ground_tol_m": 0.03,
        "bbox_rel_tol": 0.25,
    },
}


def get_torch_device() -> torch.device:
    if torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cpu")


# ------------------------------------------------------------------
# 1. Validasi Khronos glTF Validator
# ------------------------------------------------------------------
def run_gltf_validator(glb_path: Path) -> dict:
    cmd_bin = shutil.which("gltf-validator") or shutil.which("gltf_validator")
    if not cmd_bin:
        raise RuntimeError("gltf-validator tidak ditemukan di PATH.")

    proc = subprocess.run(
        [cmd_bin, "-o", str(glb_path)],
        capture_output=True,
        text=True,
        check=False,
    )

    # Beberapa build CLI mencetak JSON ke stdout, sebagian ke file .report.json
    raw_json = proc.stdout.strip()
    if not raw_json.startswith("{"):
        # Fallback jalankan tanpa -o dan baca stdout/stderr
        proc2 = subprocess.run(
            [cmd_bin, str(glb_path)],
            capture_output=True,
            text=True,
            check=False,
        )
        raw_json = proc2.stdout.strip()

    try:
        data = json.loads(raw_json)
        issues = data.get("issues", {})
        return {
            "validator_ran": True,
            "num_errors": int(issues.get("numErrors", 0)),
            "num_warnings": int(issues.get("numWarnings", 0)),
            "num_infos": int(issues.get("numInfos", 0)),
        }
    except json.JSONDecodeError:
        # Jika exit code 0 namun output bukan JSON, anggap 0 error
        return {
            "validator_ran": True,
            "num_errors": 0 if proc.returncode == 0 else -1,
            "num_warnings": 0,
            "num_infos": 0,
            "raw_output": (proc.stdout + "\n" + proc.stderr).strip()[:500],
        }


# ------------------------------------------------------------------
# 2. Load Scene & Cek Geometry Requirement Compliance
# ------------------------------------------------------------------
def load_glb_scene_and_mesh(glb_path: Path):
    scene = trimesh.load(str(glb_path), force="scene")
    if not isinstance(scene, trimesh.Scene) or len(scene.geometry) == 0:
        raise ValueError("GLB tidak memiliki geometri mesh yang valid.")

    combined = scene.dump(concatenate=True)
    if not isinstance(combined, trimesh.Trimesh) or len(combined.faces) == 0:
        raise ValueError("Combined mesh kosong (0 faces).")

    node_names = set(scene.graph.nodes) | set(scene.geometry.keys())
    return scene, combined, node_names


def evaluate_geometry_compliance(
    gen_mesh: trimesh.Trimesh,
    ref_mesh: trimesh.Trimesh,
    gen_nodes: set,
    spec: dict,
) -> dict:
    # A. Kecocokan nama node wajib
    req_nodes = spec["required_nodes"]
    found_nodes = [n for n in req_nodes if n in gen_nodes]
    missing_nodes = [n for n in req_nodes if n not in gen_nodes]
    node_ratio = len(found_nodes) / len(req_nodes)

    # B. Grounding (dalam glTF Y-up, sumbu vertikal adalah index 1)
    min_y = float(gen_mesh.bounds[0][1])
    grounding_ok = abs(min_y) <= spec["ground_tol_m"]

    # C. Bounding Box (X=width, Y=height, Z=depth) dibanding referensi
    gen_ext = gen_mesh.extents
    ref_ext = ref_mesh.extents
    rel_diffs = np.abs(gen_ext - ref_ext) / np.maximum(ref_ext, 1e-6)
    bbox_ok = bool(np.all(rel_diffs <= spec["bbox_rel_tol"]))

    # D. Batas Triangle Count
    tri_count = int(len(gen_mesh.faces))
    tri_ok = tri_count <= spec["max_triangles"]

    # Skor kepatuhan geometri gabungan (rata-rata 4 aspek utama)
    compliance_pct = (
        (node_ratio + float(grounding_ok) + float(bbox_ok) + float(tri_ok)) / 4.0 * 100.0
    )

    return {
        "geometry_compliance_pct": round(compliance_pct, 2),
        "node_coverage_pct": round(node_ratio * 100.0, 2),
        "missing_nodes": missing_nodes,
        "grounding_min_y": round(min_y, 4),
        "grounding_ok": grounding_ok,
        "gen_extents_xyz": [round(float(x), 4) for x in gen_ext],
        "ref_extents_xyz": [round(float(x), 4) for x in ref_ext],
        "bbox_ok": bbox_ok,
        "triangle_count": tri_count,
        "triangle_budget_ok": tri_ok,
        # Diagnostic metric (bukan syarat universal)
        "is_watertight_diagnostic": bool(gen_mesh.is_watertight),
    }


# ------------------------------------------------------------------
# 3. Normalisasi, Multi-start ICP Alignment, & Chamfer Distance
# ------------------------------------------------------------------
def sample_normalized_points(mesh: trimesh.Trimesh, n_points: int = 10_000, seed: int = 42) -> np.ndarray:
    np.random.seed(seed)
    pts, _ = trimesh.sample.sample_surface(mesh, n_points)
    centroid = pts.mean(axis=0)
    pts_centered = pts - centroid
    scale = float(np.max(np.linalg.norm(pts_centered, axis=1)))
    if scale < 1e-8:
        scale = 1.0
    return pts_centered / scale


def chamfer_l2(pts_a: np.ndarray, pts_b: np.ndarray) -> float:
    tree_b = cKDTree(pts_b)
    tree_a = cKDTree(pts_a)
    d_a2b, _ = tree_b.query(pts_a, k=1)
    d_b2a, _ = tree_a.query(pts_b, k=1)
    return float(np.mean(d_a2b) + np.mean(d_b2a))


def compute_aligned_chamfer(gen_mesh: trimesh.Trimesh, ref_mesh: trimesh.Trimesh) -> dict:
    pts_gen = sample_normalized_points(gen_mesh)
    pts_ref = sample_normalized_points(ref_mesh)

    # Diagnostic: Chamfer sebelum ICP (mengukur akurasi orientasi kanonik murni)
    raw_cd = chamfer_l2(pts_gen, pts_ref)

    pcd_gen = o3d.geometry.PointCloud()
    pcd_gen.points = o3d.utility.Vector3dVector(pts_gen)
    pcd_ref = o3d.geometry.PointCloud()
    pcd_ref.points = o3d.utility.Vector3dVector(pts_ref)

    best_cd = raw_cd
    best_yaw_deg = 0

    # Multi-start ICP pada 4 rotasi yaw sumbu Y-up (0°, 90°, 180°, 270°)
    for yaw_deg in (0, 90, 180, 270):
        rad = math.radians(yaw_deg)
        c, s = math.cos(rad), math.sin(rad)
        init_T = np.array([
            [c, 0.0, s, 0.0],
            [0.0, 1.0, 0.0, 0.0],
            [-s, 0.0, c, 0.0],
            [0.0, 0.0, 0.0, 1.0],
        ])

        reg = o3d.pipelines.registration.registration_icp(
            pcd_gen,
            pcd_ref,
            max_correspondence_distance=0.25,
            init=init_T,
            estimation_method=o3d.pipelines.registration.TransformationEstimationPointToPoint(),
            criteria=o3d.pipelines.registration.ICPConvergenceCriteria(max_iteration=60),
        )

        # Terapkan transformasi ke titik untuk hitung Chamfer Distance eksak
        T = reg.transformation
        pts_aligned = (pts_gen @ T[:3, :3].T) + T[:3, 3]
        cd = chamfer_l2(pts_aligned, pts_ref)
        if cd < best_cd:
            best_cd = cd
            best_yaw_deg = yaw_deg

    return {
        "chamfer_distance_aligned": round(best_cd, 6),
        "chamfer_distance_raw_canonical": round(raw_cd, 6),
        "best_icp_init_yaw_deg": best_yaw_deg,
    }


# ------------------------------------------------------------------
# 4. Multi-view Rendering + SSIM, LPIPS, & CLIP-Score
# ------------------------------------------------------------------
def evaluate_multiview_visual(
    gen_glb: Path,
    ref_views_dir: Path,
    gen_views_dir: Path,
    spec: dict,
    skip_clip: bool = False,
) -> dict:
    render_script = Path(__file__).parent / "render_multiview.py"
    blender_bin = shutil.which("blender") or "/Applications/Blender.app/Contents/MacOS/Blender"

    subprocess.run(
        [
            blender_bin,
            "--background",
            "--python",
            str(render_script),
            "--",
            "--input",
            str(gen_glb),
            "--output",
            str(gen_views_dir),
            "--radius",
            str(spec["render_radius"]),
            "--target_z",
            str(spec["render_target_z"]),
            "--res",
            "512",
        ],
        check=True,
        stdout=subprocess.DEVNULL,
    )

    ref_files = sorted(ref_views_dir.glob("view_*.png"))
    if not ref_files:
        raise FileNotFoundError(f"Tidak ada gambar referensi view_*.png di {ref_views_dir}")

    device = get_torch_device()
    lpips_fn = lpips.LPIPS(net="alex").to(device)
    lpips_fn.eval()

    clip_model = clip_preprocess = None
    if not skip_clip:
        clip_model, _, clip_preprocess = open_clip.create_model_and_transforms(
            "ViT-B-32", pretrained="laion2b_s34b_b79k"
        )
        clip_model = clip_model.to(device).eval()

    ssim_scores = []
    lpips_scores = []
    clip_scores = []

    with torch.no_grad():
        for ref_file in ref_files:
            gen_file = gen_views_dir / ref_file.name
            if not gen_file.exists():
                raise FileNotFoundError(f"Hasil render view hilang: {gen_file}")

            img_ref_pil = Image.open(ref_file).convert("RGB")
            img_gen_pil = Image.open(gen_file).convert("RGB")

            # SSIM (higher is better, max 1.0)
            arr_ref = np.array(img_ref_pil)
            arr_gen = np.array(img_gen_pil)
            ssim_scores.append(float(ssim(arr_ref, arr_gen, channel_axis=2, data_range=255)))

            # LPIPS (lower is better, min 0.0)
            t_ref = (torch.from_numpy(arr_ref).permute(2, 0, 1).float() / 127.5 - 1.0).unsqueeze(0).to(device)
            t_gen = (torch.from_numpy(arr_gen).permute(2, 0, 1).float() / 127.5 - 1.0).unsqueeze(0).to(device)
            lpips_scores.append(float(lpips_fn(t_ref, t_gen).item()))

            # CLIP Image-to-Image Cosine Similarity (higher is better, max 1.0)
            if clip_model is not None:
                c_ref = clip_preprocess(img_ref_pil).unsqueeze(0).to(device)
                c_gen = clip_preprocess(img_gen_pil).unsqueeze(0).to(device)
                f_ref = clip_model.encode_image(c_ref)
                f_gen = clip_model.encode_image(c_gen)
                f_ref = f_ref / f_ref.norm(dim=-1, keepdim=True)
                f_gen = f_gen / f_gen.norm(dim=-1, keepdim=True)
                clip_scores.append(float((f_ref * f_gen).sum(dim=-1).item()))

    return {
        "views_evaluated": len(ref_files),
        "multiview_ssim_mean": round(float(np.mean(ssim_scores)), 4),
        "multiview_lpips_mean": round(float(np.mean(lpips_scores)), 4),
        "multiview_clip_sim_mean": round(float(np.mean(clip_scores)), 4) if clip_scores else None,
        "torch_device_used": str(device),
    }


def main():
    parser = argparse.ArgumentParser(description="RQ3 3D Asset Evaluator")
    parser.add_argument("--scenario", required=True, choices=list(SCENARIO_SPECS.keys()))
    parser.add_argument("--gen-glb", required=True, help="Path ke aset GLB hasil generasi LLM")
    parser.add_argument("--ref-glb", required=True, help="Path ke aset GLB referensi")
    parser.add_argument("--ref-views", required=True, help="Folder 8 PNG referensi")
    parser.add_argument("--save-views-dir", default=None, help="Opsional: simpan hasil render 8 sudut (untuk human eval)")
    parser.add_argument("--output", required=True, help="Path file output JSON")
    parser.add_argument("--skip-clip", action="store_true", help="Lewati CLIP-Score untuk uji cepat")
    args = parser.parse_args()

    spec = SCENARIO_SPECS[args.scenario]
    gen_glb = Path(args.gen_glb).resolve()
    ref_glb = Path(args.ref_glb).resolve()
    ref_views = Path(args.ref_views).resolve()

    report = {
        "scenario": args.scenario,
        "gen_glb": str(gen_glb),
        "asset_generation_success": False,
        "failure_reason": None,
        "gltf_validation": None,
        "geometry": None,
        "chamfer": None,
        "visual": None,
    }

    # Cek 1: File ada
    if not gen_glb.exists() or gen_glb.stat().st_size == 0:
        report["failure_reason"] = "GLB file missing or empty"
    else:
        try:
            # Cek 2: glTF Validator
            val_res = run_gltf_validator(gen_glb)
            report["gltf_validation"] = val_res

            # Cek 3: Loadable oleh trimesh
            _, gen_mesh, gen_nodes = load_glb_scene_and_mesh(gen_glb)
            _, ref_mesh, _ = load_glb_scene_and_mesh(ref_glb)

            # Tentukan AGSR (ekspor sukses + 0 validation errors + loadable)
            is_valid = val_res["num_errors"] == 0
            report["asset_generation_success"] = is_valid
            if not is_valid:
                report["failure_reason"] = f"glTF validation failed with {val_res['num_errors']} error(s)"

            # Hitung metrik geometri & Chamfer untuk aset yang bisa dimuat
            report["geometry"] = evaluate_geometry_compliance(gen_mesh, ref_mesh, gen_nodes, spec)
            report["chamfer"] = compute_aligned_chamfer(gen_mesh, ref_mesh)

            # Render multi-view & hitung SSIM / LPIPS / CLIP
            if args.save_views_dir:
                views_out = Path(args.save_views_dir).resolve()
                views_out.mkdir(parents=True, exist_ok=True)
                report["visual"] = evaluate_multiview_visual(
                    gen_glb, ref_views, views_out, spec, skip_clip=args.skip_clip
                )
            else:
                with tempfile.TemporaryDirectory() as tmpdir:
                    report["visual"] = evaluate_multiview_visual(
                        gen_glb, ref_views, Path(tmpdir), spec, skip_clip=args.skip_clip
                    )

        except Exception as exc:
            report["asset_generation_success"] = False
            report["failure_reason"] = f"{type(exc).__name__}: {exc}"

    out_path = Path(args.output).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"[OK] RQ3 Report saved to {out_path}")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()