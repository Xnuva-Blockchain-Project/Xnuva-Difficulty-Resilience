// SPDX-License-Identifier: MIT
#include <xnuva/resilience/adaptive_profile.h>
#include <iostream>
#include <limits>
using namespace xnuva::resilience;
int main() {
    unsigned count=0,fail=0;
    auto check=[&](bool ok){++count;if(!ok)++fail;};
    AdaptiveProfile p;
    auto warm=[&]{
        p.reset();
        for(int i=0;i<6;++i)
            check(p.observe({300000,4,300.0}).direction==ProfileDirection::warming);
    };
    warm();
    auto n=p.observe({300000,4,300.0});
    check(n.direction==ProfileDirection::normal && n.tier==0);
    for(double r:{2.,4.,8.}) {
        auto a=p.observe({300000,4,300*r});
        check(a.direction==ProfileDirection::rising && a.tier==(r==2?1u:r==4?2u:3u));
    }
    auto a=p.observe({300000,4,37.5});
    check(a.direction==ProfileDirection::falling && a.tier==3 && !a.rebased);
    warm();
    for(int i=0;i<6;++i) {
        a=p.observe({300000,4,2400.0});
        check(a.rebased==(i==5));
    }
    check(p.observe({300000,4,2400.0}).direction==ProfileDirection::warming);
    warm();
    for(int i=0;i<6;++i) {
        a=p.observe({300000,4,37.5});
        check(a.rebased==(i==5));
    }
    check(p.observe({300000,4,37.5}).direction==ProfileDirection::warming);
    check(p.observe({0,1,1.0}).direction==ProfileDirection::warming);
    check(p.observe({300000,1,std::numeric_limits<double>::infinity()}).direction==ProfileDirection::warming);
    TipObservation t;
    t.observe(0,true,false,0);
    check(t.discontinuous());
    t.observe(60000,true,true,1);
    check(!t.discontinuous());
    t.observe(60001,true,false,0);
    check(t.discontinuous());
    t.observe(60002,false,false,0);
    check(t.discontinuous());
    std::cout<<count<<" checks, "<<fail<<" failures\n";
    return fail?1:0;
}
