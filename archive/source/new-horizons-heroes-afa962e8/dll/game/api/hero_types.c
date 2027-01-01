// New Horizons: reserve a private 896-entry AoC type table before database loading.
// The native per-player stats containers are vectors. No original unit IDs are replaced.
#include "hero_type_operands.h"
internal ee_unit_type *g_nh_types[896];
internal void nh_hero_types_install(void) {
    if (!build_is("aoc")) return;
    for (unsigned i=0;i<(sizeof(k_nh_type_operands)/sizeof(k_nh_type_operands[0]));i++) {
        const struct nh_type_operand *p=&k_nh_type_operands[i];
        if (*(uint32_t *)p->at!=p->before) {
            log_line("# New Horizons: type-table operand differs; expansion refused\n");
            return;
        }
    }
    memcpy(g_nh_types,(void *)0x9636AC,871*4);
    for (unsigned i=0;i<(sizeof(k_nh_type_operands)/sizeof(k_nh_type_operands[0]));i++) {
        const struct nh_type_operand *p=&k_nh_type_operands[i];
        uint32_t value=p->count ? p->before+(p->count==2 ? 100 : 25) : (uint32_t)(uintptr_t)g_nh_types+(p->before-0x9636AC)+(p->before>=0x964444 ? 100 : 0);
        if (!patch_code32(p->at,p->before,value)) {
            log_line("# New Horizons: type-table write failed\n");
            ExitProcess(2);
        }
    }
    data_game_types=(uintptr_t)g_nh_types;
    value_game_types_count=896;
    log_line("# New Horizons: AoC type table 871 -> 896, all operands verified\n");
}

