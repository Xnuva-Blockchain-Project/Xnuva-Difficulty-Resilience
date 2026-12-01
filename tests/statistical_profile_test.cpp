// SPDX-License-Identifier: MIT
#include <xnuva/resilience/statistical_profile.h>
#include <iostream>
using namespace xnuva::resilience;
int main() {
    StatisticalProfile p;
    unsigned checks=0,fail=0;
    auto check=[&](bool ok){++checks;if(!ok)++fail;};
    auto warm=[&]{
        p.reset();
        for(unsigned i=0;i<360;++i)
            check(p.observe({10.,i%20==0?1u:0u,i%20==0?1000.:0.,1000.})==StatisticalSignal::warming);
    };
    warm();
    check(p.observe({10.,0,0.,1000.})==StatisticalSignal::ordinary);
    check(p.observe({10.,1,1000.,1000.})==StatisticalSignal::ordinary);
    check(p.observe({10.,40,40000.,1000.})==StatisticalSignal::deviation);
    check(p.observe({30.,0,0.,1000.})==StatisticalSignal::coverage_gap);
    check(p.observe({10.,0,0.,1000.})==StatisticalSignal::warming);
    warm();
    for(unsigned i=0;i<30;++i) check(p.observe({10.,0,0.,1000.})==StatisticalSignal::ordinary);
    check(p.observe({10.,65,65000.,1000.})==StatisticalSignal::coverage_gap);
    check(p.observe({10.,0,1.,1000.})==StatisticalSignal::coverage_gap);
    std::cout<<checks<<" checks, "<<fail<<" failures\n";
    return fail?1:0;
}
