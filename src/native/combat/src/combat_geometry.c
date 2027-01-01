#include "oplague/combat_geometry.h"
#include <limits.h>
bool oplague_combat_aabb_valid(OplagueCombatAabb box) {
    if (box.width <= 0 || box.height <= 0) return false;
    if (box.x > INT32_MAX - box.width || box.y > INT32_MAX - box.height) return false;
    return true;
}
OplagueCombatContact oplague_combat_aabb_contact(OplagueCombatAabb attack, OplagueCombatAabb hurt) {
    OplagueCombatContact out = {false, 0, 0};
    int32_t left, top, right, bottom;
    if (!oplague_combat_aabb_valid(attack) || !oplague_combat_aabb_valid(hurt)) return out;
    left = attack.x > hurt.x ? attack.x : hurt.x;
    top = attack.y > hurt.y ? attack.y : hurt.y;
    right = attack.x + attack.width < hurt.x + hurt.width ? attack.x + attack.width : hurt.x + hurt.width;
    bottom = attack.y + attack.height < hurt.y + hurt.height ? attack.y + attack.height : hurt.y + hurt.height;
    if (left >= right || top >= bottom) return out;
    out.overlaps = true;
    out.overlap_x = right - left;
    out.overlap_y = bottom - top;
    return out;
}
