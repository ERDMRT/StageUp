import { spawnSync } from "node:child_process";
import path from "node:path";

const frontendDir = process.cwd();
const nodeModulesDir = path.resolve(frontendDir, "node_modules");
const cliPath = path.join(nodeModulesDir, "@playwright", "test", "cli.js");

const existingNodePath = process.env.NODE_PATH;
const nodePath = existingNodePath
  ? `${nodeModulesDir}${path.delimiter}${existingNodePath}`
  : nodeModulesDir;

const extraArgs = process.argv.slice(2);
const result = spawnSync(
  process.execPath,
  [cliPath, "test", "--config", "playwright.config.ts", ...extraArgs],
  {
    stdio: "inherit",
    env: {
      ...process.env,
      NODE_PATH: nodePath,
    },
  },
);

if (result.error) {
  console.error(result.error);
  process.exit(1);
}

process.exit(result.status ?? 1);
