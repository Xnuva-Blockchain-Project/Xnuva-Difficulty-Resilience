// SPDX-License-Identifier: MIT
#include <xnuva/resilience/evidence.h>
#include <xnuva/resilience/lifecycle.h>
#include <cstdlib>
#include <iostream>
using namespace xnuva::resilience;
using namespace std::chrono_literals;
int main() {
    const Parent a{"A","work-A"}, b{"B","work-B"};
    const auto now=EvidenceClock::time_point{}+100s;
    Observation one{"peer-1","group-1",a,Relation::exact_parent,now,true};
    Observation two{"peer-2","group-2",a,Relation::exact_parent,now,true};
    unsigned n=0;
    auto require=[&](bool ok){++n;if(!ok){std::cerr<<"evidence checkpoint "<<n<<" failed\n";std::exit(EXIT_FAILURE);}};
    auto check=[&](std::vector<Observation> v,Evidence expected) {
        require(assess(a,v,now,30s)==expected);
    };
    check({},Evidence::unknown);
    check({one},Evidence::unknown);
    check({one,two},Evidence::corroborated);
    check({one,one},Evidence::unknown);
    auto changed=two;
    changed.group=one.group; check({one,changed},Evidence::unknown);
    changed=two; changed.connected=false; check({one,changed},Evidence::unknown);
    changed=two; changed.observed=now-30s; check({one,changed},Evidence::unknown);
    changed.observed=now+1s; check({one,changed},Evidence::unknown);
    changed=two; changed.parent=b; check({one,changed},Evidence::unknown);
    changed.parent={"A","wrong-work"}; check({one,changed},Evidence::unknown);
    changed=two; changed.relation=Relation::unverified; check({one,changed},Evidence::unknown);
    Observation conflict{"peer-3","group-3",b,Relation::verified_conflict,now,true};
    check({one,two,conflict},Evidence::conflicting);
    conflict.observed=now-30s; check({one,two,conflict},Evidence::corroborated);
    changed=two; changed.observed=now-1s;
    auto disconnected=two; disconnected.connected=false;
    check({one,changed,disconnected},Evidence::unknown);
    check({one,disconnected,changed},Evidence::unknown);
    check({one,two,disconnected},Evidence::conflicting);
    check({one,disconnected,two},Evidence::conflicting);
    require(assess(b,{one,two},now,30s)==Evidence::unknown);
    require(assess(a,{one,two},now,0s)==Evidence::unknown);
    RecoveryPermission permit{a,now-1s,now+10s,true};
    require(permit.valid_for(a,now));
    require(!permit.valid_for(b,now));
    require(!permit.valid_for(a,now+10s));
    require(!permit.valid_for(a,now-2s));
    permit.authorized=false; require(!permit.valid_for(a,now));
    permit.authorized=true;
    Snapshot s{true,false,true,true,true,true,false,assess(a,{one,two},now,30s),permit.valid_for(a,now),true};
    require(decide(Intent::mine,s)==Decision::mine_recovery);
    s.evidence=assess(b,{one,two},now,30s);
    s.recovery_permitted=permit.valid_for(b,now);
    require(decide(Intent::mine,s)==Decision::paused_evidence);
    s.evidence=Evidence::corroborated;
    require(decide(Intent::mine,s)==Decision::paused_recovery_policy);
    // Multiple local supervisors: no shared global authority or chain selector.
    Lifecycle left,right;
    left.start(); right.start();
    Lifecycle::Job old{"A","old"}, fresh{"B","fresh"};
    s.evidence=Evidence::corroborated;s.recovery_permitted=true;
    require(left.tick(s,"A",old,now)==Lifecycle::Action::hash);
    require(right.tick(s,"A",old,now)==Lifecycle::Action::hash);
    s.active_tip_is_best_header=false;
    require(left.tick(s,"A",old,now)==Lifecycle::Action::cancel_and_join);
    require(!left.can_submit(s,"A",old));
    left.joined();
    s.active_tip_is_best_header=true;s.initial_download=false;s.fresh_tip=true;
    s.recovery_permitted=false;
    require(left.tick(s,"B",fresh,now)==Lifecycle::Action::hash);
    s.connected=false;
    require(right.tick(s,"A",old,now)==Lifecycle::Action::cancel_and_join);
    right.joined();
    s.connected=true;
    require(right.tick(s,"B",old,now)==Lifecycle::Action::request_work);
    require(right.tick(s,"B",fresh,now)==Lifecycle::Action::hash);
    require(!right.can_submit(s,"B",old));
    std::cout<<n<<" evidence, expiry and multi-supervisor policy checks PASS\n";
}
