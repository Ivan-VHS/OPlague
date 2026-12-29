#ifndef OPLAGUE_COMBAT_GEOMETRY_H
#define OPLAGUE_COMBAT_GEOMETRY_H
#include <stdbool.h>
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
typedef struct OplagueCombatAabb { int32_t x, y, width, height; } OplagueCombatAabb;
typedef struct OplagueCombatContact { bool overlaps; int32_t overlap_x, overlap_y; } OplagueCombatContact;
bool oplague_combat_aabb_valid(OplagueCombatAabb box);
OplagueCombatContact oplague_combat_aabb_contact(OplagueCombatAabb attack, OplagueCombatAabb hurt);
#ifdef __cplusplus
}
#endif
#endif
