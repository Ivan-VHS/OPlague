import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
const contract = JSON.parse(readFileSync(new URL("../reaper-runtime.adoption.v1.json", import.meta.url), "utf8"));
test("OPL remains a read-only Reaper-governed language", () => {
 assert.equal(contract.runtime_authority.name, "Reaper");
 assert.equal(contract.runtime_authority.mandatory, true);
 assert.match(contract.format_routes[".opl"].execution_boundary, /read-only/i);
 assert.equal(contract.host_boundary.driver_mutation_from_opl, false);
 assert.equal(contract.host_boundary.dll_loading_from_opl, false);
});
test("five extension routes are explicit and no fallback is permitted", () => {
 assert.deepEqual(Object.keys(contract.format_routes).sort(), [".gdr", ".ka", ".most", ".opl", ".ptl"]);
 assert.equal(contract.runtime_authority.fallback, "forbidden");
});
