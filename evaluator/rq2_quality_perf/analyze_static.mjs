import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { parseArgs } from "node:util";
import ts from "typescript";

const { values: args } = parseArgs({
  options: {
    "project-dir": { type: "string", required: true },
    "project-key": { type: "string", required: true }, // misal: canonical_s1_v1
    "sonar-url": { type: "string", default: process.env.SONAR_HOST_URL || "http://localhost:9000" },
    "sonar-token": { type: "string", default: process.env.SONAR_TOKEN || "" },
    output: { type: "string", default: "static_report.json" },
  },
});

// ------------------------------------------------------------
// 1. Hitung Cyclomatic Complexity per Function (TS/TSX AST)
// ------------------------------------------------------------
function walkFiles(dir, fileList = []) {
  if (!fs.existsSync(dir)) return fileList;
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const fullPath = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      walkFiles(fullPath, fileList);
    } else if (/\.(ts|tsx|js|jsx)$/.test(entry.name) && !entry.name.endsWith(".d.ts")) {
      fileList.push(fullPath);
    }
  }
  return fileList;
}

function isFunctionLike(node) {
  return (
    ts.isFunctionDeclaration(node) ||
    ts.isFunctionExpression(node) ||
    ts.isArrowFunction(node) ||
    ts.isMethodDeclaration(node) ||
    ts.isGetAccessorDeclaration(node) ||
    ts.isSetAccessorDeclaration(node)
  );
}

function computeBodyComplexity(fnNode) {
  let complexity = 1; // baseline 1 per fungsi
  function visit(node) {
    // Jangan hitung kompleksitas nested function ke fungsi induknya
    if (node !== fnNode && isFunctionLike(node)) return;

    switch (node.kind) {
      case ts.SyntaxKind.IfStatement:
      case ts.SyntaxKind.ForStatement:
      case ts.SyntaxKind.ForInStatement:
      case ts.SyntaxKind.ForOfStatement:
      case ts.SyntaxKind.WhileStatement:
      case ts.SyntaxKind.DoStatement:
      case ts.SyntaxKind.CatchClause:
      case ts.SyntaxKind.ConditionalExpression:
        complexity += 1;
        break;
      case ts.SyntaxKind.CaseClause:
        complexity += 1;
        break;
      case ts.SyntaxKind.BinaryExpression: {
        const op = node.operatorToken.kind;
        if (
          op === ts.SyntaxKind.AmpersandAmpersandToken ||
          op === ts.SyntaxKind.BarBarToken ||
          op === ts.SyntaxKind.QuestionQuestionToken
        ) {
          complexity += 1;
        }
        break;
      }
      default:
        break;
    }
    ts.forEachChild(node, visit);
  }
  if (fnNode.body) visit(fnNode.body);
  return complexity;
}

function analyzeAstComplexity(srcDir) {
  const files = walkFiles(srcDir);
  const complexities = [];

  for (const filePath of files) {
    const code = fs.readFileSync(filePath, "utf-8");
    const scriptKind = filePath.endsWith("x") ? ts.ScriptKind.TSX : ts.ScriptKind.TS;
    const sf = ts.createSourceFile(filePath, code, ts.ScriptTarget.Latest, true, scriptKind);

    function traverse(node) {
      if (isFunctionLike(node) && node.body) {
        complexities.push(computeBodyComplexity(node));
      }
      ts.forEachChild(node, traverse);
    }
    traverse(sf);
  }

  complexities.sort((a, b) => a - b);
  const pct = (p) => {
    if (complexities.length === 0) return 0;
    const idx = (p / 100) * (complexities.length - 1);
    const lo = Math.floor(idx);
    const hi = Math.ceil(idx);
    return complexities[lo] + (complexities[hi] - complexities[lo]) * (idx - lo);
  };

  return {
    files_analyzed: files.length,
    function_count: complexities.length,
    cyclomatic_p50: Number(pct(50).toFixed(2)),
    cyclomatic_p90: Number(pct(90).toFixed(2)),
    cyclomatic_max: complexities.length > 0 ? complexities[complexities.length - 1] : 0,
  };
}

