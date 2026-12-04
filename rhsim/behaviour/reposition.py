"""Repositioning of idle drivers (spec section 4.3).

choose(rng, loc, value, travel_min, home, region_of_zone) returns the new zone for each idle
driver. Candidates are restricted to the driver's home region (spec section 7 simplification).

  loc          : (n,) current zone of each idle driver
  value        : (Z,) visible expected earnings per zone
  travel_min   : (Z, Z) minutes between zones
  home         : (n,) home region of each driver
  region_of_zone : (Z,) region of each zone
"""

from __future__ import annotations

import numpy as np


def _candidate_mask(home, region_of_zone):
    return np.asarray(region_of_zone)[None, :] == np.asarray(home)[:, None]


class Stay:
    """Drivers never move."""

    def choose(self, rng, loc, value, travel_min, home, region_of_zone):
        return np.asarray(loc).copy()


class LogitReposition:
    """Choose a zone with probability proportional to exp(beta_r * (value_z - cost * travel)).

    Sampling uses the Gumbel-max trick, so the choice is a softmax over candidates.
    Surge chasing (Lu et al., 2018) is captured by ``value`` being the surge-sensitive earnings.
    """

    def __init__(self, beta_r: float = 0.5, travel_cost_per_min: float = 0.25):
        self.beta_r = float(beta_r)
        self.travel_cost_per_min = float(travel_cost_per_min)

    def choose(self, rng, loc, value, travel_min, home, region_of_zone):
        loc = np.asarray(loc, int)
        util = self.beta_r * (np.asarray(value, float)[None, :]
                              - self.travel_cost_per_min * np.asarray(travel_min, float)[loc, :])
        mask = _candidate_mask(home, region_of_zone)
        util = np.where(mask, util, -np.inf)
        gumbel = -np.log(-np.log(rng.random(util.shape)))
        return np.argmax(util + gumbel, axis=1)


class FollowRecommendation:
    """The platform recommends the best zone in the home region; the driver complies with prob c.

    Recommendation = argmax over candidates of (value_z - cost * travel). A non-complying
    driver stays where they are.
    """

    def __init__(self, c: float = 0.5, travel_cost_per_min: float = 0.25):
        self.c = float(c)
        self.travel_cost_per_min = float(travel_cost_per_min)

    def choose(self, rng, loc, value, travel_min, home, region_of_zone):
        loc = np.asarray(loc, int)
        score = (np.asarray(value, float)[None, :]
                 - self.travel_cost_per_min * np.asarray(travel_min, float)[loc, :])
        mask = _candidate_mask(home, region_of_zone)
        rec = np.argmax(np.where(mask, score, -np.inf), axis=1)
        comply = rng.random(loc.shape) < self.c
        return np.where(comply, rec, loc)
