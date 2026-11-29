import argparse
import itertools
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats
import statsmodels.formula.api as smf
from statsmodels.stats.multitest import multipletests

# Styling grafik standar publikasi (IEEE/ACM)
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "font.size": 10,
    "axes.titlesize": 11,
    "axes.labelsize": 10,
    "legend.fontsize": 9,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "figure.dpi": 300,
    "savefig.bbox": "tight",
})

MODEL_LABELS = {
    "claude-sonnet-5.5": "Claude Sonnet 5.5",
    "gpt-5.6-terra": "GPT-5.6 Terra",
    "deepseek-v4-pro-0813": "DeepSeek V4 Pro",
    "gemini-3.8-flash": "Gemini 3.8 Flash",
    "glm-5.3": "GLM-5.3",
}


def pretty_model(slug: str) -> str:
    return MODEL_LABELS.get(slug, slug)


def tex_escape(text: str) -> str:
    return str(text).replace("_", r"\_").replace("%", r"\%").replace("&", r"\&")


def cliffs_delta(x: np.ndarray, y: np.ndarray) -> float:
    """Menghitung Cliff's Delta effect size antara dua sampel independen."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    if len(x) == 0 or len(y) == 0:
        return np.nan
    diff = x[:, None] - y[None, :]
    gt = np.sum(diff > 0)
    lt = np.sum(diff < 0)
    return float((gt - lt) / (len(x) * len(y)))


def cliffs_magnitude(d: float) -> str:
    if np.isnan(d):
        return "N/A"
    ad = abs(d)
    if ad < 0.147:
        return "negligible"
    if ad < 0.33:
        return "small"
    if ad < 0.474:
        return "medium"
    return "large"


def fmt_mean_sd(series: pd.Series, decimals: int = 2) -> str:
    s = series.dropna()
    if len(s) == 0:
        return "--"
    if len(s) == 1:
        return f"{s.iloc[0]:.{decimals}f}"
    return f"{s.mean():.{decimals}f} $\\pm$ {s.std(ddof=1):.{decimals}f}"


def fmt_pct(series: pd.Series) -> str:
    s = series.dropna()
    if len(s) == 0:
        return "--"
    return f"{s.astype(float).mean() * 100:.1f}\\%"


# ------------------------------------------------------------------
# 1. Inferensi Statistik: Kruskal-Wallis, Pairwise Holm, & LMM
# ------------------------------------------------------------------
def run_pairwise_holm(df: pd.DataFrame, metric: str, group_col: str = "model") -> dict:
    sub = df[[group_col, metric]].dropna()
    groups = sorted(sub[group_col].unique())
    if len(groups) < 2:
        return {"metric": metric, "error": "Less than 2 groups with valid data"}

    samples = [sub.loc[sub[group_col] == g, metric].values for g in groups]
    try:
        kw_stat, kw_p = stats.kruskal(*samples)
    except ValueError:
        kw_stat, kw_p = np.nan, np.nan

    pairs = []
    raw_pvals = []
    for g1, g2 in itertools.combinations(groups, 2):
        x = sub.loc[sub[group_col] == g1, metric].values
        y = sub.loc[sub[group_col] == g2, metric].values
        if len(x) < 2 or len(y) < 2:
            continue
        u_stat, p_val = stats.mannwhitneyu(x, y, alternative="two-sided")
        d = cliffs_delta(x, y)
        pairs.append({
            "model_a": g1,
            "model_b": g2,
            "u_stat": round(float(u_stat), 4),
            "p_raw": float(p_val),
            "cliffs_delta": round(d, 4),
            "effect_size": cliffs_magnitude(d),
        })
        raw_pvals.append(p_val)

    if raw_pvals:
        reject, p_holm, _, _ = multipletests(raw_pvals, alpha=0.05, method="holm")
        for rec, p_adj, sig in zip(pairs, p_holm, reject):
            rec["p_holm"] = round(float(p_adj), 6)
            rec["significant_05"] = bool(sig)

    return {
        "metric": metric,
        "kruskal_stat": None if np.isnan(kw_stat) else round(float(kw_stat), 4),
        "kruskal_p": None if np.isnan(kw_p) else round(float(kw_p), 6),
        "pairwise": pairs,
    }


def run_mixed_effects(df: pd.DataFrame, metric: str) -> dict:
    """Linear Mixed-Effects Model: metric ~ C(model) + C(stage) + (1 | trajectory_id)."""
    sub = df[["model", "stage", "scenario", "trajectory_id", metric]].dropna()
    if len(sub) < 10 or sub["model"].nunique() < 2 or sub["stage"].nunique() < 2:
        return {"metric": metric, "status": "skipped_insufficient_data"}

    formula = f"{metric} ~ C(model) + C(stage)"
    if sub["scenario"].nunique() > 1:
        formula += " + C(scenario)"

    try:
        md = smf.mixedlm(formula, data=sub, groups=sub["trajectory_id"])
        mdf = md.fit(reml=False, method="lbfgs")
        coefs = {}
        for k in mdf.fe_params.index:
            coefs[k] = {
                "coef": round(float(mdf.fe_params[k]), 4),
                "se": round(float(mdf.bse_fe[k]), 4),
                "p_value": round(float(mdf.pvalues[k]), 6),
            }
        return {
            "metric": metric,
            "status": "converged" if mdf.converged else "not_converged",
            "formula": formula,
            "n_obs": int(mdf.nobs),
            "aic": round(float(mdf.aic), 2),
            "fixed_effects": coefs,
        }
    except Exception as exc:
        return {"metric": metric, "status": f"failed: {exc}"}


# ------------------------------------------------------------------
# 2. Generator Tabel LaTeX (booktabs)
# ------------------------------------------------------------------
def write_latex_table(path: Path, caption: str, label: str, col_spec: str, headers: list[str], rows: list[list[str]]):
    lines = [
        r"\begin{table*}[t]",
        r"\centering",
        f"\\caption{{{caption}}}",
        f"\\label{{{label}}}",
        r"\small",
        f"\\begin{{tabular}}{{{col_spec}}}",
        r"\toprule",
        " & ".join(headers) + r" \\",
        r"\midrule",
    ]
    for r in rows:
        lines.append(" & ".join(r) + r" \\")
    lines.extend([
        r"\bottomrule",
        r"\end{tabular}",
        r"\end{table*}",
    ])
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def generate_all_latex_tables(df: pd.DataFrame, out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    primary = df[df["is_fallback"] == False].copy()
    models = sorted(primary["model"].unique())

    # Tabel 1: RQ1 Functional Correctness & Regression across V0 -> V1 -> V2
    rq1_rows = []
    for m in models:
        dm = primary[primary["model"] == m]
        v0 = dm[dm["stage"] == "v0"]
        v1 = dm[dm["stage"] == "v1"]
        v2 = dm[dm["stage"] == "v2"]
        rq1_rows.append([
            tex_escape(pretty_model(m)),
            fmt_pct(v0["build_success"]),
            fmt_mean_sd(v0["fpr_pct"], 1),
            fmt_pct(v1["build_success"]),
            fmt_mean_sd(v1["fpr_pct"], 1),
            fmt_mean_sd(v1["v0_regression_failures"], 2),
            fmt_pct(v2["build_success"]),
            fmt_mean_sd(v2["fpr_pct"], 1),
        ])
    write_latex_table(
        out_dir / "table_rq1_functional.tex",
        "RQ1: Build Success Rate (\\%), Functional Pass Rate (FPR \\%), and V0 Regression Failures across Evolution Stages (Primary End-to-End Trajectories).",
        "tab:rq1",
        "lccccccc",
        ["Model", "V0 Build", "V0 FPR", "V1 Build", "V1 FPR", "V1 Reg.", "V2 Build", "V2 FPR"],
        rq1_rows,
    )

    # Tabel 2: RQ2 Software Quality & Runtime Performance (di tahap V2 primary)
    rq2_rows = []
    v2_primary = primary[primary["stage"] == "v2"]
    for m in models:
        dm = v2_primary[v2_primary["model"] == m]
        rq2_rows.append([
            tex_escape(pretty_model(m)),
            fmt_mean_sd(dm["ncloc"], 0),
            fmt_mean_sd(dm["code_smell_density"], 2),
            fmt_mean_sd(dm["cyclomatic_p90"], 2),
            fmt_mean_sd(dm["code_duplication_pct"], 1),
            fmt_mean_sd(dm["std_p95_frame_ms"], 2),
            fmt_mean_sd(dm["std_median_fps"], 1),
            fmt_mean_sd(dm["std_peak_mem_mb"], 1),
        ])
    write_latex_table(
        out_dir / "table_rq2_quality_perf.tex",
        "RQ2: Static Code Quality and Runtime Rendering Performance (Standard Asset Mode) at Stage V2.",
        "tab:rq2",
        "lccccccc",
        ["Model", "NCLOC", "Smell/kLOC", "CC p90", "Dup (\\%)", "p95 Frame (ms)", "Med. FPS", "Peak Mem (MB)"],
        rq2_rows,
    )

    # Tabel 3: RQ3 3D Asset Quality (Primary V2 + Isolated Fallback; metrik kontinu hanya pada agsr_success==True)
    rq3_rows = []
    v2_all = df[df["stage"].isin(["v2", "v2_fallback"])].copy()
    for m in models:
        dm_all = v2_all[v2_all["model"] == m]
        dm_valid = dm_all[dm_all["agsr_success"] == True]
        rq3_rows.append([
            tex_escape(pretty_model(m)),
            f"{int((dm_all['agsr_success'] == True).sum())}/{len(dm_all)} ({fmt_pct(dm_all['agsr_success'])})",
            fmt_mean_sd(dm_valid["geom_compliance_pct"], 1),
            fmt_mean_sd(dm_valid["chamfer_aligned"], 4),
            fmt_mean_sd(dm_valid["multiview_ssim"], 3),
            fmt_mean_sd(dm_valid["multiview_lpips"], 3),
            fmt_mean_sd(dm_valid["multiview_clip"], 3),
        ])
    write_latex_table(
        out_dir / "table_rq3_3d_assets.tex",
        "RQ3: Procedural 3D Asset Quality (AGSR across all V2 attempts; continuous geometric/visual metrics computed strictly on valid GLB assets).",
        "tab:rq3",
        "lcccccc",
        ["Model", "AGSR (Valid/N)", "Geom. Comp. (\\%)", "Chamfer $\\downarrow$", "SSIM $\\uparrow$", "LPIPS $\\downarrow$", "CLIP $\\uparrow$"],
        rq3_rows,
    )

    # Tabel 4: Supporting Metrics (Biaya API, Waktu Eksekusi, Tool Calls per Trajectory)
    cost_rows = []
    traj_agg = (
        primary.groupby(["model", "trajectory_id"], as_index=False)
        .agg(
            total_cost=("api_cost_usd", "sum"),
            total_min=("execution_time_min", "sum"),
            total_in_k=("input_tokens", lambda s: s.sum() / 1000.0),
            total_out_k=("output_tokens", lambda s: s.sum() / 1000.0),
            total_tools=("tool_calls", "sum"),
        )
    )
    for m in models:
        dm = traj_agg[traj_agg["model"] == m]
        cost_rows.append([
            tex_escape(pretty_model(m)),
            fmt_mean_sd(dm["total_in_k"], 1),
            fmt_mean_sd(dm["total_out_k"], 1),
            fmt_mean_sd(dm["total_cost"], 3),
            fmt_mean_sd(dm["total_min"], 1),
            fmt_mean_sd(dm["total_tools"], 1),
        ])
    write_latex_table(
        out_dir / "table_supporting_cost.tex",
        "Supporting Metrics: Cumulative Resource Consumption per Full Trajectory (V0 + V1 + V2).",
        "tab:cost",
        "lccccc",
        ["Model", "In Tok (k)", "Out Tok (k)", "API Cost (USD)", "Time (min)", "Tool Calls"],
        cost_rows,
    )


# ------------------------------------------------------------------
# 3. Visualisasi Publikasi (PDF + PNG)
# ------------------------------------------------------------------
def compute_pareto_frontier(points: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Minimize X (cost), maximize Y (quality)."""
    sorted_pts = sorted(points, key=lambda p: (p[0], -p[1]))
    frontier = []
    best_y = -float("inf")
    for x, y in sorted_pts:
        if y > best_y:
            frontier.append((x, y))
            best_y = y
    return frontier


