"""Helpers for the learning-drivers study (E1, E2): swap regret, half-life, start states, feedback schedules."""
import numpy as np
import pytest

from rhsim.behaviour.learning import (EXP3, FictitiousPlay, Hedge, Inertia, NoSwapHedge,
                                      set_initial_distribution)
from rhsim.metrics import average_regret, cell_distance, half_life, swap_regret
from rhsim.platform import Policy, RecordedSchedule, StateFeedbackSchedule


def test_swap_regret_hand_example_single_day():
    # one day, the learner plays action 0 but action 1 would have paid 1 more:
    # swap 0 -> 1 gains 1, external regret is also 1, and action 1 never gets played.
    U = np.array([[0.0, 1.0]])
    P = np.array([[1.0, 0.0]])
    assert swap_regret(U, P) == pytest.approx(1.0)
    assert average_regret(U, P) == pytest.approx(1.0)


def test_swap_regret_hand_example_two_days_with_decomposition():
    # Day 1: plays a=0 (p=1). Day 2: plays a=1 (p=1). U_1 = (0, 2), U_2 = (3, 0).
    # Action 0 played on day 1: gain of b=1 is U_1(1)-U_1(0) = 2.
    # Action 1 played on day 2: gain of b=0 is U_2(0)-U_2(1) = 3.
    # Swap regret (sum over a of the best swap) = (2 + 3) / T = 2.5.
    U = np.array([[0.0, 2.0], [3.0, 0.0]])
    P = np.array([[1.0, 0.0], [0.0, 1.0]])
    assert swap_regret(U, P) == pytest.approx(2.5)


def test_swap_regret_zero_for_best_responding_learner():
    # always playing the better action has no swap regret
    U = np.array([[1.0, 0.0], [2.0, 1.0], [0.5, 0.2]])
    P = np.tile([1.0, 0.0], (3, 1))
    assert swap_regret(U, P) == pytest.approx(0.0)


def test_swap_regret_dominates_external_regret_on_mixed_play():
    rng = np.random.default_rng(3)
    U = rng.uniform(-1, 1, size=(200, 4))
    P = rng.dirichlet(np.ones(4), size=200)
    assert swap_regret(U, P) >= average_regret(U, P) - 1e-12


def test_half_life_first_passage_and_never_reached():
    series = np.array([1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.5])
    # start 1.0, target 0.5: band |s - 0.5| <= 0.25 -> first at 0.7 (t = 3)
    assert half_life(series, start=1.0, target=0.5) == 3.0
    assert np.isinf(half_life(series, start=1.0, target=-5.0))
    assert half_life(series, start=0.5, target=0.5) == 0.0


def test_half_life_matches_exponential_decay():
    # x_t = target + d0 * 0.5**t has half-life exactly 1 step past t=0; first t>=1 inside band is t=1
    d0, target = 0.4, 0.2
    series = target + d0 * 0.5 ** np.arange(20)
    assert half_life(series, start=target + d0, target=target) == 1.0
    # with a slower decay 0.9**t the band |d| <= d0/2 is first met at t with 0.9**t <= 0.5
    series = target + d0 * 0.9 ** np.arange(200)
    assert half_life(series, start=target + d0, target=target) == np.ceil(np.log(0.5) / np.log(0.9))


def test_cell_distance_normalised():
    m = np.array([[1.0, 2.0], [3.0, 4.0]])
    assert cell_distance(m, m) == 0.0
    assert cell_distance(m + 1.0, m) == pytest.approx(4.0 / 10.0)


def test_set_initial_distribution_exact_for_hedge_and_no_swap():
    d = np.array([0.5, 0.25, 0.0, 0.25])
    for lr in (Hedge(4, eta=1.0), NoSwapHedge(4, eta=1.0)):
        set_initial_distribution(lr, d)
        p = lr.probs()
        assert np.allclose(p, d, atol=1e-12)


def test_set_initial_distribution_fictitious_play_uniform_on_support():
    d = np.array([0.5, 0.0, 0.5, 0.0])
    fp = set_initial_distribution(FictitiousPlay(4), d)
    assert np.allclose(fp.probs(), [0.5, 0.0, 0.5, 0.0])


def test_set_initial_distribution_exp3_removes_exploration_floor():
    gamma, A = 0.05, 4
    d = np.array([0.6, 0.2, 0.1, 0.1])  # all entries exceed gamma / A
    lr = set_initial_distribution(EXP3(A, eta=gamma / A, gamma=gamma), d)
    assert np.allclose(lr.probs(), d, atol=1e-9)


def test_set_initial_distribution_inertia_and_error():
    lr = Inertia(Hedge(3, eta=1.0), iota=0.5)
    set_initial_distribution(lr, np.array([1.0, 0.0, 0.0]))
    assert np.allclose(lr.probs(), [1.0, 0.0, 0.0])
    with pytest.raises(TypeError):
        set_initial_distribution(object(), np.ones(2) / 2)


