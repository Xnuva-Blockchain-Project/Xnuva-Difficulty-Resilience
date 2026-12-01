// SPDX-License-Identifier: MIT
#include <xnuva/resilience/tip_observation.h>
#include <cmath>
#include <iostream>
#include <limits>
using xnuva::resilience::TipObservation;
int main() {
    int checks=0, failures=0;
    auto check=[&](bool ok){++checks;if(!ok)++failures;};
    TipObservation t;
    check(!t.observe(0,true,false,0));
    check(!t.observe(1000,true,true,10));
    check(!t.observe(1000,true,true,20));
    auto s=t.observe(60000,true,true,30);
    check(s && s->elapsed_ms==60000 && s->blocks==3 && s->work==60);
    check(!t.observe(60001,true,true,5));
    check(!t.observe(60002,true,false,1000)); // reorg/batch
    s=t.observe(120002,true,true,7);
    check(s && s->blocks==1 && s->work==7);
    check(!t.observe(130000,false,true,500)); // initial sync
    check(!t.observe(140000,true,true,500)); // new anchor
    s=t.observe(200000,true,true,9);
    check(s && s->blocks==1 && s->work==9);
    check(!t.observe(4000000,true,true,100)); // long gap
    check(!t.observe(3999999,true,true,100)); // clock reversal
    check(!t.observe(4000000,true,true,std::numeric_limits<double>::infinity()));
    s=t.observe(4060000,true,true,2);
    check(s && s->work==2 && s->blocks==1);
    t.reset();
    check(!t.observe(0,true,true,3));
    check(!t.observe(1,true,true,0));
    check(!t.observe(-1,true,true,1));
    std::cout<<checks<<" checks, "<<failures<<" failures\n";
    return failures?1:0;
}
