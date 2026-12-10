<?php
declare(strict_types=1);

require_once __DIR__ . '/../src/OplagueFrameworks.php';

use OPlague\Frameworks\OplagueFrameworks;

$observation = [
    'schema' => OplagueFrameworks::SCHEMA,
    'provider' => 'OPlague',
    'sourceId' => 'pnp.inventory',
    'kind' => 'device.snapshot',
    'payloadBytes' => 64,
    'sha256' => str_repeat('a', 64),
    'validationState' => 'valid',
];

$summary = OplagueFrameworks::summarize([$observation]);
assert($summary['count'] === 1);
assert($summary['driverMutationAllowed'] === false);
assert(OplagueFrameworks::isAllowedAction('inspect'));
assert(!OplagueFrameworks::isAllowedAction('install-driver'));

$chain = OplagueFrameworks::auditChain([$observation]);
assert(count($chain['entries']) === 1);
assert(strlen($chain['head']) === 64);
assert($chain['isDigitalSignature'] === false);

echo "OPLAGUE_PHP_FRAMEWORKS:PASS\n";
