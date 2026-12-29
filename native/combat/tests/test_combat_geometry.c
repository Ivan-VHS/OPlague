#include "oplague/combat_geometry.h"
#include <assert.h>
#include <stdio.h>
int main(void) {
    OplagueCombatContact hit = oplague_combat_aabb_contact(
        (OplagueCombatAabb){0,0,10,10}, (OplagueCombatAabb){9,9,10,10});
    assert(hit.overlaps && hit.overlap_x == 1 && hit.overlap_y == 1);
    hit = oplague_combat_aabb_contact((OplagueCombatAabb){0,0,10,10},
                                      (OplagueCombatAabb){10,0,10,10});
    assert(!hit.overlaps);
    hit = oplague_combat_aabb_contact((OplagueCombatAabb){0,0,0,10},
                                      (OplagueCombatAabb){0,0,10,10});
    assert(!hit.overlaps);
    hit = oplague_combat_aabb_contact((OplagueCombatAabb){INT32_MAX-2,0,10,10},
                                      (OplagueCombatAabb){0,0,10,10});
    assert(!hit.overlaps);
    puts("OPLAGUE POTREBY COMBAT GEOMETRY: PASS");
    return 0;
}
