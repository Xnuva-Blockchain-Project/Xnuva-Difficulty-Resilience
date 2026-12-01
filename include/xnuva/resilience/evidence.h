// SPDX-License-Identifier: MIT
#pragma once
#include <xnuva/resilience/controller.h>
#include <chrono>
#include <string>
#include <vector>
#include <set>
#include <map>

namespace xnuva::resilience {
// Facts must come from authoritative local validation and the coin adapter.
// Group diversity is a local safety signal, not proof of independent ownership.
using EvidenceClock = std::chrono::steady_clock;
struct Parent {
    std::string hash;
    std::string work;
    bool operator==(const Parent& p) const { return hash==p.hash && work==p.work; }
    bool valid() const { return !hash.empty() && !work.empty(); }
};
enum class Relation { exact_parent, verified_conflict, unverified };
struct Observation {
    std::string source;
    std::string group;
    Parent parent;
    Relation relation{Relation::unverified};
    EvidenceClock::time_point observed{};
    bool connected{false};
};
inline Evidence assess(const Parent& current,
                       const std::vector<Observation>& observations,
                       EvidenceClock::time_point now,
                       EvidenceClock::duration lifetime) {
    if(!current.valid() || lifetime<=EvidenceClock::duration::zero())
        return Evidence::unknown;
    // Require one current observation per source. Conflicting verified chain
    // state must also be reflected in the authoritative node snapshot, even
    // when the reporting peer disconnects or its observation expires.
    std::map<std::string,const Observation*> latest;
    std::set<std::string> ambiguous;
    for(const auto& o: observations) {
        if(o.source.empty() || o.observed>now) continue;
        auto it=latest.find(o.source);
        if(it==latest.end() || it->second->observed<o.observed) {
            latest[o.source]=&o;
            ambiguous.erase(o.source);
        } else if(it->second->observed==o.observed) {
            const auto& old=*it->second;
            if(old.group!=o.group || !(old.parent==o.parent) ||
               old.relation!=o.relation || old.connected!=o.connected)
                ambiguous.insert(o.source);
        }
    }
    std::set<std::string> groups;
    for(const auto& entry:latest) {
        const auto& o=*entry.second;
        if(now-o.observed>=lifetime) continue;
        if(ambiguous.count(entry.first)) return Evidence::conflicting;
        if(!o.connected) continue;
        if(o.relation==Relation::verified_conflict) return Evidence::conflicting;
        if(!o.group.empty() && o.relation==Relation::exact_parent && o.parent==current)
            groups.insert(o.group);
    }
    return groups.size()>=2 ? Evidence::corroborated : Evidence::unknown;
}

// Coin-owned permission. This value object cannot issue authorization.
// Deadline is a local monotonic deadline, never a consensus timestamp.
// Adapter must invalidate on parent change and restart, and must not renew
// an expired permission implicitly.
struct RecoveryPermission {
    Parent parent;
    EvidenceClock::time_point issued{};
    EvidenceClock::time_point expires{};
    bool authorized{false};
    bool valid_for(const Parent& current,EvidenceClock::time_point now) const {
        return authorized && current.valid() && parent==current &&
            issued<=now && now<expires && issued<expires;
    }
};
} // namespace xnuva::resilience
