// SPDX-License-Identifier: MIT
#include <xnuva/resilience/lifecycle.h>
#include <cstdlib>
#include <iostream>
using namespace xnuva::resilience;
int main() {
    using A=Lifecycle::Action;
    using namespace std::chrono_literals;
    Lifecycle l;
    Lifecycle::Time t{};
    Lifecycle::Job j{"parent-A","job-1"}, k{"parent-B","job-2"};
    Snapshot s{true,false,true,true,true,false,true,Evidence::corroborated,false,true};
    unsigned n=0;
    auto check=[&](bool v){++n;if(!v){std::cerr<<"failed "<<n<<"\n";std::exit(EXIT_FAILURE);}};
    check(l.tick(s,"parent-A",j,t)==A::idle);
    l.start();
    check(l.tick(s,"parent-A",std::nullopt,t)==A::request_work);
    check(l.tick(s,"parent-A",j,t)==A::hash);
    check(l.can_submit(s,"parent-A",j));
    check(!l.can_submit(s,"parent-B",j));
    check(l.tick(s,"parent-B",k,t)==A::cancel_and_join);
    check(!l.can_submit(s,"parent-A",j));
    check(l.tick(s,"parent-B",k,t)==A::cancel_and_join);
    l.joined();
    check(l.tick(s,"parent-B",k,t)==A::hash);
    l.failed(t);
    check(!l.can_submit(s,"parent-B",k));
    check(l.tick(s,"parent-B",k,t)==A::cancel_and_join);
    l.joined();
    check(l.tick(s,"parent-B",k,t)==A::wait_retry);
    check(l.tick(s,"parent-B",k,t+1s)==A::hash);
    l.progress(k);
    s.connected=false;
    check(l.tick(s,"parent-B",k,t+2s)==A::cancel_and_join);
    l.joined();
    check(l.tick(s,"parent-B",k,t+2s)==A::idle);
    s.connected=true;
    check(l.tick(s,"parent-B",k,t+2s)==A::hash);
    s.evidence=Evidence::conflicting;
    check(!l.can_submit(s,"parent-B",k));
    check(l.tick(s,"parent-B",k,t+2s)==A::cancel_and_join);
    l.joined();
    s.evidence=Evidence::corroborated;
    s.initial_download=true;s.fresh_tip=false;s.recovery_permitted=true;
    check(l.tick(s,"parent-B",k,t+2s)==A::hash);
    s.recovery_permitted=false;
    check(!l.can_submit(s,"parent-B",k));
    check(l.tick(s,"parent-B",k,t+2s)==A::cancel_and_join);
    l.joined();
    s.initial_download=false;s.fresh_tip=true;
    // Fault series with no work: saturate backoff at 32 seconds.
    for(unsigned i=0;i<10;++i){
        l.failed(t);
        check(l.tick(s,"parent-B",k,t)==A::wait_retry);
    }
    check(l.tick(s,"parent-B",k,t+31s)==A::wait_retry);
    check(l.tick(s,"parent-B",k,t+32s)==A::hash);
    l.stop();
    check(!l.can_submit(s,"parent-B",k));
    check(l.tick(s,"parent-B",k,t+32s)==A::cancel_and_join);
    l.start();
    check(l.tick(s,"parent-B",k,t+32s)==A::cancel_and_join);
    l.stop();
    l.joined();
    check(l.tick(s,"parent-B",k,t+32s)==A::idle);
    std::cout<<n<<" lifecycle transition checks PASS\n";
}
