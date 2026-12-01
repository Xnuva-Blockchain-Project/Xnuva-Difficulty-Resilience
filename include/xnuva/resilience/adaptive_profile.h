// SPDX-License-Identifier: MIT
#pragma once
#include <xnuva/resilience/tip_observation.h>
#include <array>
#include <cmath>
#include <cstddef>
#include <cstdint>

namespace xnuva::resilience {
// Descriptive rate bands only. Variable notification windows are not
// RC17 likelihood-ratio exposure; never infer miner intent or permission.
enum class ProfileDirection { warming, normal, rising, falling };
struct ProfileAssessment {
    ProfileDirection direction{ProfileDirection::warming};
    unsigned tier{0};
    double ratio{0};
    bool rebased{false};
};
class AdaptiveProfile {
    struct Aggregate {
        double work{0};
        double ms{0};
        std::uint64_t blocks{0};
        void add(const TipSample& s) noexcept {
            work+=s.work; ms+=static_cast<double>(s.elapsed_ms); blocks+=s.blocks;
        }
    };
    std::array<TipSample,8> m_history{};
    std::size_t m_count{0},m_next{0};
    ProfileDirection m_trend{ProfileDirection::normal};
    unsigned m_streak{0};
    Aggregate m_candidate{};
    void append(const TipSample& s) noexcept {
        m_history[m_next]=s;
        m_next=(m_next+1)%m_history.size();
        if(m_count<m_history.size()) ++m_count;
    }
    void clear_trend() noexcept {
        m_streak=0; m_candidate={}; m_trend=ProfileDirection::normal;
    }
public:
    void reset() noexcept {
        m_count=0; m_next=0; clear_trend();
    }
    ProfileAssessment observe(const TipSample& s) noexcept {
        if(s.elapsed_ms<60000 || s.elapsed_ms>3600000 ||
           s.blocks==0 || s.blocks>1000000 ||
           !std::isfinite(s.work) || s.work<=0 || s.work>1e90) {
            reset(); return {};
        }
        Aggregate base{};
        for(std::size_t i=0;i<m_count;++i) base.add(m_history[i]);
        if(m_count<4 || base.blocks<16 || base.ms<1800000) {
            append(s); return {};
        }
        const double ratio=(s.work/static_cast<double>(s.elapsed_ms))/(base.work/base.ms);
        if(!std::isfinite(ratio) || ratio<=0) { reset(); return {}; }
        const bool up=ratio>=2, down=ratio<=0.5;
        if(!up && !down) {
            clear_trend(); append(s);
            return {ProfileDirection::normal,0,ratio,false};
        }
        const auto dir=up?ProfileDirection::rising:ProfileDirection::falling;
        const double severity=up?ratio:1.0/ratio;
        const unsigned tier=severity>=8?3:severity>=4?2:1;
        if(m_trend!=dir) clear_trend();
        m_trend=dir;
        ++m_streak;
        m_candidate.add(s);
        if(m_streak>=6 && m_candidate.blocks>=16 && m_candidate.ms>=1800000) {
            // Start learning the new regime; no fabricated historical samples.
            reset(); append(s);
            return {dir,tier,ratio,true};
        }
        return {dir,tier,ratio,false};
    }
};
}
