"""Shift membership and zero-mass handling used by the FSM."""
import numpy as np

from rhsim.fsm import shift_membership, DEFAULT_SHIFTS


def test_shift_membership_wraps_midnight():
    I, hours = shift_membership(DEFAULT_SHIFTS, 24)
    assert np.allclose(hours, 8.0)
    assert I[2, 22] and I[2, 23] and I[2, 0] and I[2, 5] and not I[2, 6]
    assert I.sum(axis=0).max() == 1          # shifts are disjoint
    assert np.all(I.sum(axis=0) == 1)        # and cover the day
