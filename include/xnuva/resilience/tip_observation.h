// SPDX-License-Identifier: MIT
#pragma once
#include <cmath>
#include <cstdint>
#include <optional>

namespace xnuva::resilience {
// Passive telemetry from consecutive validated tip notifications.
// Caller serializes calls. No consensus or mining-control outputs.
struct TipSample {
    std::int64_t elapsed_ms;
    std::uint64_t blocks;
    double work;
};
class TipObservation {
    static constexpr std::int64_t min_interval_ms = 60000;
    static constexpr std::int64_t max_gap_ms = 3600000;
    std::optional<std::int64_t> m_start;
    std::int64_t m_last{0};
    std::uint64_t m_count{0};
    double m_work{0};
    bool m_discontinuous{true};
    void begin(std::int64_t now) noexcept {
        m_start=now;
        m_last=now;
        m_count=0;
        m_work=0;
    }
public:
    bool discontinuous() const noexcept { return m_discontinuous; }
    void reset() noexcept {
        m_discontinuous=true;
        m_start.reset();
        m_last=0;
        m_count=0;
        m_work=0;
    }
    std::optional<TipSample> observe(std::int64_t now, bool eligible,
                                    bool extends_previous, double work) noexcept {
        if (!eligible || now<0) {
            reset();
            return std::nullopt;
        }
        if (!m_start || !extends_previous || now<m_last ||
            now-m_last>max_gap_ms || !std::isfinite(work) || work<=0 ||
            m_count>=1000000 || !std::isfinite(m_work+work)) {
            m_discontinuous=true;
            begin(now);
            return std::nullopt;
        }
        m_discontinuous=false;
        m_last=now;
        ++m_count;
        m_work+=work;
        if (now-*m_start<min_interval_ms) return std::nullopt;
        const TipSample result{now-*m_start,m_count,m_work};
        begin(now);
        return result;
    }
};
}
