<?php
declare(strict_types=1);

require_once __DIR__ . '/../src/OplagueFrameworks.php';

use OPlague\Frameworks\OplagueFrameworks;

$observation = [
    'schema' => OplagueFrameworks::SCHEMA,
    'capturedAt' => '2026-12-10T08:00:00.0000000+00:00',
    'hardwareId' => null,
    'provider' => 'OPlague',
    'sourceId' => 'pnp.inventory',
    'kind' => 'device.snapshot',
    'payloadBytes' => 64,
    'sha256' => str_repeat('a', 64),
    'validationState' => 'valid',
    'subject' => 'fixture',
];

$check = static function (bool $condition, string $message): void {
    if (!$condition) {
        throw new RuntimeException($message);
    }
};

$summary = OplagueFrameworks::summarize([$observation]);
$check($summary['count'] === 1, 'summary count');
$check($summary['driverMutationAllowed'] === false, 'mutation invariant');
$check(OplagueFrameworks::isAllowedAction('inspect'), 'inspect allowlist');
$check(!OplagueFrameworks::isAllowedAction('install-driver'), 'driver operation denied');

$chain = OplagueFrameworks::auditChain([$observation]);
$check(count($chain['entries']) === 1, 'chain entry count');
$check(strlen($chain['head']) === 64, 'chain head length');
$check($chain['isDigitalSignature'] === false, 'chain is not a signature');
$check(OplagueFrameworks::verifyAuditChain($chain), 'chain verification');
$check($chain['head'] === '836e648c8ce71d641b42e1d2b7093f1e49817fc5feecde04b07ca2dd930a4cbe', 'GFAR canonical vector must match C# and SQL');

echo "OPLAGUE_PHP_FRAMEWORKS:PASS\n";
