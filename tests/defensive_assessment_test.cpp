// SPDX-License-Identifier: MIT
#include <xnuva/resilience/defensive_assessment.h>
#include <cstdlib>
#include <iostream>
using namespace xnuva::resilience;
int main() {
    unsigned checks=0;
    auto check=[&](bool ok){
        ++checks;
        if(!ok){std::cerr<<"defensive assessment check "<<checks<<" failed\n";std::exit(EXIT_FAILURE);}
    };
    for(auto intent:{Intent::stopped,Intent::mine})
    for(auto evidence:{Evidence::unknown,Evidence::conflicting,Evidence::corroborated})
    for(unsigned mask=0;mask<512;++mask) {
        Snapshot s{bool(mask&1),bool(mask&2),bool(mask&4),bool(mask&8),
            bool(mask&16),bool(mask&32),bool(mask&64),evidence,bool(mask&128),bool(mask&256)};
        for(auto power:{PowerSignal::unavailable,PowerSignal::warmup,PowerSignal::normal,
            PowerSignal::surge_unresolved,PowerSignal::sustained_increase,PowerSignal::power_collapse,
            PowerSignal::low_power,PowerSignal::sustained_decrease})
        for(bool current:{false,true})
        for(bool discover:{false,true}) {
            NetworkPolicyInput net{false,true,discover,false,true,901,300};
            auto result=assess_defences({intent,s,net,power,current});
            // All combinations preserve the exact existing mining decision.
            check(result.mining==decide(intent,s) &&
                  result.request_peer_discovery==request_extra_outbound(net) &&
                  (current || result.advisory==Advisory::unavailable));
        }
    }
    check(power_advisory(PowerSignal::surge_unresolved,true)==Advisory::monitor_surge);
    check(power_advisory(PowerSignal::power_collapse,true)==Advisory::investigate_liveness);
    check(power_advisory(PowerSignal::low_power,true)==Advisory::investigate_liveness);
    check(power_advisory(PowerSignal::sustained_increase,true)==Advisory::adapt_profile);
    check(power_advisory(PowerSignal::sustained_decrease,true)==Advisory::adapt_profile);
    check(power_advisory(PowerSignal::normal,true)==Advisory::ordinary);
    check(power_advisory(PowerSignal::warmup,true)==Advisory::unavailable);
    check(power_advisory(PowerSignal::unavailable,true)==Advisory::unavailable);
    std::cout<<checks<<" independent defensive assessment policy checks PASS\n";
}
