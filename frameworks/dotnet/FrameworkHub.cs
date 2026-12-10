using System.Globalization;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using System.Text.Encodings.Web;
using System.Text.Json.Serialization;

namespace OPlague.Frameworks;

/// <summary>Common contract version for the OPlague framework stack.</summary>
public static class FrameworkContract
{
    public const string Schema = "oplague.frameworks.v1";
    public const int Version = 1;
    public const int MaxEvidenceItems = 4096;
    public const int MaxPayloadBytes = 1_048_576;
    public const int MaxSourceChars = 256;
    public const int MaxHardwareIdChars = 512;
}

public sealed record EvidenceObservation(
    string Schema, string Provider, string SourceId, string Kind,
    DateTimeOffset CapturedAt, int PayloadBytes, string Sha256,
    string ValidationState, string? HardwareId = null, string? Subject = null);

public sealed record DeviceFact(
    string DeviceKey, string? HardwareId, string? Manufacturer,
    string? Status, string SourceId);

public sealed record TelemetryValue(
    string Metric, double? Value, string? Unit, string Provider,
    DateTimeOffset CapturedAt, string Quality);

public sealed record CandidateEdge(
    string DeviceKey, string PackageId, string HardwareId,
    string Meaning = "exact_identifier_candidate_only");

public sealed record AuditEntry(int Sequence, string PreviousHash, string PayloadJson, string EntryHash);

public sealed record SubsystemDescriptor(string Id, string Capability, string State, bool ReadOnly);

public sealed class FrameworkException(string code, string message) : Exception(message)
{
    public string Code { get; } = code;
}

/// <summary>Utilai Viop: common bounded validation primitives.</summary>
public static class UtilaiViop
{
    public static bool IsSha256(string? value) =>
        value is { Length: 64 } && value.All(Uri.IsHexDigit) && value == value.ToLowerInvariant();

    public static bool IsToken(string? value, int max = FrameworkContract.MaxSourceChars)
    {
        if (string.IsNullOrWhiteSpace(value) || value.Length > max) return false;
        return value.All(c => char.IsAsciiLetterOrDigit(c) || c is '.' or '_' or '-');
    }

    public static string NormalizeHardwareId(string? value)
    {
        if (string.IsNullOrWhiteSpace(value) || value.Length > FrameworkContract.MaxHardwareIdChars)
            throw new FrameworkException("OPF-E1001", "Hardware identifier is empty or exceeds the limit.");
        var normalized = value.Trim(' ');
        if (normalized.Length == 0 || normalized.Any(c => c <= ' ' || c > '~'))
            throw new FrameworkException("OPF-E1002", "Hardware identifier must be printable ASCII without embedded whitespace.");
        return normalized.ToUpperInvariant();
    }

    public static bool IsFinite(double? value) => value is null || double.IsFinite(value.Value);
}

/// <summary>SOBA: validates provenance before downstream analysis.</summary>
public static class Soba
{
    public static void Validate(EvidenceObservation item)
    {
        ArgumentNullException.ThrowIfNull(item);
        if (item.Schema != FrameworkContract.Schema)
            throw new FrameworkException("OPF-E2001", "Unsupported evidence schema.");
        if (!UtilaiViop.IsToken(item.Provider) || !UtilaiViop.IsToken(item.SourceId))
            throw new FrameworkException("OPF-E2002", "Provider and source identifiers must be bounded tokens.");
        if (!UtilaiViop.IsToken(item.Kind))
            throw new FrameworkException("OPF-E2003", "Evidence kind is invalid.");
        if (item.PayloadBytes < 0 || item.PayloadBytes > FrameworkContract.MaxPayloadBytes)
            throw new FrameworkException("OPF-E2004", "Payload exceeds the SOBA byte limit.");
        if (!UtilaiViop.IsSha256(item.Sha256))
            throw new FrameworkException("OPF-E2005", "A lowercase SHA-256 digest is required.");
        if (item.ValidationState is not ("valid" or "invalid" or "unknown" or "unavailable"))
            throw new FrameworkException("OPF-E2006", "Unknown validation state.");
        if (item.HardwareId is not null &&
            (item.HardwareId.Length is 0 or > FrameworkContract.MaxHardwareIdChars ||
             item.HardwareId.Any(c => c <= ' ' || c > '~')))
            throw new FrameworkException("OPF-E2007", "Evidence hardware ID must be printable ASCII without whitespace.");
        if (item.Subject is { Length: > 256 } ||
            (item.Subject is not null && item.Subject.Any(c => c < ' ' || c > '~')))
            throw new FrameworkException("OPF-E2008", "Evidence subject must be bounded printable ASCII.");
    }
}

