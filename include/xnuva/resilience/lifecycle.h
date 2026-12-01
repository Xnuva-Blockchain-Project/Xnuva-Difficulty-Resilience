// SPDX-License-Identifier: MIT
#pragma once
#include <xnuva/resilience/controller.h>
#include <algorithm>
#include <chrono>
#include <optional>
#include <string>
#include <utility>

namespace xnuva::resilience {
// Serialized local supervisor. Worker ownership, cancellation and join remain
// adapter responsibilities. No block creation, target, clock or chain authority.
class Lifecycle {
public:
    using Clock = std::chrono::steady_clock;
    using Time = Clock::time_point;
    enum class Action { idle, cancel_and_join, wait_retry, request_work, hash };
    struct Job {
        std::string parent;
        std::string id;
        bool operator==(const Job& other) const {
            return parent == other.parent && id == other.id;
        }
    };
private:
    Intent intent_{Intent::stopped};
    std::optional<Job> active_;
    bool cancelling_{false};
    unsigned failures_{0};
    Time retry_{Time::min()};
public:
    void start() noexcept { intent_=Intent::mine; }
    void stop() noexcept { intent_=Intent::stopped; if(active_) cancelling_=true; }
    void joined() noexcept { active_.reset(); cancelling_=false; }
    // Call once for each failed attempt, after cancelling any active worker.
    // Late or duplicate failure notifications must be filtered by the adapter.
    void failed(Time now) noexcept {
        failures_=std::min(failures_+1,6u);
        retry_=now+std::chrono::seconds(1u<<(failures_-1));
        if(active_) cancelling_=true;
    }
    // Reset backoff only on observed useful progress from current work.
    void progress(const Job& job) noexcept {
        if(intent_==Intent::mine && !cancelling_ && active_ && *active_==job) {
            failures_=0; retry_=Time::min();
        }
    }
    Action tick(Snapshot s,const std::string& parent,
                const std::optional<Job>& offered,Time now) {
        s.template_matches_current_parent=offered && !parent.empty() &&
            offered->parent==parent && !offered->id.empty();
        const auto d=decide(intent_,s);
        if(active_ && (cancelling_ || !may_hash(d) || !offered ||
                       !(*active_==*offered))) {
            cancelling_=true;
            return Action::cancel_and_join;
        }
        if(cancelling_) return Action::cancel_and_join;
        if(d!=Decision::refresh_work && !may_hash(d)) return Action::idle;
        if(now<retry_) return Action::wait_retry;
        if(d==Decision::refresh_work) return Action::request_work;
        if(!active_) active_=offered;
        return Action::hash;
    }
    // Fresh snapshot is mandatory; adapter must serialize and revalidate
    // immediately at actual submission using the coin's authoritative rules.
    bool can_submit(Snapshot s,const std::string& parent,const Job& job) const {
        s.template_matches_current_parent=!parent.empty() && job.parent==parent &&
            !job.id.empty();
        return !cancelling_ && active_ && *active_==job &&
            may_hash(decide(intent_,s));
    }
};
}
