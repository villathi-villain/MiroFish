"""
Weighted population sampler.

Given a loaded ``SGSociety``, produces N ``SGOasisAgentProfile`` instances
whose cohort distribution matches the declared ``cohort.weight`` values
(normalised over the defined cohorts).

This is the simpler of two intended samplers. A future iterative
proportional fitting (IPF) sampler will reconcile the joint distribution
against published marginals (CMIO ethnicity, HDB share, age cohorts) — that
is deferred to a later deliverable (see sources.md). The current weighted
multinomial sampler is sufficient for the static foundation.
"""

from __future__ import annotations

import random
from typing import Iterable, Optional

from .loader import SGSociety
from .persona_adapter import SGOasisAgentProfile, cohort_to_persona


def sample_population(
    society: SGSociety,
    n: int,
    *,
    seed: Optional[int] = None,
    starting_user_id: int = 1,
) -> list[SGOasisAgentProfile]:
    """Sample N agents from the SG cohort population.

    Args:
        society: validated SGSociety.
        n: number of agents to produce.
        seed: optional RNG seed for reproducible sampling.
        starting_user_id: integer to start user_id sequence from.

    Returns:
        list of SGOasisAgentProfile, length n.
    """
    if n <= 0:
        return []

    rng = random.Random(seed)

    normalised = society.cohort_weights_normalised()
    cohort_ids = list(normalised.keys())
    weights = [normalised[cid] for cid in cohort_ids]

    profiles: list[SGOasisAgentProfile] = []
    current_id = starting_user_id
    for _ in range(n):
        chosen_id = rng.choices(cohort_ids, weights=weights, k=1)[0]
        cohort = society.cohort_by_id(chosen_id)
        profile = cohort_to_persona(cohort, society, user_id=current_id, rng=rng)
        profiles.append(profile)
        current_id += 1

    return profiles


def sample_by_cohort_counts(
    society: SGSociety,
    counts: dict[str, int],
    *,
    seed: Optional[int] = None,
    starting_user_id: int = 1,
) -> list[SGOasisAgentProfile]:
    """Deterministic sampler producing exactly ``counts[cohort_id]`` agents
    per cohort. Useful for what-if scenarios where the operator wants to
    pin segment counts rather than let the multinomial drift.
    """
    rng = random.Random(seed)
    profiles: list[SGOasisAgentProfile] = []
    current_id = starting_user_id
    for cohort_id, count in counts.items():
        cohort = society.cohort_by_id(cohort_id)
        for _ in range(count):
            profile = cohort_to_persona(cohort, society, user_id=current_id, rng=rng)
            profiles.append(profile)
            current_id += 1
    return profiles


def cohort_summary(profiles: Iterable[SGOasisAgentProfile]) -> dict[str, int]:
    """Return a histogram of cohort_id -> count over the given profiles."""
    out: dict[str, int] = {}
    for p in profiles:
        if p.sg_attributes is None:
            continue
        out[p.sg_attributes.cohort_id] = out.get(p.sg_attributes.cohort_id, 0) + 1
    return out


__all__ = ["sample_population", "sample_by_cohort_counts", "cohort_summary"]