/// <summary>Pen7: allowlist-only admission. Unknown actions fail closed.</summary>
public static class Pen7
{
    private static readonly HashSet<string> Allowed = new(StringComparer.Ordinal)
    {
        "inspect", "compare", "export-report", "validate-package", "verify-evidence"
    };

    public static bool IsAllowed(string? action) => action is not null && Allowed.Contains(action);

    public static void Demand(string? action)
    {
        if (!IsAllowed(action))
            throw new FrameworkException("OPF-E3001", "Action is outside the read-only policy.");
    }
}

/// <summary>Height GG: summarizes supplied device facts without probing the host.</summary>
public static class HeightGg
{
    public static IReadOnlyDictionary<string, int> Summarize(IEnumerable<DeviceFact> facts)
    {
        ArgumentNullException.ThrowIfNull(facts);
        var rows = facts.Take(FrameworkContract.MaxEvidenceItems + 1).ToArray();
        if (rows.Length > FrameworkContract.MaxEvidenceItems)
            throw new FrameworkException("OPF-E4001", "Device fact count exceeds the limit.");

        return new SortedDictionary<string, int>(StringComparer.Ordinal)
        {
            ["devices"] = rows.Length,
            ["with_hardware_id"] = rows.Count(x => !string.IsNullOrWhiteSpace(x.HardwareId)),
            ["with_manufacturer"] = rows.Count(x => !string.IsNullOrWhiteSpace(x.Manufacturer)),
            ["status_unknown"] = rows.Count(x => string.IsNullOrWhiteSpace(x.Status)),
            ["sources"] = rows.Select(x => x.SourceId).Distinct(StringComparer.Ordinal).Count()
        };
    }
}

/// <summary>Retriver: searches only the finite collection supplied by the caller.</summary>
public static class Retriver
{
    public static IReadOnlyList<EvidenceObservation> Search(
        IEnumerable<EvidenceObservation> evidence, string query, int limit = 100)
    {
        ArgumentNullException.ThrowIfNull(evidence);
        if (string.IsNullOrWhiteSpace(query) || query.Length > 256 || limit is < 1 or > 500)
            throw new FrameworkException("OPF-E5001", "Invalid retrieval query or result limit.");

        var rows = evidence.Take(FrameworkContract.MaxEvidenceItems + 1).ToArray();
        if (rows.Length > FrameworkContract.MaxEvidenceItems)
            throw new FrameworkException("OPF-E5002", "Evidence set exceeds the retrieval limit.");

        foreach (var row in rows) Soba.Validate(row);
        return rows.Where(x =>
                x.Kind.Contains(query, StringComparison.OrdinalIgnoreCase) ||
                x.Provider.Contains(query, StringComparison.OrdinalIgnoreCase) ||
                x.SourceId.Contains(query, StringComparison.OrdinalIgnoreCase) ||
                (x.Subject?.Contains(query, StringComparison.OrdinalIgnoreCase) ?? false))
            .OrderByDescending(x => x.CapturedAt).Take(limit).ToArray();
    }
}