def generate_figures(df: pd.DataFrame, out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    primary = df[df["is_fallback"] == False].copy()
    primary["model_label"] = primary["model"].map(pretty_model)
    stage_order = ["v0", "v1", "v2"]

    # Figure 1: RQ1 Functional Pass Rate across Stages
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    sns.barplot(
        data=primary[primary["stage"].isin(stage_order)],
        x="stage",
        y="fpr_pct",
        hue="model_label",
        order=stage_order,
        errorbar="sd",
        capsize=0.06,
        ax=ax,
    )
    ax.set_title("RQ1: Functional Pass Rate (FPR) Across Evolution Stages")
    ax.set_xlabel("Evolution Stage")
    ax.set_ylabel("Functional Pass Rate (%)")
    ax.set_ylim(0, 108)
    ax.set_xticks(range(len(stage_order)))
    ax.set_xticklabels(["V0 (Greenfield)", "V1 (Interactive)", "V2 (3D Integration)"])
    ax.legend(title="Model", bbox_to_anchor=(1.02, 1), loc="upper left", frameon=False)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    fig.savefig(out_dir / "fig1_rq1_fpr_evolution.pdf")
    fig.savefig(out_dir / "fig1_rq1_fpr_evolution.png")
    plt.close(fig)

    # Figure 2: RQ2 Static Quality (Code Smell Density) & Runtime Performance (p95 Frame Time)
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.0))
    v2_prim = primary[primary["stage"] == "v2"]

    v2_smell = v2_prim.dropna(subset=["code_smell_density"])
    if len(v2_smell) > 0:
        sns.boxplot(data=v2_smell, x="model_label", y="code_smell_density", ax=axes[0])
    else:
        axes[0].text(0.5, 0.5, "No valid static quality data", ha="center", va="center", transform=axes[0].transAxes)
    axes[0].set_title("RQ2a: Code Smell Density (V2)")
    axes[0].set_xlabel("")
    axes[0].set_ylabel("Code Smells per kLOC (lower is better)")
    axes[0].tick_params(axis="x", rotation=25)
    axes[0].grid(axis="y", linestyle="--", alpha=0.4)

    v2_perf = v2_prim.dropna(subset=["std_p95_frame_ms"])
    if len(v2_perf) > 0:
        sns.boxplot(data=v2_perf, x="model_label", y="std_p95_frame_ms", ax=axes[1])
        axes[1].axhline(16.67, color="red", linestyle="--", linewidth=1, label="60 FPS budget (16.67 ms)")
        axes[1].legend(frameon=False)
    else:
        axes[1].text(0.5, 0.5, "No valid runtime perf data", ha="center", va="center", transform=axes[1].transAxes)
    axes[1].set_title("RQ2b: p95 Frame Time — Standard Asset (V2)")
    axes[1].set_xlabel("")
    axes[1].set_ylabel("p95 Frame Time (ms, lower is better)")
    axes[1].tick_params(axis="x", rotation=25)
    axes[1].grid(axis="y", linestyle="--", alpha=0.4)
    fig.tight_layout()
    fig.savefig(out_dir / "fig2_rq2_quality_perf.pdf")
    fig.savefig(out_dir / "fig2_rq2_quality_perf.png")
    plt.close(fig)

    # Figure 3: RQ3 3D Asset Quality (Valid Assets Only)
    v2_valid = df[(df["stage"].isin(["v2", "v2_fallback"])) & (df["agsr_success"] == True)].copy()
    if len(v2_valid) > 0:
        v2_valid["model_label"] = v2_valid["model"].map(pretty_model)
        fig, axes = plt.subplots(1, 3, figsize=(12.5, 4.0))
        specs = [
            ("chamfer_aligned", "Chamfer Distance (↓)", "Aligned Chamfer L2"),
            ("multiview_ssim", "Multi-view SSIM (↑)", "Mean SSIM (8 views)"),
            ("multiview_lpips", "Multi-view LPIPS (↓)", "Mean LPIPS (8 views)"),
        ]
        for ax, (col, title, ylabel) in zip(axes, specs):
            sns.boxplot(data=v2_valid, x="model_label", y=col, ax=ax)
            sns.stripplot(data=v2_valid, x="model_label", y=col, color="black", size=3.5, alpha=0.6, ax=ax)
            ax.set_title(title)
            ax.set_xlabel("")
            ax.set_ylabel(ylabel)
            ax.tick_params(axis="x", rotation=25)
            ax.grid(axis="y", linestyle="--", alpha=0.4)
        fig.tight_layout()
        fig.savefig(out_dir / "fig3_rq3_3d_metrics.pdf")
        fig.savefig(out_dir / "fig3_rq3_3d_metrics.png")
        plt.close(fig)

    # Figure 4: Cost vs Quality Pareto Frontier
    traj_cost = primary.groupby(["model", "trajectory_id"], as_index=False)["api_cost_usd"].sum()
    v2_fpr = primary[primary["stage"] == "v2"][["model", "trajectory_id", "fpr_pct"]]
    merged = pd.merge(traj_cost, v2_fpr, on=["model", "trajectory_id"], how="inner").dropna()

    if len(merged) > 0:
        model_means = merged.groupby("model", as_index=False).agg(
            mean_cost=("api_cost_usd", "mean"),
            mean_fpr=("fpr_pct", "mean"),
        )
        fig, ax = plt.subplots(figsize=(6.8, 4.5))
        for _, row in model_means.iterrows():
            ax.scatter(row["mean_cost"], row["mean_fpr"], s=110, zorder=3)
            ax.annotate(
                pretty_model(row["model"]),
                (row["mean_cost"], row["mean_fpr"]),
                textcoords="offset points",
                xytext=(7, 5),
                fontsize=9,
            )

        pts = list(zip(model_means["mean_cost"], model_means["mean_fpr"]))
        frontier = compute_pareto_frontier(pts)
        if len(frontier) >= 2:
            fx, fy = zip(*frontier)
            ax.plot(fx, fy, linestyle="--", color="crimson", linewidth=1.6, label="Pareto Frontier", zorder=2)

        ax.set_title("Cost–Quality Pareto Frontier (Cumulative Cost vs. V2 FPR)")
        ax.set_xlabel("Mean Cumulative API Cost per Trajectory (USD)")
        ax.set_ylabel("Mean V2 Functional Pass Rate (%)")
        ax.set_ylim(-5, 108)
        ax.grid(True, linestyle="--", alpha=0.4)
        ax.legend(frameon=False, loc="lower right")
        fig.savefig(out_dir / "fig4_pareto_cost_quality.pdf")
        fig.savefig(out_dir / "fig4_pareto_cost_quality.png")
        plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description="Statistical Analysis, Figures, and LaTeX Tables Generator")
    parser.add_argument("--input", default="results/master_dataset.csv", help="Path ke master_dataset.csv")
    parser.add_argument("--out-dir", default="analysis/out", help="Folder output tables, figures, dan stats")
    args = parser.parse_args()

    csv_path = Path(args.input).resolve()
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(csv_path)
    # Normalisasi tipe boolean
    for bcol in ("build_success", "agsr_success", "is_fallback", "timed_out"):
        if bcol in df.columns:
            df[bcol] = df[bcol].map(lambda v: True if str(v).lower() == "true" else (False if str(v).lower() == "false" else np.nan))

    primary = df[df["is_fallback"] == False].copy()
    v2_primary = primary[primary["stage"] == "v2"]
    v2_valid = df[(df["stage"].isin(["v2", "v2_fallback"])) & (df["agsr_success"] == True)]

    # 1. Jalankan uji inferensial
    stats_report = {
        "n_rows_total": int(len(df)),
        "n_primary_trajectories": int(primary["trajectory_id"].nunique()),
        "mixed_effects_models": {
            "fpr_pct": run_mixed_effects(primary, "fpr_pct"),
            "code_smell_density": run_mixed_effects(primary, "code_smell_density"),
            "cyclomatic_p90": run_mixed_effects(primary, "cyclomatic_p90"),
            "std_p95_frame_ms": run_mixed_effects(primary, "std_p95_frame_ms"),
        },
        "pairwise_holm_v2_primary": {
            "fpr_pct": run_pairwise_holm(v2_primary, "fpr_pct"),
            "code_smell_density": run_pairwise_holm(v2_primary, "code_smell_density"),
            "cyclomatic_p90": run_pairwise_holm(v2_primary, "cyclomatic_p90"),
            "std_p95_frame_ms": run_pairwise_holm(v2_primary, "std_p95_frame_ms"),
        },
        "pairwise_holm_rq3_valid": {
            "chamfer_aligned": run_pairwise_holm(v2_valid, "chamfer_aligned"),
            "multiview_ssim": run_pairwise_holm(v2_valid, "multiview_ssim"),
            "multiview_lpips": run_pairwise_holm(v2_valid, "multiview_lpips"),
            "geom_compliance_pct": run_pairwise_holm(v2_valid, "geom_compliance_pct"),
        },
    }

    (out_dir / "stats_report.json").write_text(json.dumps(stats_report, indent=2), encoding="utf-8")
    print(f"[OK] Statistical report saved: {out_dir / 'stats_report.json'}")

    # 2. Generate Tabel LaTeX
    generate_all_latex_tables(df, out_dir / "tables")
    print(f"[OK] LaTeX tables saved in: {out_dir / 'tables'}")

    # 3. Generate Figures
    generate_figures(df, out_dir / "figures")
    print(f"[OK] Figures saved in: {out_dir / 'figures'}")


if __name__ == "__main__":
    main()