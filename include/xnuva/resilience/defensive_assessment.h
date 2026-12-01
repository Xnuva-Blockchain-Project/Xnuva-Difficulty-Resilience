// SPDX-License-Identifier: MIT
#pragma once
#include <xnuva/resilience/controller.h>
#include <xnuva/resilience/network_policy.h>

namespace xnuva::resilience {

// RC10: independent advisory signals, never mining authorizations.
// Adapter must discard observations on reorg/session changes or expiry.
// The Python RC09 research detector is not yet a production signal provider.
enum class PowerSignal {
    unavailable, warmup, normal, surge_unresolved, sustained_increase,
    power_collapse, low_power, sustained_decrease
};
enum class Advisory {
    unavailable, ordinary, monitor_surge, adapt_profile, investigate_liveness
};
struct DefensiveInput {
    Intent intent{Intent::stopped};
    Snapshot mining{};
    NetworkPolicyInput network{};
    PowerSignal power{PowerSignal::unavailable};
    bool power_evidence_current{false};
};
struct DefensiveAssessment {
    Decision mining;
    bool request_peer_discovery;
    Advisory advisory;
    // No circuit-breaker execution or block-admission interface.
};
constexpr Advisory power_advisory(PowerSignal signal, bool current) noexcept {
    if(!current) return Advisory::unavailable;
    switch(signal) {
    case PowerSignal::normal: return Advisory::ordinary;
    case PowerSignal::surge_unresolved: return Advisory::monitor_surge;
    case PowerSignal::sustained_increase:
    case PowerSignal::sustained_decrease: return Advisory::adapt_profile;
    case PowerSignal::power_collapse:
    case PowerSignal::low_power: return Advisory::investigate_liveness;
    default: return Advisory::unavailable;
    }
}
constexpr DefensiveAssessment assess_defences(const DefensiveInput& input) noexcept {
    return {decide(input.intent,input.mining),
            request_extra_outbound(input.network),
            power_advisory(input.power,input.power_evidence_current)};
}
}
