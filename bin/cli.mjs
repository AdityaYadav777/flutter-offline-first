#!/usr/bin/env node
/**
 * One-click installer for the Flutter Offline-First skill.
 *
 * Default: install globally for every detected Agent Skills IDE.
 *   npx flutter-offline-skill
 *   npx skills add <repo> --skill flutter-offline-first -g --agent '*' -y --copy
 */

import { spawnSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const SKILL_NAME = "flutter-offline-first";
const repoRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const skillSrc = path.join(repoRoot, "skills", SKILL_NAME);

const GLOBAL_TARGETS = [
  ["Cursor", path.join(os.homedir(), ".cursor", "skills")],
  ["Claude Code", path.join(os.homedir(), ".claude", "skills")],
  ["Agent Skills", path.join(os.homedir(), ".agents", "skills")],
  ["OpenAI Codex", path.join(os.homedir(), ".codex", "skills")],
  ["GitHub Copilot / VS Code", path.join(os.homedir(), ".copilot", "skills")],
  ["Antigravity canonical", path.join(os.homedir(), ".gemini", "config", "skills")],
  ["Antigravity IDE legacy", path.join(os.homedir(), ".gemini", "antigravity", "skills")],
  ["Antigravity CLI", path.join(os.homedir(), ".gemini", "antigravity-cli", "skills")],
  ["Gemini CLI", path.join(os.homedir(), ".gemini", "skills")],
  ["Windsurf", path.join(os.homedir(), ".windsurf", "skills")],
  ["Windsurf / Codeium", path.join(os.homedir(), ".codeium", "windsurf", "skills")],
  ["Devin / Windsurf", path.join(os.homedir(), ".config", "devin", "skills")],
  ["Continue", path.join(os.homedir(), ".continue", "skills")],
  ["OpenCode", path.join(os.homedir(), ".config", "opencode", "skills")],
  ["Kiro", path.join(os.homedir(), ".kiro", "skills")],
  ["Trae", path.join(os.homedir(), ".trae", "skills")],
  ["Roo Code", path.join(os.homedir(), ".roo", "skills")],
  ["Goose", path.join(os.homedir(), ".config", "goose", "skills")],
];

const PROJECT_TARGETS = [
  ["Cursor", path.join(".cursor", "skills")],
  ["Claude Code", path.join(".claude", "skills")],
  ["Agent Skills", path.join(".agents", "skills")],
  ["OpenAI Codex", path.join(".codex", "skills")],
  ["GitHub Copilot / VS Code", path.join(".github", "skills")],
  ["Windsurf", path.join(".windsurf", "skills")],
  ["Gemini / Antigravity extra", path.join(".gemini", "skills")],
];

function parseArgs(argv) {
  const args = {
    global: true,
    project: null,
    projectOnly: false,
    uninstall: false,
    dryRun: false,
    list: false,
    fallback: false,
    help: false,
  };
  for (let i = 0; i < argv.length; i += 1) {
    const token = argv[i];
    if (token === "--help" || token === "-h") args.help = true;
    else if (token === "--project-only") {
      args.projectOnly = true;
      args.global = false;
      args.project = args.project ?? ".";
    } else if (token === "--project") {
      args.project = argv[i + 1] && !argv[i + 1].startsWith("-") ? argv[++i] : ".";
    } else if (token === "--uninstall") args.uninstall = true;
    else if (token === "--dry-run") args.dryRun = true;
    else if (token === "--list") args.list = true;
    else if (token === "--fallback" || token === "--copy-fallback") args.fallback = true;
    else if (token === "--global" || token === "-g") args.global = true;
  }
  return args;
}

function printHelp() {
  console.log(`Flutter Offline-First installer

Usage:
  npx flutter-offline-skill
  npx flutter-offline-skill --project .
  npx flutter-offline-skill --project-only --project .
  npx flutter-offline-skill --uninstall
  npx flutter-offline-skill --dry-run
  npx flutter-offline-skill --list
  npx flutter-offline-skill --fallback

Default install uses the Agent Skills CLI for every detected IDE:
  npx skills add <this-repo> --skill ${SKILL_NAME} -g --agent '*' -y --copy
`);
}

function assertSkill() {
  if (!fs.existsSync(path.join(skillSrc, "SKILL.md"))) {
    throw new Error(`SKILL.md not found at ${skillSrc}`);
  }
}

function collectCopyTargets(args) {
  const targets = [];
  const seen = new Set();
  const add = (label, root) => {
    const dest = path.join(root, SKILL_NAME);
    if (seen.has(dest)) return;
    seen.add(dest);
    targets.push([label, dest]);
  };
  if (!args.projectOnly) {
    for (const [label, root] of GLOBAL_TARGETS) add(label, root);
  }
  if (args.project || args.projectOnly) {
    const project = path.resolve(args.project || ".");
    for (const [label, relative] of PROJECT_TARGETS) add(`${label} project`, path.join(project, relative));
  }
  return targets;
}

function copyDir(src, dest) {
  fs.mkdirSync(path.dirname(dest), { recursive: true });
  fs.rmSync(dest, { recursive: true, force: true });
  fs.cpSync(src, dest, {
    recursive: true,
    filter: (from) => {
      const name = path.basename(from);
      return name !== "__pycache__" && name !== ".git" && !name.endsWith(".pyc");
    },
  });
  if (!fs.existsSync(path.join(dest, "SKILL.md"))) {
    throw new Error(`Install failed, SKILL.md missing at ${dest}`);
  }
}

function runCopyFallback(args) {
  const targets = collectCopyTargets(args);
  if (args.list) {
    for (const [label, dest] of targets) console.log(`${label}: ${dest}`);
    return 0;
  }
  console.log("Flutter Offline-First installer (copy fallback)");
  console.log(`Source: ${skillSrc}`);
  console.log(`Mode: ${args.uninstall ? "uninstall" : "install"}${args.dryRun ? " (dry-run)" : ""}`);
  console.log();
  let failures = 0;
  for (const [label, dest] of targets) {
    if (args.dryRun) {
      console.log(`[dry-run] ${label}: ${dest}`);
      continue;
    }
    try {
      if (args.uninstall) {
        fs.rmSync(dest, { recursive: true, force: true });
        console.log(`[removed] ${label}: ${dest}`);
      } else {
        copyDir(skillSrc, dest);
        console.log(`[installed] ${label}: ${dest}`);
      }
    } catch (error) {
      failures += 1;
      console.log(`[error] ${label}: ${dest} (${error.message})`);
    }
  }
  if (args.project || args.projectOnly) {
    const project = path.resolve(args.project || ".");
    const ruleSrc = path.join(skillSrc, "adapters", "cursor.mdc");
    const ruleDest = path.join(project, ".cursor", "rules", `${SKILL_NAME}.mdc`);
    if (args.dryRun) {
      console.log(`[dry-run] Cursor rule: ${ruleDest}`);
    } else if (args.uninstall) {
      fs.rmSync(ruleDest, { force: true });
      console.log(`[removed] Cursor rule: ${ruleDest}`);
    } else if (fs.existsSync(ruleSrc)) {
      fs.mkdirSync(path.dirname(ruleDest), { recursive: true });
      fs.copyFileSync(ruleSrc, ruleDest);
      console.log(`[installed] Cursor rule: ${ruleDest}`);
    }
  }
  console.log();
  if (failures) {
    console.log(`Finished with ${failures} error(s).`);
    return 1;
  }
  console.log(
    args.uninstall
      ? "Uninstall complete. Restart the IDE if the skill is still listed."
      : "Install complete. Restart the IDE or start a new agent chat, then run /offline-analyze.",
  );
  return 0;
}

function runSkillsCli(args) {
  if (args.list || args.dryRun || args.projectOnly || args.project) {
    return null;
  }
  const command = process.platform === "win32" ? "npx.cmd" : "npx";
  const cliArgs = ["--yes", "skills"];
  if (args.uninstall) {
    cliArgs.push("remove", SKILL_NAME, "-g", "-y");
  } else {
    cliArgs.push(
      "add",
      repoRoot,
      "--skill",
      SKILL_NAME,
      "-g",
      "--agent",
      "*",
      "-y",
      "--copy",
    );
  }
  console.log(`Trying Agent Skills CLI: npx ${cliArgs.join(" ")}`);
  const result = spawnSync(command, cliArgs, {
    stdio: "inherit",
    shell: process.platform === "win32",
    cwd: repoRoot,
  });
  if (result.error || result.status !== 0) {
    console.log("Agent Skills CLI was unavailable or failed. Falling back to direct IDE folder copy.");
    return null;
  }
  return 0;
}

function main() {
  const args = parseArgs(process.argv.slice(2));
  if (args.help) {
    printHelp();
    return 0;
  }
  assertSkill();
  if (!args.fallback) {
    const cliStatus = runSkillsCli(args);
    if (cliStatus === 0) {
      console.log("Restart the IDE or start a new agent chat, then open a Flutter project and run /offline-analyze.");
      return 0;
    }
  }
  return runCopyFallback(args);
}

try {
  process.exit(main());
} catch (error) {
  console.error(error.message || error);
  process.exit(1);
}
