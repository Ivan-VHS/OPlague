<?php
declare(strict_types=1);

namespace OPlague\Frameworks;

use JsonException;
use RuntimeException;

final class FrameworkError extends RuntimeException
{
    public function __construct(public readonly string $errorCode, string $message)
    {
        parent::__construct($message);
    }
}

final class OplagueFrameworks
{
    public const SCHEMA = 'oplague.frameworks.v1';
    public const MAX_ITEMS = 4096;
    public const MAX_PAYLOAD_BYTES = 1048576;

    private const ALLOWED_ACTIONS = [
        'inspect', 'compare', 'export-report', 'validate-package', 'verify-evidence',
    ];

    public static function importJson(string $json): array
    {
        if (strlen($json) > 16777216) {
            throw new FrameworkError('OPF-P001', 'Input exceeds 16 MiB.');
        }

        self::assertNoDuplicateKeys($json);
        try {
            $value = json_decode($json, true, 32, JSON_THROW_ON_ERROR);
        } catch (JsonException $error) {
            throw new FrameworkError('OPF-P002', 'Input is not valid bounded JSON.');
        }

        if (!is_array($value) || array_is_list($value)) {
            throw new FrameworkError('OPF-P003', 'Evidence envelope must be a JSON object.');
        }
        return $value;
    }

    public static function validateObservation(array $item): void
    {
        foreach (['schema', 'provider', 'sourceId', 'kind', 'capturedAt', 'payloadBytes', 'sha256', 'validationState', 'hardwareId', 'subject'] as $requiredField) {
            if (!array_key_exists($requiredField, $item)) {
                throw new FrameworkError('OPF-P009', 'Missing canonical observation field: ' . $requiredField);
            }
        }
        if (($item['schema'] ?? null) !== self::SCHEMA) {
            throw new FrameworkError('OPF-P010', 'Unsupported evidence schema.');
        }
        foreach (['provider', 'sourceId', 'kind'] as $field) {
            $value = $item[$field] ?? null;
            if (!is_string($value) || !self::validToken($value, $field === 'kind' ? 128 : 256)) {
                throw new FrameworkError('OPF-P011', 'Invalid provenance field: ' . $field);
            }
        }
        $bytes = $item['payloadBytes'] ?? null;
        if (!is_int($bytes) || $bytes < 0 || $bytes > self::MAX_PAYLOAD_BYTES) {
            throw new FrameworkError('OPF-P012', 'Payload size is invalid or exceeds the limit.');
        }
        $digest = $item['sha256'] ?? null;
        if (!is_string($digest) || !preg_match('/^[0-9a-f]{64}$/D', $digest)) {
            throw new FrameworkError('OPF-P013', 'SHA-256 must be 64 lowercase hexadecimal characters.');
        }
        $capturedAt = $item['capturedAt'] ?? null;
        if (!is_string($capturedAt) ||
            preg_match('/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,7})?(?:Z|[+-]\d{2}:\d{2})$/D', $capturedAt) !== 1) {
            throw new FrameworkError('OPF-P015', 'Capture timestamp must use the bounded RFC3339 profile.');
        }
        if (($item['hardwareId'] !== null &&
                (!is_string($item['hardwareId']) || preg_match('/^[\x21-\x7E]{1,512}$/D', $item['hardwareId']) !== 1)) ||
            ($item['subject'] !== null &&
                (!is_string($item['subject']) || preg_match('/^[\x20-\x7E]{0,256}$/D', $item['subject']) !== 1))) {
            throw new FrameworkError('OPF-P016', 'Optional evidence fields must be bounded printable ASCII or null.');
        }
        $state = $item['validationState'] ?? null;
        if (!in_array($state, ['valid', 'invalid', 'unknown', 'unavailable'], true)) {
            throw new FrameworkError('OPF-P014', 'Unknown validation state.');
        }
    }

    public static function isAllowedAction(string $action): bool
    {
        return in_array($action, self::ALLOWED_ACTIONS, true);
    }

