// SPDX-License-Identifier: MIT
// Copyright (c) 2009-2010 Satoshi Nakamoto
// Copyright (c) 2009-present The Bitcoin Core developers
// Adapted decision predicates from Aurzola's inherited Bitcoin Core
// net_processing.cpp at c3188c212d59bc2c02d021ee39f39773b6f899a1,
// TipMayBeStale and CheckForStaleTipAndEvictPeers.
// MIT licence; see LICENSE. Original scheduling, peer ownership and
// side effects remain in the coin node.
#pragma once
#include <cstdint>

namespace xnuva::resilience {
struct NetworkPolicyInput {
    bool loading{true};
    bool network_active{false};
    bool automatic_outbound{false};
    bool blocks_in_flight{true};
    bool have_tip_update{false};
    // Local elapsed time since active tip update, NOT header timestamp age.
    std::int64_t elapsed_seconds{0};
    std::int64_t target_spacing_seconds{0};
};
constexpr bool tip_may_be_stale(const NetworkPolicyInput& s) noexcept {
    // Strictly greater than three spacings, as in inherited Core.
    // Division avoids signed overflow for unusual adapter inputs.
    return s.have_tip_update && !s.blocks_in_flight &&
        s.elapsed_seconds >= 0 && s.target_spacing_seconds > 0 &&
        (s.elapsed_seconds / s.target_spacing_seconds > 3 ||
         (s.elapsed_seconds / s.target_spacing_seconds == 3 &&
          s.elapsed_seconds % s.target_spacing_seconds != 0));
}
constexpr bool request_extra_outbound(const NetworkPolicyInput& s) noexcept {
    return !s.loading && s.network_active && s.automatic_outbound &&
        tip_may_be_stale(s);
}
// This request is advisory at the existing peer scheduler's check.
// It does not open a socket, evict a peer, permit mining or change IBD.
}
