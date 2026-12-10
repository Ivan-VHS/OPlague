using OPlague.Frameworks;

static void Check(bool condition, string message)
{
    if (!condition) throw new InvalidOperationException(message);
}

var evidence = new EvidenceObservation(
    FrameworkContract.Schema, "OPlague", "pnp.inventory", "device.snapshot",
    DateTimeOffset.Parse("2026-12-10T08:00:00Z"), 64, new string('a', 64), "valid",
    null, "fixture");

Soba.Validate(evidence);
Pen7.Demand("inspect");
Check(!Pen7.IsAllowed("install-driver"), "write action must be rejected");
Check(HeightGg.Summarize([new DeviceFact("dev-a", null, "Vendor", null, "pnp.inventory")])["devices"] == 1, "Height GG inventory summary");

var retrieval = Retriver.Search([evidence], "snapshot");
Check(retrieval.Count == 1, "Retriver should find caller-supplied evidence");

var devices = new[] {
    new DeviceFact("dev-1", "PCI\\VEN_1234&DEV_5678", "Vendor", "ok", "pnp.inventory"),
    new DeviceFact("dev-2", "PCI\\VEN_1234&DEV_9999", null, null, "pnp.inventory")
};
var candidates = Hgp.BuildCandidates(
    devices,
    [("pkg-a", (IEnumerable<string>)["pci\\ven_1234&dev_5678"])]);
Check(candidates.Count == 1, "HGP must create exact-ID candidate only");

var telemetry = NeTeNeTam.Normalize(
    new TelemetryValue("gpu.temperature", null, "C", "gpu.telemetry",
        DateTimeOffset.UtcNow, "unknown"));
Check(telemetry.Value is null, "unknown telemetry must remain unknown");

var chain = new Gfar();
chain.Append(evidence);
Check(chain.Verify(), "GFAR chain should verify");
Check(chain.Head == "298038977306ffea35513829290b99f58b2caf56e8136c70df37c7beaa37e87c", "GFAR canonical vector must match PHP and SQL");

var systems = JuniorPodsystems.Summarize([
    new SubsystemDescriptor("inventory", "device.read", "ready", true),
    new SubsystemDescriptor("signature", "signature.inspect", "partial", true)
]);
Check(systems["registered"] == 2 && systems["ready"] == 1,
    "Junior Podsystems should aggregate metadata only");

Console.WriteLine("OPLAGUE_DOTNET_FRAMEWORKS:PASS");
