// SPDX-License-Identifier: MIT
#include <xnuva/resilience/controller.h>
#include <cstdlib>
#include <iostream>
using namespace xnuva::resilience;

int main() {
    Snapshot s{true,false,true,true,true,false,true,Evidence::corroborated,false,true};
    unsigned checks=0;
    auto check=[&](Decision expected,Intent intent=Intent::mine) {
        ++checks;
        if(decide(intent,s)!=expected) {
            std::cerr<<"Scenario checkpoint "<<checks<<" failed\n";
            std::exit(EXIT_FAILURE);
        }
    };
    check(Decision::mine_normal);
    // Locally observed partition: never infer permission from time alone.
    s.connected=false; check(Decision::paused_network);
    s.connected=true; s.evidence=Evidence::unknown;
    s.initial_download=true; s.fresh_tip=false; check(Decision::paused_evidence);
    s.evidence=Evidence::corroborated; check(Decision::paused_recovery_policy);
    s.recovery_permitted=true; check(Decision::mine_recovery);
    // Higher-work header or competing evidence invalidates work permission.
    s.active_tip_is_best_header=false; check(Decision::paused_chain);
    s.active_tip_is_best_header=true; s.evidence=Evidence::conflicting;
    check(Decision::paused_chain);
    // After adapter revalidates a different parent, old permission and job expire.
    s.evidence=Evidence::corroborated; s.recovery_permitted=false;
    s.template_matches_current_parent=false; check(Decision::paused_recovery_policy);
    s.initial_download=false; s.fresh_tip=true; check(Decision::refresh_work);
    s.template_matches_current_parent=true; check(Decision::mine_normal);
    s.loading=true; check(Decision::paused_validation);
    s.loading=false; s.scripts_valid=false; check(Decision::paused_validation);
    s.scripts_valid=true; s.chain_identity_valid=false; check(Decision::paused_chain);
    s.chain_identity_valid=true; check(Decision::mine_normal);
    check(Decision::stopped,Intent::stopped);
    std::cout<<checks<<" synthetic adapter-state transition checks PASS\n";
}
