// SPDX-License-Identifier: MIT
#pragma once
#include <atomic>
#include <functional>
#include <stdexcept>
#include <stop_token>
#include <thread>
#include <utility>

namespace xnuva::resilience {

// Experimental local worker ownership primitive. All owner calls are serialized.
// Task must cooperate with stop_token and must not call owner methods.
// No detached threads, consensus authority or block-submission privileges.
class Worker {
public:
    enum class State { idle, running, completed, failed, cancelled };
    using Task = std::function<void(std::stop_token)>;
private:
    std::atomic<State> state_{State::idle};
    std::jthread thread_;
public:
    Worker() = default;
    Worker(const Worker&) = delete;
    Worker& operator=(const Worker&) = delete;
    ~Worker() { cancel_and_join(); }

    State state() const noexcept { return state_.load(); }
    bool owns_thread() const noexcept { return thread_.joinable(); }

    void start(Task task) {
        if(thread_.joinable() || !task) throw std::logic_error("worker not ready");
        state_.store(State::running);
        try {
            thread_ = std::jthread([this, task=std::move(task)](std::stop_token stop) {
                try {
                    task(stop);
                    state_.store(stop.stop_requested()?State::cancelled:State::completed);
                } catch (...) {
                    state_.store(State::failed);
                }
            });
        } catch (...) {
            state_.store(State::failed);
            throw;
        }
    }
    void cancel_and_join() {
        if(thread_.joinable()) {
            thread_.request_stop();
            thread_.join();
        }
    }
};
}
