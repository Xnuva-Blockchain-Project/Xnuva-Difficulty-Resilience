// SPDX-License-Identifier: MIT
#include <xnuva/resilience/network_policy.h>
#include <cstdlib>
#include <iostream>
#include <limits>
using namespace xnuva::resilience;
int main() {
    unsigned checks=0;
    for(unsigned mask=0;mask<32;++mask) {
        for(std::int64_t spacing:{1,300,600}) {
            for(std::int64_t age:{-1,0,1,899,900,901,1799,1800,1801,3600}) {
                NetworkPolicyInput s{bool(mask&1),bool(mask&2),bool(mask&4),
                    bool(mask&8),bool(mask&16),age,spacing};
                // Original inherited stale-tip predicate in a bounded
                // domain, with first-use initialization made explicit.
                const bool stale=s.have_tip_update && !s.blocks_in_flight && age>3*spacing;
                const bool extra=!s.loading && s.network_active && s.automatic_outbound && stale;
                if(tip_may_be_stale(s)!=stale || request_extra_outbound(s)!=extra)
                    return EXIT_FAILURE;
                ++checks;
            }
        }
    }
    NetworkPolicyInput s{false,true,true,false,true,901,300};
    if(!request_extra_outbound(s)) return EXIT_FAILURE;
    s.target_spacing_seconds=0;
    if(request_extra_outbound(s)) return EXIT_FAILURE;
    s.target_spacing_seconds=std::numeric_limits<std::int64_t>::max();
    s.elapsed_seconds=std::numeric_limits<std::int64_t>::max();
    if(request_extra_outbound(s)) return EXIT_FAILURE;
    std::cout<<checks<<" inherited network-policy parity cases plus 3 boundary checks PASS\n";
}