/// <summary>HGP: exact hardware-ID candidate edges, never a compatibility verdict.</summary>
public static class Hgp
{
    public static IReadOnlyList<CandidateEdge> BuildCandidates(
        IEnumerable<DeviceFact> devices,
        IEnumerable<(string PackageId, IEnumerable<string> HardwareIds)> packages)
    {
        ArgumentNullException.ThrowIfNull(devices);
        ArgumentNullException.ThrowIfNull(packages);
        var deviceRows = devices.Take(FrameworkContract.MaxEvidenceItems + 1).ToArray();
        var packageRows = packages.Take(FrameworkContract.MaxEvidenceItems + 1).ToArray();
        if (deviceRows.Length > FrameworkContract.MaxEvidenceItems ||
            packageRows.Length > FrameworkContract.MaxEvidenceItems)
            throw new FrameworkException("OPF-E6001", "Graph input exceeds the record limit.");

        var index = new Dictionary<string, List<DeviceFact>>(StringComparer.Ordinal);
        foreach (var device in deviceRows)
        {
            if (string.IsNullOrWhiteSpace(device.HardwareId)) continue;
            var id = UtilaiViop.NormalizeHardwareId(device.HardwareId);
            if (!index.TryGetValue(id, out var bucket)) index[id] = bucket = [];
            bucket.Add(device);
        }

        var edges = new List<CandidateEdge>();
        var inspectedHardwareIds = 0;
        foreach (var package in packageRows)
        {
            if (!UtilaiViop.IsToken(package.PackageId))
                throw new FrameworkException("OPF-E6002", "Invalid package identifier.");
            if (package.HardwareIds is null)
                throw new FrameworkException("OPF-E6005", "Package hardware ID collection is missing.");
            foreach (var rawId in package.HardwareIds)
            {
                if (++inspectedHardwareIds > 65_536)
                    throw new FrameworkException("OPF-E6004", "Total hardware-ID input exceeds the limit.");
                var id = UtilaiViop.NormalizeHardwareId(rawId);
                if (!index.TryGetValue(id, out var matched)) continue;
                foreach (var device in matched)
                {
                    edges.Add(new CandidateEdge(device.DeviceKey, package.PackageId, id));
                    if (edges.Count > FrameworkContract.MaxEvidenceItems)
                        throw new FrameworkException("OPF-E6003", "Candidate edge count exceeds the limit.");
                }
            }
        }
        return edges.Distinct().OrderBy(x => x.DeviceKey, StringComparer.Ordinal)
            .ThenBy(x => x.PackageId, StringComparer.Ordinal)
            .ThenBy(x => x.HardwareId, StringComparer.Ordinal).ToArray();
    }
}

/// <summary>Ne Te Ne Tam: source-attributed telemetry; null remains unknown.</summary>
public static class NeTeNeTam
{
    public static TelemetryValue Normalize(TelemetryValue item)
    {
        ArgumentNullException.ThrowIfNull(item);
        if (!UtilaiViop.IsToken(item.Metric, 128) ||
            !UtilaiViop.IsToken(item.Provider) || !UtilaiViop.IsFinite(item.Value))
            throw new FrameworkException("OPF-E7001", "Telemetry identity or numeric value is invalid.");
        if (item.Unit is { Length: > 32 })
            throw new FrameworkException("OPF-E7002", "Telemetry unit exceeds the limit.");
        if (item.Quality is not ("valid" or "qualified" or "stale" or "invalid" or "unknown"))
            throw new FrameworkException("OPF-E7003", "Unknown telemetry quality.");
        return item with { Metric = item.Metric.Trim(), Unit = item.Unit?.Trim() };
    }
}

/// <summary>GFAR: deterministic SHA-256 linked audit chain. Not a digital signature.</summary>
public sealed class Gfar
{
    private readonly List<AuditEntry> _entries = [];
    public IReadOnlyList<AuditEntry> Entries => _entries.AsReadOnly();
    public string Head => _entries.Count == 0 ? new string('0', 64) : _entries[^1].EntryHash;

    public AuditEntry Append(EvidenceObservation observation)
    {
        Soba.Validate(observation);
        if (_entries.Count >= FrameworkContract.MaxEvidenceItems)
            throw new FrameworkException("OPF-E8001", "Audit chain entry limit reached.");
        var payload = CanonicalJson(observation);
        var sequence = _entries.Count + 1;
        var previous = Head;
        var material = Encoding.UTF8.GetBytes($"{sequence}\n{previous}\n{payload}");
        var digest = Convert.ToHexString(SHA256.HashData(material)).ToLowerInvariant();
        var entry = new AuditEntry(sequence, previous, payload, digest);
        _entries.Add(entry);
        return entry;
    }

