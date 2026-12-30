#include "appguard.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
typedef struct audit_state { unsigned count, denied, degraded; } audit_state;
static void capture_audit(const vee_finding *f, void *context) {
    audit_state *s=(audit_state *)context;
    assert(f!=NULL && f->level_id>=1U && f->level_id<=666U);
    assert(f->rule_id!=NULL && f->rule_id[0]!='\0');
    assert(f->object_id!=NULL && f->object_id[0]!='\0');
    assert(f->reason!=NULL && f->reason[0]!='\0');
    s->count++;
    if (f->decision==VEEELZEVUL_DENY) s->denied++;
    if (f->decision==VEEELZEVUL_DEGRADE) s->degraded++;
}
int main(void) {
    vee_guard g;
    audit_state a={0U,0U,0U};
    char exact_identifier[65];
    char oversized_identifier[66];
    char exact_path[129];
    char oversized_path[130];
    vee_guard_init(&g,1024U,32U,64U,128U,capture_audit,&a);
    assert(vee_guard_check_payload(&g,112U,"A-09","request-1",512U)==VEEELZEVUL_ALLOW);
    assert(vee_guard_check_payload(&g,112U,"A-09","request-2",2048U)==VEEELZEVUL_DENY);
    assert(vee_guard_check_collection(&g,334U,"M-13","batch-1",16U)==VEEELZEVUL_ALLOW);
    assert(vee_guard_check_collection(&g,334U,"M-13","batch-2",64U)==VEEELZEVUL_DEGRADE);
    assert(vee_guard_check_identifier(&g,223U,"M-03","plugin-1","plugin-v1")==VEEELZEVUL_ALLOW);
    assert(vee_guard_check_identifier(&g,223U,"M-03","plugin-2","bad/name")==VEEELZEVUL_DENY);
    assert(vee_guard_check_relative_path(&g,445U,"A-12","plugin-path-1","plugins/eq.vst3")==VEEELZEVUL_ALLOW);
    assert(vee_guard_check_relative_path(&g,445U,"A-12","plugin-path-2","../outside.dll")==VEEELZEVUL_DENY);
    assert(vee_guard_check_relative_path(&g,445U,"A-12","plugin-path-3","/etc/passwd")==VEEELZEVUL_DENY);

    memset(exact_identifier, 'a', sizeof(exact_identifier) - 1U);
    exact_identifier[sizeof(exact_identifier) - 1U] = '\0';
    memset(oversized_identifier, 'a', sizeof(oversized_identifier) - 1U);
    oversized_identifier[sizeof(oversized_identifier) - 1U] = '\0';
    assert(vee_guard_check_identifier(&g,223U,"M-03","plugin-id-exact",exact_identifier)==VEEELZEVUL_ALLOW);
    assert(vee_guard_check_identifier(&g,223U,"M-03","plugin-id-long",oversized_identifier)==VEEELZEVUL_DENY);

    memset(exact_path, 'a', sizeof(exact_path) - 1U);
    exact_path[sizeof(exact_path) - 1U] = '\0';
    memset(oversized_path, 'a', sizeof(oversized_path) - 1U);
    oversized_path[sizeof(oversized_path) - 1U] = '\0';
    assert(vee_guard_check_relative_path(&g,445U,"A-12","plugin-path-exact",exact_path)==VEEELZEVUL_ALLOW);
    assert(vee_guard_check_relative_path(&g,445U,"A-12","plugin-path-long",oversized_path)==VEEELZEVUL_DENY);

    assert(vee_guard_authorize(&g,223U,"Я-03","driver-install",1)==VEEELZEVUL_ALLOW);
    assert(vee_guard_authorize(&g,223U,"Я-03","driver-install",0)==VEEELZEVUL_DENY);
    assert(vee_guard_authorize(&g,223U,"Я-03","driver-install",-1)==VEEELZEVUL_DENY);

    {
        char max_identifier[65];
        char overlong_identifier[66];
        char max_path[129];
        char overlong_path[130];

        memset(max_identifier, 'a', sizeof max_identifier - 1U);
        max_identifier[sizeof max_identifier - 1U] = '\0';
        memset(overlong_identifier, 'b', sizeof overlong_identifier - 1U);
        overlong_identifier[sizeof overlong_identifier - 1U] = '\0';
        memset(max_path, 'c', sizeof max_path - 1U);
        max_path[sizeof max_path - 1U] = '\0';
        memset(overlong_path, 'd', sizeof overlong_path - 1U);
        overlong_path[sizeof overlong_path - 1U] = '\0';

        assert(vee_guard_check_identifier(
            &g, 223U, "M-03", "identifier-max", max_identifier) == VEEELZEVUL_ALLOW);
        assert(vee_guard_check_identifier(
            &g, 223U, "M-03", "identifier-over", overlong_identifier) == VEEELZEVUL_DENY);
        assert(vee_guard_check_relative_path(
            &g, 445U, "A-12", "path-max", max_path) == VEEELZEVUL_ALLOW);
        assert(vee_guard_check_relative_path(
            &g, 445U, "A-12", "path-over", overlong_path) == VEEELZEVUL_DENY);
    }
    assert(a.count==16U && a.denied>=7U && a.degraded==1U);
    puts("Veelsevul AppGuard runtime smoke tests: PASS");
    return 0;
}
