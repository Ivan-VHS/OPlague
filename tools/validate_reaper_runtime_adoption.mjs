import { readFileSync, existsSync } from "node:fs";
import { resolve } from "node:path";
import { fileURLToPath } from "node:url";
const root = resolve(fileURLToPath(new URL("..", import.meta.url)));
const contract = JSON.parse(readFileSync(resolve(root, "reaper-runtime.adoption.v1.json"), "utf8"));
const required = { ".ptl": "pytyliki", ".opl": "opl", ".ka": "reaper", ".gdr": "godra", ".most": "reaper" };
const failures = [];
const fail = (message) => failures.push(message);
if (contract.schema !== "ivhs.reaper.runtime-consumer.v1") fail("unsupported Reaper runtime contract schema");
if (contract.runtime_authority?.name !== "Reaper" || contract.runtime_authority?.mandatory !== true) fail("Reaper is not mandatory");
if (contract.runtime_authority?.fallback !== "forbidden") fail("implicit runtime fallback is forbidden");
if (!contract.project_role?.id || !contract.project_role?.responsibility) fail("project-specific runtime role is missing");
if (contract.host_boundary?.unknown_formats !== "reject" || contract.host_boundary?.runtime_fallback !== "none") fail("host boundary is not fail-closed");
for (const [extension, adapter] of Object.entries(required)) {
 const route = contract.format_routes?.[extension];
 if (!route || route.adapter !== adapter || !route.profile || !route.purpose || !route.execution_boundary) fail(`invalid route for ${extension}`);
}
if (Object.keys(contract.format_routes ?? {}).sort().join("|") !== Object.keys(required).sort().join("|")) fail("route set differs from required formats");
if (contract.repository === "Ivan-VHS/OPlague") {
 const opl = contract.format_routes[".opl"];
 if (!/read-only/i.test(opl.execution_boundary) || contract.host_boundary.driver_mutation_from_opl !== false || contract.host_boundary.dll_loading_from_opl !== false) fail("OPL safety boundary weakened");
}
const manifestPath = ["polyglot.fabric.json", "POLYGLOT_FABRIC.json"].find((name) => existsSync(resolve(root, name)));
if (manifestPath) {
 const manifest = JSON.parse(readFileSync(resolve(root, manifestPath), "utf8"));
 if (manifest.runtime_authority?.authority !== "Reaper" || manifest.runtime_authority?.mandatory !== true) fail("Fabric does not require Reaper");
 for (const [extension, adapter] of Object.entries(required)) {
  if (manifest.discovery?.extensions?.[extension] !== adapter) fail(`Fabric route mismatch: ${extension}`);
  if (!Array.isArray(manifest.runtimes?.[adapter]?.command)) fail(`missing runtime argv: ${extension}`);
 }
}
if (failures.length) { for (const item of failures) process.stderr.write(`REAPER-ADOPTION-E001: ${item}\n`); process.exitCode = 1; }
else process.stdout.write("Reaper runtime adoption verified: OPL v1 read-only boundary and five format routes OK.\n");
