// SPDX-License-Identifier: MIT
#include <xnuva/resilience/controller.h>
#include <iostream>
#include <cstdlib>
using namespace xnuva::resilience;

int main()
{
    // Exhaust every combination of flags, peer evidence and mining intent.
    // Explicit assertions are not compiled away in Release builds.
    unsigned cases=0;
    for (unsigned mask=0; mask<512; ++mask) {
        for (auto evidence : {Evidence::unknown, Evidence::conflicting, Evidence::corroborated}) {
            for (auto intent : {Intent::stopped, Intent::mine}) {
                Snapshot s;
                s.connected=mask&1; s.loading=mask&2;
                s.chain_identity_valid=mask&4; s.scripts_valid=mask&8;
                s.active_tip_is_best_header=mask&16; s.initial_download=mask&32;
                s.fresh_tip=mask&64; s.recovery_permitted=mask&128;
                s.template_matches_current_parent=mask&256;
                s.evidence=evidence;
                const auto d=decide(intent,s);
                const bool safe=intent==Intent::mine && s.connected && !s.loading &&
                    s.chain_identity_valid && s.scripts_valid &&
                    s.active_tip_is_best_header && s.template_matches_current_parent &&
                    evidence!=Evidence::conflicting;
                const bool normal=!s.initial_download && s.fresh_tip;
                const bool expected=safe && (normal ||
                    (evidence==Evidence::corroborated && s.recovery_permitted));
                if (may_hash(d)!=expected ||
                    (d==Decision::mine_recovery && normal) ||
                    (d==Decision::mine_normal && !normal)) {
                    std::cerr<<"failed mask "<<mask<<"\n"; return EXIT_FAILURE;
                }
                ++cases;
            }
        }
    }
    Snapshot s{true,false,true,true,true,true,false,Evidence::corroborated,true,true};
    if (decide(Intent::mine,s)!=Decision::mine_recovery) return EXIT_FAILURE;
    s.template_matches_current_parent=false;
    if (decide(Intent::mine,s)!=Decision::refresh_work) return EXIT_FAILURE;
    s.recovery_permitted=false;
    if (decide(Intent::mine,s)!=Decision::paused_recovery_policy) return EXIT_FAILURE;
    s.evidence=Evidence::conflicting;
    if (decide(Intent::mine,s)!=Decision::paused_chain) return EXIT_FAILURE;
    s.connected=false;
    if (decide(Intent::mine,s)!=Decision::paused_network) return EXIT_FAILURE;
    if (decide(Intent::stopped,s)!=Decision::stopped) return EXIT_FAILURE;
    std::cout<<cases<<" exhaustive policy combinations plus 6 transition checks PASS\n";
}
