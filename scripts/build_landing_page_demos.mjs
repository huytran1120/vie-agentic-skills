#!/usr/bin/env node
/**
 * Build static exports of the 36 MIT-licensed Next.js landing-page demos
 * under landing-pages/ and community/ into docs/demos/landing-pages/sites/<slug>/.
 *
 * Each app is built in an isolated temporary directory so upstream source files
 * remain unmodified.
 *
 * Usage:
 *   node scripts/build_landing_page_demos.mjs
 *   node scripts/build_landing_page_demos.mjs --only mesa --only aparte
 *   node scripts/build_landing_page_demos.mjs --concurrency 4
 */

import { spawn } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const SITES_DIR = path.join(ROOT, "docs/demos/landing-pages/sites");
const BUILD_ROOT = path.join(os.tmpdir(), "vas-lp-build");
const BASE_PREFIX = "/demos/landing-pages/sites";

const BUN = "bun";

function parseArgs(argv) {
  const only = [];
  let concurrency = 3;
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === "--only" && argv[i + 1]) {
      only.push(argv[++i]);
    } else if (argv[i] === "--concurrency" && argv[i + 1]) {
      concurrency = Math.max(1, Number.parseInt(argv[++i], 10) || 3);
    }
  }
  return { only, concurrency };
}

function discoverApps() {
  const apps = [];
  for (const group of ["landing-pages", "community"]) {
    const dir = path.join(ROOT, group);
    if (!fs.existsSync(dir)) continue;
    for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
      if (!entry.isDirectory()) continue;
      const appDir = path.join(dir, entry.name);
      if (fs.existsSync(path.join(appDir, "package.json"))) {
        apps.push({ group, slug: entry.name, sourceDir: appDir });
      }
    }
  }
  return apps.sort((a, b) => a.slug.localeCompare(b.slug));
}

function run(cmd, args, cwd, env = process.env) {
  return new Promise((resolve, reject) => {
    const child = spawn(cmd, args, {
      cwd,
      env,
      stdio: ["ignore", "pipe", "pipe"],
    });
    let stdout = "";
    let stderr = "";
    child.stdout.on("data", (d) => (stdout += d));
    child.stderr.on("data", (d) => (stderr += d));
    child.on("error", reject);
    child.on("close", (code) => {
      if (code === 0) resolve({ stdout, stderr });
      else reject(new Error(`${cmd} ${args.join(" ")} exited ${code}\n${(stderr || stdout).slice(-2500)}`));
    });
  });
}

function walkFiles(dir, result = []) {
  if (!fs.existsSync(dir)) return result;
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      if (entry.name === "node_modules" || entry.name === ".next" || entry.name === "out") continue;
      walkFiles(full, result);
    } else if (entry.isFile()) {
      result.push(full);
    }
  }
  return result;
}

function copyWithoutArtifacts(src, dst) {
  fs.cpSync(src, dst, {
    recursive: true,
    filter: (source) => {
      const base = path.basename(source);
      return base !== "node_modules" && base !== ".next" && base !== "out" && base !== ".DS_Store";
    },
  });
}