    private static readonly JsonSerializerOptions CanonicalOptions = CreateCanonicalOptions();

    private static JsonSerializerOptions CreateCanonicalOptions()
    {
        var options = new JsonSerializerOptions
        {
            PropertyNamingPolicy = JsonNamingPolicy.CamelCase,
            Encoder = JavaScriptEncoder.UnsafeRelaxedJsonEscaping
        };
        options.Converters.Add(new CanonicalDateTimeOffsetConverter());
        return options;
    }

    private sealed class CanonicalDateTimeOffsetConverter : JsonConverter<DateTimeOffset>
    {
        public override DateTimeOffset Read(
            ref Utf8JsonReader reader,
            Type typeToConvert,
            JsonSerializerOptions options) => reader.GetDateTimeOffset();

        public override void Write(
            Utf8JsonWriter writer,
            DateTimeOffset value,
            JsonSerializerOptions options) =>
            writer.WriteStringValue(value.ToString("O", CultureInfo.InvariantCulture));
    }

    private static string CanonicalJson<T>(T value)
    {
        using var document = JsonDocument.Parse(JsonSerializer.Serialize(value, CanonicalOptions));
        using var stream = new MemoryStream();
        using (var writer = new Utf8JsonWriter(stream, new JsonWriterOptions { Encoder = JavaScriptEncoder.UnsafeRelaxedJsonEscaping }))
        {
            WriteCanonical(document.RootElement, writer);
        }
        return Encoding.UTF8.GetString(stream.ToArray());
    }

    private static void WriteCanonical(JsonElement element, Utf8JsonWriter writer)
    {
        switch (element.ValueKind)
        {
            case JsonValueKind.Object:
                writer.WriteStartObject();
                foreach (var property in element.EnumerateObject().OrderBy(x => x.Name, StringComparer.Ordinal))
                {
                    writer.WritePropertyName(property.Name);
                    WriteCanonical(property.Value, writer);
                }
                writer.WriteEndObject();
                break;
            case JsonValueKind.Array:
                writer.WriteStartArray();
                foreach (var item in element.EnumerateArray()) WriteCanonical(item, writer);
                writer.WriteEndArray();
                break;
            case JsonValueKind.String:
                writer.WriteStringValue(element.GetString());
                break;
            case JsonValueKind.Number:
                writer.WriteRawValue(element.GetRawText());
                break;
            case JsonValueKind.True:
                writer.WriteBooleanValue(true);
                break;
            case JsonValueKind.False:
                writer.WriteBooleanValue(false);
                break;
            case JsonValueKind.Null:
                writer.WriteNullValue();
                break;
            default:
                throw new FrameworkException("OPF-E8002", "Unsupported canonical JSON value.");
        }
    }

    public bool Verify()
    {
        var previous = new string('0', 64);
        for (var i = 0; i < _entries.Count; i++)
        {
            var row = _entries[i];
            if (row.Sequence != i + 1 || row.PreviousHash != previous) return false;
            var material = Encoding.UTF8.GetBytes($"{row.Sequence}\n{row.PreviousHash}\n{row.PayloadJson}");
            var expected = Convert.ToHexString(SHA256.HashData(material)).ToLowerInvariant();
            if (!CryptographicOperations.FixedTimeEquals(
                    Encoding.ASCII.GetBytes(expected), Encoding.ASCII.GetBytes(row.EntryHash)))
                return false;
            previous = expected;
        }
        return true;
    }
}

/// <summary>Junior Podsystems: descriptive readiness registry; never loads modules.</summary>
public static class JuniorPodsystems
{
    private static readonly HashSet<string> States = new(StringComparer.Ordinal)
        { "ready", "partial", "blocked", "unavailable", "unknown" };