def _policy(kappa):
    return Policy(price=np.ones((2, 3)), commission=kappa, bonus=np.zeros((2, 3)))


def test_state_feedback_switches_on_previous_day_active_share():
    attract, harvest = _policy(0.2), _policy(0.5)
    sched = StateFeedbackSchedule(attract, harvest, threshold=0.3)
    assert sched(0) is attract                     # day 0 attracts
    # state with active share 0.5 (off mass 0.5): above threshold, harvest next day
    x = np.array([[0.25, 0.25, 0.5], [0.0, 0.0, 0.0]])
    sched.observe(0, x)
    assert sched(1) is harvest
    # active share 0.1: back to attract
    sched.observe(1, np.array([[0.05, 0.05, 0.9]]))
    assert sched(2) is attract


def test_recorded_schedule_logs_commission_and_forwards_observe():
    class Dummy:
        def __init__(self):
            self.seen = []

        def __call__(self, day):
            return _policy(0.3)

        def observe(self, day, x):
            self.seen.append(day)

    base = Dummy()
    rec = RecordedSchedule(base)
    for d in range(3):
        rec(d)
        rec.observe(d, np.ones((1, 2)))
    assert rec.kappa == [0.3, 0.3, 0.3]
    assert base.seen == [0, 1, 2]


def test_run_repeated_calls_observe_each_day_and_feedback_switches_policy():
    from rhsim.city import synthetic_city
    from rhsim.dynamics import run_repeated
    from rhsim.fsm import FluidModel
    from rhsim.platform import flat

    city = synthetic_city(seed=0)
    model = FluidModel(city, K=24)
    attract = flat(model.R, model.K, 0.1)
    harvest = flat(model.R, model.K, 0.6)
    sched = RecordedSchedule(StateFeedbackSchedule(attract, harvest, threshold=-1.0))  # always harvest after day 0
    learners = [(Hedge(model.A, eta=0.5, payoff_scale=model.payoff_scale()), 1000.0)]
    hist, _ = run_repeated(model, sched, learners, T=6, mode="fsm", seed=0)
    assert len(sched.kappa) == 6
    assert sched.kappa[0] == pytest.approx(0.1)           # day 0 attracts
    assert all(k == pytest.approx(0.6) for k in sched.kappa[1:])  # threshold below any share: harvest
    assert hist["day"].tolist() == list(range(6))


def test_sinusoidal_commission_values_and_clipping():
    from rhsim.platform import SinusoidalCommission
    s = SinusoidalCommission(R=2, K=4, kappa_star=0.6, amplitude=0.3, period=4)
    assert s(0).commission == pytest.approx(0.6)
    assert s(1).commission == pytest.approx(0.9)          # sin(pi/2) = 1
    assert s(3).commission == pytest.approx(0.3)          # sin(3 pi / 2) = -1
    assert np.all(s(1).bonus == 0.0) and s(1).price.shape == (2, 4)
    clipped = SinusoidalCommission(R=1, K=1, kappa_star=0.8, amplitude=0.3, period=4)
    assert clipped(1).commission == pytest.approx(0.9)    # capped at the upper bound


def test_ramp_limited_caps_daily_change_and_reaches_target():
    from rhsim.platform import Policy, RampLimited
    targets = [0.1, 0.9, 0.9, 0.1, 0.1, 0.1]

    class Seq:
        def __call__(self, day):
            k = targets[day]
            return Policy(price=np.ones((1, 2)), commission=k, bonus=np.zeros((1, 2)))

    ramp = RampLimited(Seq(), max_step=0.2)
    played = [ramp(d).commission for d in range(len(targets))]
    assert played[0] == pytest.approx(0.1)                # no initial jump
    steps = np.abs(np.diff(played))
    assert np.all(steps <= 0.2 + 1e-12)
    assert played[1] == pytest.approx(0.3)                # moves 0.2 towards 0.9
    assert played[-1] == pytest.approx(0.1)
    # unlimited cap is a pass-through
    free = RampLimited(Seq(), max_step=np.inf)
    assert [free(d).commission for d in range(len(targets))] == targets


def test_ramp_limited_forwards_observe():
    from rhsim.platform import Policy, RampLimited, StateFeedbackSchedule
    att = Policy(price=np.ones((1, 2)), commission=0.1, bonus=np.zeros((1, 2)))
    har = Policy(price=np.ones((1, 2)), commission=0.9, bonus=np.zeros((1, 2)))
    inner = StateFeedbackSchedule(att, har, threshold=0.5)
    ramp = RampLimited(inner, max_step=0.05)
    ramp(0)
    ramp.observe(0, np.array([[0.1, 0.1, 0.8]]))          # active share 0.2 < 0.5 -> attract next day
    assert inner._harvest_next is False
