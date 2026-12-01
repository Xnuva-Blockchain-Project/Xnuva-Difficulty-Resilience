// SPDX-License-Identifier: MIT
#pragma once
#include <cstdint>

namespace xnuva::resilience {

// Local policy only. All facts must be obtained by the coin adapter from
// authoritative node state. Never substitute peer count for corroboration.
// This module neither creates nor validates blocks or chooses a chain.
enum class Intent { stopped, mine };
enum class Evidence { unknown, conflicting, corroborated };
enum class Decision {
    stopped, paused_network, paused_validation, paused_chain,
    paused_evidence, paused_recovery_policy, refresh_work,
    mine_normal, mine_recovery
};

struct Snapshot {
    bool connected{false};
    bool loading{true};
    bool chain_identity_valid{false};
    bool scripts_valid{false};
    bool active_tip_is_best_header{false};
    bool initial_download{true};
    bool fresh_tip{false};
    // Corroboration refers to the current exact parent and chainwork.
    Evidence evidence{Evidence::unknown};
    // Coin-owned, bounded and explicitly qualified recovery permission.
    // Must be false for an expired permission or changed parent.
    bool recovery_permitted{false};
    bool template_matches_current_parent{false};
};

constexpr Decision decide(Intent intent, const Snapshot& s) noexcept
{
    if (intent != Intent::mine) return Decision::stopped;
    if (!s.connected) return Decision::paused_network;
    if (s.loading || !s.scripts_valid) return Decision::paused_validation;
    if (!s.chain_identity_valid || !s.active_tip_is_best_header ||
        s.evidence == Evidence::conflicting) return Decision::paused_chain;
    const bool normal = !s.initial_download && s.fresh_tip;
    if (!normal) {
        if (s.evidence != Evidence::corroborated) return Decision::paused_evidence;
        if (!s.recovery_permitted) return Decision::paused_recovery_policy;
    }
    if (!s.template_matches_current_parent) return Decision::refresh_work;
    return normal ? Decision::mine_normal : Decision::mine_recovery;
}

// A decision is only local permission to attempt work. A fresh snapshot
// and normal coin consensus checks remain mandatory before submission.
constexpr bool may_hash(Decision d) noexcept
{
    return d == Decision::mine_normal || d == Decision::mine_recovery;
}

} // namespace xnuva::resilience