// ------------------------------------------------------------
// 2. Jalankan SonarScanner & Ambil Metrik dari SonarQube API
// ------------------------------------------------------------
async function runSonarQube(projectDir, projectKey, sonarUrl, sonarToken) {
  if (!sonarToken) {
    throw new Error("SONAR_TOKEN belum diset. Jalankan dengan --sonar-token atau env SONAR_TOKEN.");
  }

  execFileSync(
    "sonar-scanner",
    [
      `-Dsonar.projectKey=${projectKey}`,
      `-Dsonar.sources=src`,
      `-Dsonar.exclusions=**/*.d.ts,**/*.test.ts,**/*.spec.ts`,
      `-Dsonar.host.url=${sonarUrl}`,
    ],
    { cwd: projectDir, stdio: "inherit", env: { ...process.env, SONAR_TOKEN: sonarToken } }
  );

  // Baca ceTaskId dari .scannerwork/report-task.txt lalu tunggu selesai
  const reportTaskPath = path.join(projectDir, ".scannerwork", "report-task.txt");
  const reportText = fs.readFileSync(reportTaskPath, "utf-8");
  const ceTaskUrl = reportText.match(/ceTaskUrl=(.+)/)?.[1]?.trim();

  const authHeader = `Basic ${Buffer.from(`${sonarToken}:`).toString("base64")}`;

  if (ceTaskUrl) {
    let complete = false;
    for (let i = 0; i < 40; i++) {
      const res = await fetch(ceTaskUrl, { headers: { Authorization: authHeader } });
      const data = await res.json();
      const status = data.task?.status;
      if (!res.ok) throw new Error(`SonarQube task API returned HTTP ${res.status}`);
      if (status === "SUCCESS") {
        complete = true;
        break;
      }
      if (status === "FAILED" || status === "CANCELED") {
        throw new Error(`SonarQube background task ${status}`);
      }
      await new Promise((r) => setTimeout(r, 1500));
    }
    if (!complete) throw new Error("SonarQube analysis did not finish before the timeout");
  } else {
    throw new Error("SonarScanner did not report a background task URL");
  }

  // Query metrik final dari SonarQube Web API
  const metricKeys = "ncloc,code_smells,duplicated_lines_density,complexity,cognitive_complexity";
  const measureUrl = `${sonarUrl}/api/measures/component?component=${encodeURIComponent(
    projectKey
  )}&metricKeys=${metricKeys}`;

  const mRes = await fetch(measureUrl, { headers: { Authorization: authHeader } });
  const mData = await mRes.json();
  if (!mRes.ok || !Array.isArray(mData.component?.measures)) {
    throw new Error(`SonarQube did not return measures (HTTP ${mRes.status})`);
  }
  const map = {};
  for (const m of mData.component.measures) {
    if (m.value != null && Number.isFinite(Number(m.value))) map[m.metric] = Number(m.value);
  }

  const ncloc = map.ncloc ?? null;
  const codeSmells = map.code_smells ?? null;
  const codeSmellDensity = ncloc > 0 && codeSmells !== null ? (codeSmells / ncloc) * 1000 : null;

  return {
    ncloc,
    code_smells: codeSmells,
    code_smell_density: codeSmellDensity !== null ? Number(codeSmellDensity.toFixed(2)) : null,
    code_duplication_pct: map.duplicated_lines_density ?? null,
    sonar_total_complexity: map.complexity ?? null,
    sonar_cognitive_complexity: map.cognitive_complexity ?? null,
  };
}

async function main() {
  const projectDir = path.resolve(args["project-dir"]);
  const srcDir = path.join(projectDir, "src");

  const astMetrics = analyzeAstComplexity(srcDir);
  let sonarMetrics = {};
  try {
    sonarMetrics = await runSonarQube(
      projectDir, args["project-key"], args["sonar-url"], args["sonar-token"]
    );
  } catch (err) {
    sonarMetrics = { sonar_error: err.message };
  }

  const report = {
    project_key: args["project-key"],
    project_dir: projectDir,
    ...sonarMetrics,
    ...astMetrics,
  };

  fs.mkdirSync(path.dirname(path.resolve(args.output)), { recursive: true });
  fs.writeFileSync(args.output, JSON.stringify(report, null, 2));
  console.log("[OK] RQ2 Static Quality Report:", report);
}

main().catch((err) => {
  console.error("[ERROR] Static analysis failed:", err);
  process.exit(1);
});