function patchStaticExport(workDir, slug) {
  const basePath = `${BASE_PREFIX}/${slug}`;

  // 1. Replace next.config.* with static-export config.
  for (const name of ["next.config.ts", "next.config.mjs", "next.config.js", "next.config.cjs"]) {
    const cfgPath = path.join(workDir, name);
    if (fs.existsSync(cfgPath)) fs.rmSync(cfgPath);
  }
  fs.writeFileSync(
    path.join(workDir, "next.config.mjs"),
    `/** @type {import('next').NextConfig} */\n` +
      `const config = {\n` +
      `  output: "export",\n` +
      `  basePath: ${JSON.stringify(basePath)},\n` +
      `  trailingSlash: true,\n` +
      `  images: { unoptimized: true },\n` +
      `  devIndicators: false,\n` +
      `};\n` +
      `export default config;\n`,
    "utf8",
  );

  // 2. Patch [[...slug]]/page.tsx routes missing generateStaticParams.
  for (const file of walkFiles(path.join(workDir, "app"))) {
    if (!file.endsWith("page.tsx") || !file.includes("[[...")) continue;
    const text = fs.readFileSync(file, "utf8");
    if (!text.includes("generateStaticParams")) {
      fs.writeFileSync(
        file,
        `${text}\nexport function generateStaticParams() { return [{ slug: [] }]; }\n`,
        "utf8",
      );
    }
  }

  // 2b. Add force-static to metadata routes required by Next.js static export.
  const METADATA_ROUTES = new Set([
    "sitemap.ts",
    "robots.ts",
    "manifest.ts",
    "opengraph-image.tsx",
    "twitter-image.tsx",
    "icon.tsx",
    "apple-icon.tsx",
  ]);
  for (const file of walkFiles(path.join(workDir, "app"))) {
    if (!METADATA_ROUTES.has(path.basename(file))) continue;
    const text = fs.readFileSync(file, "utf8");
    if (!text.includes("force-static")) {
      fs.writeFileSync(file, `export const dynamic = "force-static";\n${text}`, "utf8");
    }
  }

  // 3. Patch "use server" demo actions into client-safe validation-only handlers.
  for (const file of walkFiles(workDir)) {
    if (!/\.(ts|tsx|js|jsx|mjs)$/.test(file)) continue;
    const text = fs.readFileSync(file, "utf8");
    if (/^\s*["']use server["'];?/m.test(text)) {
      const patched = text
        .replace(/^\s*["']use server["'];?\s*\n?/m, "")
        .replace(/\s*const webhook = process\.env\.PARTNER_WEBHOOK_URL[\s\S]*$/m, `\n  return { status: "success" }\n}\n`);
      fs.writeFileSync(file, patched, "utf8");
    }
  }

  // 4. Patch static-export incompatible searchParams props on demo subpages.
  for (const rel of ["app/visit/page.tsx", "app/book/page.tsx", "app/commission/page.tsx"]) {
    const file = path.join(workDir, rel);
    if (!fs.existsSync(file)) continue;
    let text = fs.readFileSync(file, "utf8");
    if (!text.includes("searchParams")) continue;
    text = text
      .replace(
        /export default async function Page\(\{\s*searchParams,\s*\}:\s*\{\s*searchParams:\s*Promise<[^>]+>;?\s*\}\)/m,
        "export default async function Page()",
      )
      .replace(/const \{[^}]+\} = await searchParams;\s*\n?/m, "")
      .replace(/initialOffer=\{experience\}/g, "initialOffer={undefined}")
      .replace(/initialPiece=\{piece\} initialFinish=\{finish\}/g, "initialPiece={undefined} initialFinish={undefined}");
    fs.writeFileSync(file, text, "utf8");
  }

  // 5. Prefix raw root-relative references to existing public/ top-level directories/files.
  const publicDir = path.join(workDir, "public");
  if (fs.existsSync(publicDir)) {
    const entries = fs
      .readdirSync(publicDir)
      .filter((name) => name !== ".well-known" && !name.startsWith("."));
    if (entries.length) {
      const escaped = entries.map((e) => e.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
      const joined = escaped.join("|");
      const quotedRe = new RegExp(`(["'\`])\\/(${joined})(\\/|(?=["'\`]))`, "g");
      const cssUrlRe = new RegExp(`url\\(\\s*\\/(${joined})\\/`, "g");
      for (const file of walkFiles(workDir)) {
        if (file.startsWith(publicDir) || !/\.(ts|tsx|js|jsx|mjs|css)$/.test(file)) continue;
        const original = fs.readFileSync(file, "utf8");
        const updated = original
          .replace(quotedRe, (_, quote, name, tail) => `${quote}${basePath}/${name}${tail}`)
          .replace(cssUrlRe, (_, name) => `url(${basePath}/${name}/`);
        if (updated !== original) {
          fs.writeFileSync(file, updated, "utf8");
        }
      }
    }
  }
}

function copyExport(outDir, destDir) {
  fs.rmSync(destDir, { recursive: true, force: true });
  fs.mkdirSync(destDir, { recursive: true });
  fs.cpSync(outDir, destDir, {
    recursive: true,
    dereference: true,
    filter: (source) => path.basename(source) !== ".DS_Store",
  });
  if (!fs.existsSync(path.join(destDir, "index.html"))) {
    throw new Error(`Missing index.html in exported directory ${destDir}`);
  }
}

async function buildApp(app) {
  const workDir = path.join(BUILD_ROOT, app.slug);
  const start = Date.now();
  fs.rmSync(workDir, { recursive: true, force: true });
  fs.mkdirSync(workDir, { recursive: true });
  try {
    copyWithoutArtifacts(app.sourceDir, workDir);
    patchStaticExport(workDir, app.slug);

    const env = {
      ...process.env,
      NEXT_TELEMETRY_DISABLED: "1",
    };

    await run(BUN, ["install", "--no-save"], workDir, env);
    await run(path.join(workDir, "node_modules/.bin/next"), ["build"], workDir, env);

    const outDir = path.join(workDir, "out");
    if (!fs.existsSync(outDir)) {
      throw new Error(`next build did not produce out/ for ${app.slug}`);
    }
    const destDir = path.join(SITES_DIR, app.slug);
    copyExport(outDir, destDir);

    const secs = ((Date.now() - start) / 1000).toFixed(1);
    console.log(`[OK] ${app.group}/${app.slug} (${secs}s)`);
    return { slug: app.slug, ok: true, secs };
  } catch (error) {
    console.error(`[FAIL] ${app.group}/${app.slug}: ${error.message}`);
    return { slug: app.slug, ok: false, error: error.message };
  } finally {
    fs.rmSync(workDir, { recursive: true, force: true });
  }
}

async function main() {
  const { only, concurrency } = parseArgs(process.argv.slice(2));
  let apps = discoverApps();
  if (only.length) {
    const wanted = new Set(only);
    apps = apps.filter((a) => wanted.has(a.slug));
    const missing = [...wanted].filter((s) => !apps.some((a) => a.slug === s));
    if (missing.length) throw new Error(`Unknown app slug(s): ${missing.join(", ")}`);
  }

  fs.mkdirSync(SITES_DIR, { recursive: true });
  fs.mkdirSync(BUILD_ROOT, { recursive: true });
  console.log(`Building ${apps.length} landing page demo(s) with concurrency=${concurrency} using ${BUN}`);

  const results = [];
  let cursor = 0;
  async function worker() {
    while (cursor < apps.length) {
      const app = apps[cursor++];
      results.push(await buildApp(app));
    }
  }
  await Promise.all(Array.from({ length: Math.min(concurrency, apps.length) }, worker));

  const failed = results.filter((r) => !r.ok);
  console.log(`\nSummary: ${results.length - failed.length}/${results.length} succeeded, ${failed.length} failed.`);
  if (failed.length) {
    for (const f of failed) console.error(`  - ${f.slug}`);
    process.exitCode = 1;
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
