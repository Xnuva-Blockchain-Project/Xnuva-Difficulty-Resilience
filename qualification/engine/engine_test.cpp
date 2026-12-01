// SPDX-License-Identifier: MIT
#include <xnuva/mining/engine.h>
#include <xnuva/mining/header80.h>
#include <xnuva_randomx/engine.h>
#include <xnuva/resilience/controller.h>
#include <openssl/evp.h>
#include <atomic>
#include <chrono>
#include <iostream>
#include <span>
#include <stdexcept>
#include <thread>
using namespace xnuva::mining;
using namespace xnuva::resilience;
using namespace std::chrono_literals;
using xnuva::randomx_foundation::LightHasher;
void require(bool b) { if(!b) throw std::runtime_error("engine qualification failed"); }
template<class F> void wait(F f) {
    auto deadline=std::chrono::steady_clock::now()+30s;
    while(!f() && std::chrono::steady_clock::now()<deadline)
        std::this_thread::sleep_for(2ms);
    require(f());
}
struct Local final : Adapter {
    bool rx, stale_on_hit, fault;
    std::atomic<bool> connected{true}, conflict{false};
    std::atomic<unsigned> submitted{0};
    std::atomic<bool> proved{false};
    Header80 header{};
    Uint256LE target{};
    std::unique_ptr<LightHasher> light;
    Local(bool randomx,bool stale,bool fail):rx(randomx),stale_on_hit(stale),fault(fail) {
        target.fill(255); // synthetic local fixture, NOT a chain target
        if(rx) { std::array<std::byte,32> seed{}; light=std::make_unique<LightHasher>(seed); }
    }
    bool ready() const {
        Snapshot s{connected.load(),false,true,true,true,false,true,
            conflict.load()?Evidence::conflicting:Evidence::corroborated,false,true};
        return may_hash(decide(Intent::mine,s));
    }
    Uint256LE digest(std::uint32_t n) {
        auto h=WithNonce(header,n);
        if(rx) return light->Hash80ByteHeader(std::as_bytes(std::span{h}));
        Uint256LE out{};
        require(EVP_PBE_scrypt(reinterpret_cast<const char*>(h.data()),h.size(),
            h.data(),h.size(),1024,1,1,32*1024*1024,out.data(),out.size())==1);
        return out;
    }
    std::shared_ptr<const Work> acquire(std::optional<std::string> exhausted,std::stop_token stop) override {
        if(exhausted || stop.stop_requested() || !ready()) return {};
        auto w=std::make_shared<Work>();
        w->id="local-fixture"; w->algorithm=rx?"RandomX V2":"Scrypt";
        w->nonce_end=8; return w;
    }
    bool hash(const Work&,std::uint32_t n,unsigned,std::stop_token stop) override {
        if(stop.stop_requested()) return false;
        if(fault) throw std::runtime_error("injected failure");
        auto hit=MeetsTarget(digest(n),target);
        if(hit && stale_on_hit) conflict.store(true);
        return hit;
    }
    Submission submit(const Work&,std::uint32_t n,std::stop_token stop) override {
        if(stop.stop_requested() || !ready()) return Submission::stale;
        require(MeetsTarget(digest(n),target));
        proved.store(true); ++submitted;
        return Submission::accepted; // local fixture only
    }
};
struct Preparation final : Adapter {
    std::atomic<bool> entered{false}, exited{false};
    std::shared_ptr<const Work> acquire(std::optional<std::string>,std::stop_token stop) override {
        entered.store(true);
        while(!stop.stop_requested()) std::this_thread::sleep_for(1ms);
        exited.store(true); return {};
    }
    bool hash(const Work&,std::uint32_t,unsigned,std::stop_token) override { throw std::logic_error("unexpected hash"); }
    Submission submit(const Work&,std::uint32_t,std::stop_token) override { throw std::logic_error("unexpected submit"); }
};
int main() {
    Engine engine;
    for(bool rx:{false,true}) {
        for(bool stale:{false,true}) {
            auto a=std::make_shared<Local>(rx,stale,false);
            a->connected.store(false);
            engine.start(a,{2,2,5ms});
            wait([&]{return engine.status().state==State::waiting;});
            require(engine.status().hashes==0 && a->submitted==0);
            a->connected.store(true);
            wait([&]{auto s=engine.status();return s.accepted+s.stale==1;});
            engine.stop();
            require(engine.status().accepted==unsigned(!stale));
            require(engine.status().stale==unsigned(stale));
            require(a->submitted==unsigned(!stale) && a->proved==!stale);
        }
        std::cout<<(rx?"RandomX V2 light":"Scrypt")<<" local proof, reconnect and stale gate PASS\n";
    }
    auto fault=std::make_shared<Local>(false,false,true);
    engine.start(fault,{2,2,5ms});
    wait([&]{return engine.status().state==State::faulted;});
    engine.stop();
    require(fault->submitted==0);
    auto recovery=std::make_shared<Local>(false,false,false);
    engine.start(recovery,{2,2,5ms});
    wait([&]{return engine.status().accepted==1;});
    engine.stop();
    require(recovery->submitted==1);
    auto prep=std::make_shared<Preparation>();
    engine.start(prep,{2,2,5ms});
    wait([&]{return prep->entered.load();});
    auto start=std::chrono::steady_clock::now();
    engine.stop();
    require(prep->exited && std::chrono::steady_clock::now()-start<2s);
    std::cout<<"real engine fault/restart and cooperative preparation stop PASS\n";
}