    public static IReadOnlyDictionary<string, int> Summarize(IEnumerable<SubsystemDescriptor> descriptors)
    {
        ArgumentNullException.ThrowIfNull(descriptors);
        var rows = descriptors.Take(257).ToArray();
        if (rows.Length > 256) throw new FrameworkException("OPF-E9001", "Subsystem count exceeds 256.");
        foreach (var row in rows)
        {
            if (!UtilaiViop.IsToken(row.Id) || !UtilaiViop.IsToken(row.Capability, 128) || !States.Contains(row.State))
                throw new FrameworkException("OPF-E9002", "Invalid subsystem descriptor.");
            if (!row.ReadOnly)
                throw new FrameworkException("OPF-E9003", "Only read-only subsystem descriptors are accepted.");
        }
        return new SortedDictionary<string, int>(StringComparer.Ordinal)
        {
            ["registered"] = rows.Length,
            ["ready"] = rows.Count(x => x.State == "ready"),
            ["partial"] = rows.Count(x => x.State == "partial"),
            ["blocked"] = rows.Count(x => x.State == "blocked"),
            ["unavailable"] = rows.Count(x => x.State == "unavailable"),
            ["unknown"] = rows.Count(x => x.State == "unknown")
        };
    }
}


/// <summary>Stable output of one caller-authorized framework evaluation.</summary>
public sealed record FrameworkPipelineResult(
    IReadOnlyDictionary<string, int> Inventory,
    IReadOnlyList<CandidateEdge> Candidates,
    IReadOnlyList<TelemetryValue> Telemetry,
    IReadOnlyDictionary<string, int> Subsystems,
    IReadOnlyList<AuditEntry> AuditEntries,
    string AuditHead,
    bool AuditVerified);

/// <summary>
/// Composes the nine frameworks over caller-supplied data only.
/// No platform probing, file access, network access or device mutation occurs here.
/// </summary>
public static class OplagueFrameworkPipeline
{
    public static FrameworkPipelineResult Run(
        string action,
        IEnumerable<DeviceFact> devices,
        IEnumerable<EvidenceObservation> evidence,
        IEnumerable<(string PackageId, IEnumerable<string> HardwareIds)> packages,
        IEnumerable<TelemetryValue> telemetry,
        IEnumerable<SubsystemDescriptor> subsystems)
    {
        Pen7.Demand(action);
        ArgumentNullException.ThrowIfNull(devices);
        ArgumentNullException.ThrowIfNull(evidence);
        ArgumentNullException.ThrowIfNull(packages);
        ArgumentNullException.ThrowIfNull(telemetry);
        ArgumentNullException.ThrowIfNull(subsystems);

        var deviceRows = devices.Take(FrameworkContract.MaxEvidenceItems + 1).ToArray();
        var evidenceRows = evidence.Take(FrameworkContract.MaxEvidenceItems + 1).ToArray();
        var telemetryRows = telemetry.Take(FrameworkContract.MaxEvidenceItems + 1).ToArray();
        var subsystemRows = subsystems.Take(257).ToArray();

        if (deviceRows.Length > FrameworkContract.MaxEvidenceItems ||
            evidenceRows.Length > FrameworkContract.MaxEvidenceItems ||
            telemetryRows.Length > FrameworkContract.MaxEvidenceItems)
            throw new FrameworkException("OPF-EA001", "Pipeline input exceeds the common record limit.");
        if (subsystemRows.Length > 256)
            throw new FrameworkException("OPF-EA002", "Pipeline subsystem count exceeds 256.");

        foreach (var item in evidenceRows) Soba.Validate(item);
        var inventory = HeightGg.Summarize(deviceRows);
        var candidates = Hgp.BuildCandidates(deviceRows, packages);
        var normalizedTelemetry = telemetryRows.Select(NeTeNeTam.Normalize).ToArray();
        var subsystemSummary = JuniorPodsystems.Summarize(subsystemRows);

        var audit = new Gfar();
        foreach (var item in evidenceRows) audit.Append(item);

        return new FrameworkPipelineResult(
            inventory,
            candidates,
            normalizedTelemetry,
            subsystemSummary,
            audit.Entries.ToArray(),
            audit.Head,
            audit.Verify());
    }
}
