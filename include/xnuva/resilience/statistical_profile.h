// SPDX-License-Identifier: MIT
#pragma once
#include <array>
#include <cmath>
#include <cstddef>
#include <cstdint>

namespace xnuva::resilience {
// RC17-inspired advisory scan with an estimated baseline and conservative
// exposure bound. Not a calibrated confidence guarantee or mining permission.
struct StatisticalSample {
    double seconds;
    unsigned blocks;
    double work;
    double minimum_proof_work;
};
enum class StatisticalSignal { warming, ordinary, deviation, coverage_gap };
class StatisticalProfile {
    std::array<StatisticalSample,30> m_windows{};
    std::size_t m_count{0},m_next{0};
    double m_time{0},m_work{0},m_reference{0},m_age{0};
    unsigned m_blocks{0};
public:
    void reset() noexcept {
        m_count=m_next=0; m_time=m_work=m_reference=m_age=0; m_blocks=0;
    }
    StatisticalSignal observe(const StatisticalSample& s) noexcept {
        if(!std::isfinite(s.seconds) || s.seconds<5 || s.seconds>20 ||
           s.blocks>64 || !std::isfinite(s.work) || s.work<0 ||
           s.work>1e90 || (s.blocks==0)!=(s.work==0) ||
           !std::isfinite(s.minimum_proof_work) || s.minimum_proof_work<1 ||
           s.minimum_proof_work>1e90) {
            reset(); return StatisticalSignal::coverage_gap;
        }
        if(m_reference==0) {
            m_time+=s.seconds; m_work+=s.work; m_blocks+=s.blocks;
            if(m_time>=3600 && m_blocks>=16) m_reference=m_work/m_time;
            else if(m_time>=21600) reset();
            return StatisticalSignal::warming;
        }
        m_age+=s.seconds;
        if(m_age>21600) { reset(); return StatisticalSignal::warming; }
        m_windows[m_next]=s;
        m_next=(m_next+1)%m_windows.size();
        if(m_count<m_windows.size()) ++m_count;
        // Finite scan: at most 4320 endpoints in six hours (5s minimum).
        // Nominal ideal-known-reference threshold only; this reference
        // is estimated and real block receipt times are imperfect.
        const double threshold=std::log(4320.0*16/0.01);
        for(std::size_t length:{1u,3u,6u,30u}) {
            if(m_count<length) continue;
            double exposure=0;
            unsigned n=0;
            for(std::size_t i=0;i<length;++i) {
                const auto& v=m_windows[(m_next+m_windows.size()-1-i)%m_windows.size()];
                n+=v.blocks;
                exposure+=m_reference*v.seconds/v.minimum_proof_work;
            }
            for(double multiplier:{2.,8.,64.,65536.}) {
                if(n*std::log(multiplier)-(multiplier-1)*exposure>=threshold)
                    return StatisticalSignal::deviation;
            }
        }
        return StatisticalSignal::ordinary;
    }
};
}
