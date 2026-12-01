// SPDX-License-Identifier: MIT
#include <xnuva/resilience/worker.h>
#include <xnuva/resilience/lifecycle.h>
#include <chrono>
#include <cstdlib>
#include <iostream>
#include <stdexcept>
#include <thread>

using namespace xnuva::resilience;
using namespace std::chrono_literals;

int main() {
    unsigned checks=0;
    auto check=[&](bool ok) {
        ++checks;
        if(!ok){std::cerr<<"worker check "<<checks<<" failed\n";std::exit(EXIT_FAILURE);}
    };
    auto wait=[&](auto predicate) {
        auto until=std::chrono::steady_clock::now()+5s;
        while(!predicate() && std::chrono::steady_clock::now()<until)
            std::this_thread::sleep_for(1ms);
        check(predicate());
    };
    Worker w;
    std::atomic<unsigned> entered{0}, exited{0};
    auto cooperative=[&](std::stop_token stop) {
        ++entered;
        while(!stop.stop_requested()) std::this_thread::sleep_for(1ms);
        ++exited;
    };
    for(unsigned i=1;i<=64;++i){
        w.start(cooperative);
        wait([&]{return entered.load()==i;});
        bool refused=false;
        try { w.start(cooperative); } catch(const std::logic_error&) { refused=true; }
        check(refused);
        w.cancel_and_join();
        check(!w.owns_thread() && w.state()==Worker::State::cancelled && exited.load()==i);
    }
    w.start([](std::stop_token){throw std::runtime_error("injected worker fault");});
    wait([&]{return w.state()==Worker::State::failed;});
    w.cancel_and_join();
    check(w.state()==Worker::State::failed);
    w.start([](std::stop_token){});
    wait([&]{return w.state()==Worker::State::completed;});
    w.cancel_and_join();

    // Exercise the actual thread owner with the serialized local policy.
    Lifecycle l;
    Lifecycle::Time t{};
    Lifecycle::Job a{"A","first"}, b{"B","second"};
    Snapshot s{true,false,true,true,true,false,true,Evidence::corroborated,false,true};
    l.start();
    check(l.tick(s,"A",a,t)==Lifecycle::Action::hash);
    w.start(cooperative);
    wait([&]{return entered.load()==65;});
    check(l.tick(s,"B",b,t)==Lifecycle::Action::cancel_and_join);
    check(!l.can_submit(s,"A",a));
    w.cancel_and_join(); l.joined();
    check(exited.load()==65);
    check(l.tick(s,"B",b,t)==Lifecycle::Action::hash);
    w.start(cooperative);
    wait([&]{return entered.load()==66;});
    l.stop();
    check(!l.can_submit(s,"B",b));
    check(l.tick(s,"B",b,t)==Lifecycle::Action::cancel_and_join);
    w.cancel_and_join(); l.joined();
    check(exited.load()==66 && l.tick(s,"B",b,t)==Lifecycle::Action::idle);
    std::cout<<checks<<" actual cooperative worker and policy checks PASS\n";
}