    public static function summarize(array $observations): array
    {
        if (!array_is_list($observations) || count($observations) > self::MAX_ITEMS) {
            throw new FrameworkError('OPF-P020', 'Evidence must be a list containing at most 4096 entries.');
        }

        $providers = [];
        $states = [];
        foreach ($observations as $item) {
            if (!is_array($item)) {
                throw new FrameworkError('OPF-P021', 'Each observation must be an object.');
            }
            self::validateObservation($item);
            $providers[$item['provider']] = true;
            $state = $item['validationState'];
            $states[$state] = ($states[$state] ?? 0) + 1;
        }
        ksort($states, SORT_STRING);

        return [
            'schema' => self::SCHEMA,
            'count' => count($observations),
            'providerCount' => count($providers),
            'states' => $states,
            'driverMutationAllowed' => false,
        ];
    }

    public static function auditChain(array $observations): array
    {
        if (!array_is_list($observations) || count($observations) > self::MAX_ITEMS) {
            throw new FrameworkError('OPF-P030', 'Audit input must be a list containing at most 4096 entries.');
        }

        $previous = str_repeat('0', 64);
        $entries = [];
        foreach ($observations as $index => $item) {
            if (!is_array($item)) {
                throw new FrameworkError('OPF-P031', 'Audit payload must be an object.');
            }
            self::validateObservation($item);
            $payload = self::canonicalJson($item);
            $sequence = $index + 1;
            $hash = hash('sha256', $sequence . "\n" . $previous . "\n" . $payload);
            $entries[] = [
                'sequence' => $sequence,
                'previousHash' => $previous,
                'payloadJson' => $payload,
                'entryHash' => $hash,
            ];
            $previous = $hash;
        }

        return [
            'schema' => 'oplague.gfar-chain.v1',
            'entries' => $entries,
            'head' => $previous,
            'isDigitalSignature' => false,
        ];
    }

    public static function verifyAuditChain(array $chain): bool
    {
        if (($chain['schema'] ?? null) !== 'oplague.gfar-chain.v1' ||
            !is_array($chain['entries'] ?? null) ||
            !array_is_list($chain['entries']) ||
            count($chain['entries']) > self::MAX_ITEMS) {
            return false;
        }

        $previous = str_repeat('0', 64);
        foreach ($chain['entries'] as $index => $entry) {
            if (!is_array($entry) ||
                ($entry['sequence'] ?? null) !== $index + 1 ||
                ($entry['previousHash'] ?? null) !== $previous ||
                !is_string($entry['payloadJson'] ?? null) ||
                !is_string($entry['entryHash'] ?? null)) {
                return false;
            }

            try {
                $payload = json_decode($entry['payloadJson'], true, 32, JSON_THROW_ON_ERROR);
            } catch (JsonException $error) {
                return false;
            }
            if (!is_array($payload) || array_is_list($payload) ||
                self::canonicalJson($payload) !== $entry['payloadJson']) {
                return false;
            }

            $expected = hash(
                'sha256',
                ($index + 1) . "\n" . $previous . "\n" . $entry['payloadJson']
            );
            if (!hash_equals($expected, $entry['entryHash'])) {
                return false;
            }
            $previous = $expected;
        }

        return is_string($chain['head'] ?? null) &&
            hash_equals($previous, $chain['head']);
    }

    private static function assertNoDuplicateKeys(string $json): void
    {
        $offset = 0;
        self::skipJsonWhitespace($json, $offset);
        self::scanJsonValue($json, $offset, 0);
        self::skipJsonWhitespace($json, $offset);
        if ($offset !== strlen($json)) {
            throw new FrameworkError('OPF-P004', 'Trailing data follows the JSON value.');
        }
    }

    private static function skipJsonWhitespace(string $json, int &$offset): void
    {
        $length = strlen($json);
        while ($offset < $length && str_contains(" \t\r\n", $json[$offset])) {
            ++$offset;
        }
    }

    private static function scanJsonValue(string $json, int &$offset, int $depth): void
    {
        if ($depth > 32) {
            throw new FrameworkError('OPF-P005', 'JSON nesting exceeds the depth limit.');
        }
        self::skipJsonWhitespace($json, $offset);
        $character = $json[$offset] ?? '';
        if ($character === '{') {
            self::scanJsonObject($json, $offset, $depth + 1);
            return;
        }
        if ($character === '[') {
            self::scanJsonArray($json, $offset, $depth + 1);
            return;
        }
        if ($character === '"') {
            self::scanJsonString($json, $offset);
            return;
        }

        $length = strlen($json);
        $start = $offset;
        while ($offset < $length &&
            !str_contains(",]} \t\r\n", $json[$offset])) {
            ++$offset;
        }
        if ($offset === $start) {
            throw new FrameworkError('OPF-P006', 'Malformed JSON value.');
        }
    }

