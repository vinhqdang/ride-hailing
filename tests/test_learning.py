"""Learning rules: probabilities, updates and the Blum-Mansour stationary distribution."""
import numpy as np

from rhsim.behaviour.learning import (EXP3, AdaptiveTarget, FictitiousPlay, Hedge, Inertia,
                                      NoSwapHedge, stationary_distribution)


def test_stationary_distribution_small_matrix():
    Q = np.array([[0.5, 0.5, 0.0],
                  [0.2, 0.3, 0.5],
                  [0.0, 0.6, 0.4]])
    p = stationary_distribution(Q)
    assert np.isclose(p.sum(), 1.0)
    assert np.allclose(p @ Q, p, atol=1e-12)
    # independent check: power iteration converges to the same law
    v = np.full(3, 1 / 3)
    for _ in range(2000):
        v = v @ Q
    assert np.allclose(v, p, atol=1e-9)


def test_no_swap_hedge_plays_stationary_law_of_its_copies():
    rng = np.random.default_rng(0)
    nh = NoSwapHedge(4, eta=0.3)
    for _ in range(50):
        pv = rng.uniform(-1, 1, 4)
        nh.update(payoff_vector=pv)
    Q = nh.transition()
    assert np.allclose(Q.sum(axis=1), 1.0)
    p = nh.probs()
    assert np.allclose(p @ Q, p, atol=1e-10)


def test_hedge_moves_mass_to_better_action():
    h = Hedge(3, eta=1.0, payoff_scale=1.0)
    p0 = h.probs().copy()
    for _ in range(20):
        h.update(payoff_vector=np.array([1.0, 0.0, -1.0]))
    p = h.probs()
    assert np.isclose(p.sum(), 1.0)
    assert np.allclose(p0, 1 / 3)
    assert p[0] > p[1] > p[2]


def test_exp3_exploration_floor_and_bandit_update():
    e = EXP3(4, eta=0.025, gamma=0.1, payoff_scale=1.0)
    assert np.all(e.probs() >= 0.1 / 4 - 1e-12)
    e.update(own_action=2, own_payoff=1.0)
    assert e.probs()[2] > 0.25
    assert not e.full_info


def test_fictitious_play_best_response_to_average():
    fp = FictitiousPlay(3)
    assert np.allclose(fp.probs(), 1 / 3)
    fp.update(payoff_vector=np.array([0.0, 2.0, 1.0]))
    fp.update(payoff_vector=np.array([0.0, 0.0, 3.0]))
    assert np.allclose(fp.probs(), [0.0, 0.0, 1.0])


def test_inertia_mixes_previous_action():
    base = Hedge(3, eta=0.0)
    ine = Inertia(base, iota=0.5)
    ine.update(payoff_vector=np.zeros(3), own_action=1, own_payoff=0.0)
    p = ine.probs()
    assert np.isclose(p[1], 0.5 + 0.5 / 3)
    assert np.isclose(p.sum(), 1.0)
    assert ine.full_info


def test_adaptive_target_tracks_pay():
    t = AdaptiveTarget(alpha=0.5, init=[10.0, 20.0])
    t.update([0.0, 40.0])
    assert np.allclose(t.value, [5.0, 30.0])