    private static function scanJsonObject(string $json, int &$offset, int $depth): void
    {
        ++$offset; // opening brace
        self::skipJsonWhitespace($json, $offset);
        if (($json[$offset] ?? '') === '}') {
            ++$offset;
            return;
        }

        $seen = [];
        while (true) {
            self::skipJsonWhitespace($json, $offset);
            if (($json[$offset] ?? '') !== '"') {
                throw new FrameworkError('OPF-P007', 'JSON object key must be a string.');
            }
            $key = self::scanJsonString($json, $offset);
            $marker = 'key:' . $key;
            if (isset($seen[$marker])) {
                throw new FrameworkError('OPF-P008', 'Duplicate JSON object key detected.');
            }
            $seen[$marker] = true;

            self::skipJsonWhitespace($json, $offset);
            if (($json[$offset] ?? '') !== ':') {
                throw new FrameworkError('OPF-P006', 'JSON object key is missing a colon.');
            }
            ++$offset;
            self::scanJsonValue($json, $offset, $depth);

            self::skipJsonWhitespace($json, $offset);
            $separator = $json[$offset] ?? '';
            if ($separator === '}') {
                ++$offset;
                return;
            }
            if ($separator !== ',') {
                throw new FrameworkError('OPF-P006', 'Malformed JSON object separator.');
            }
            ++$offset;
        }
    }

    private static function scanJsonArray(string $json, int &$offset, int $depth): void
    {
        ++$offset; // opening bracket
        self::skipJsonWhitespace($json, $offset);
        if (($json[$offset] ?? '') === ']') {
            ++$offset;
            return;
        }

        while (true) {
            self::scanJsonValue($json, $offset, $depth);
            self::skipJsonWhitespace($json, $offset);
            $separator = $json[$offset] ?? '';
            if ($separator === ']') {
                ++$offset;
                return;
            }
            if ($separator !== ',') {
                throw new FrameworkError('OPF-P006', 'Malformed JSON array separator.');
            }
            ++$offset;
        }
    }

    private static function scanJsonString(string $json, int &$offset): string
    {
        $length = strlen($json);
        $start = $offset;
        if (($json[$offset] ?? '') !== '"') {
            throw new FrameworkError('OPF-P006', 'Expected JSON string.');
        }
        ++$offset;
        while ($offset < $length) {
            $character = $json[$offset];
            if ($character === '\\') {
                $offset += 2;
                continue;
            }
            if ($character === '"') {
                ++$offset;
                try {
                    $decoded = json_decode(substr($json, $start, $offset - $start), true, 2, JSON_THROW_ON_ERROR);
                } catch (JsonException $error) {
                    throw new FrameworkError('OPF-P006', 'Malformed JSON string.');
                }
                if (!is_string($decoded)) {
                    throw new FrameworkError('OPF-P006', 'Malformed JSON string.');
                }
                return $decoded;
            }
            if (ord($character) < 0x20) {
                throw new FrameworkError('OPF-P006', 'Control character inside JSON string.');
            }
            ++$offset;
        }
        throw new FrameworkError('OPF-P006', 'Unterminated JSON string.');
    }

    private static function validToken(string $value, int $maxLength): bool
    {
        return $value !== '' && strlen($value) <= $maxLength &&
            preg_match('/^[A-Za-z0-9._-]+$/D', $value) === 1;
    }

    private static function canonicalJson(mixed $value): string
    {
        $normalized = self::sortObjectKeys($value);
        try {
            return json_encode(
                $normalized,
                JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE | JSON_THROW_ON_ERROR
            );
        } catch (JsonException $error) {
            throw new FrameworkError('OPF-P032', 'Payload cannot be canonically encoded.');
        }
    }

    private static function sortObjectKeys(mixed $value): mixed
    {
        if (!is_array($value)) {
            if (is_float($value) && !is_finite($value)) {
                throw new FrameworkError('OPF-P033', 'Non-finite numbers are not supported.');
            }
            return $value;
        }

        if (array_is_list($value)) {
            return array_map(self::sortObjectKeys(...), $value);
        }

        ksort($value, SORT_STRING);
        foreach ($value as $key => $item) {
            $value[$key] = self::sortObjectKeys($item);
        }
        return $value;
    }
}
