"""Smoke tests for the SG society model loader, schema validation, and
sampler. These tests must pass before this PR can land — they validate that
the YAML files load cleanly under the Pydantic schema and that cross-file
references resolve.

Run from backend/:
    python -m pytest sg_model/tests/ -q
or:
    python -m sg_model.tests.test_loader
"""

from __future__ import annotations

import sys
from pathlib import Path

# Allow running this file directly without pytest by ensuring backend/ is on
# sys.path so that ``from sg_model...`` resolves.
_BACKEND_DIR = Path(__file__).resolve().parents[2]
if str(_BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(_BACKEND_DIR))

from sg_model.loader import load_sg_society  # noqa: E402
from sg_model.persona_adapter import SGOasisAgentProfile, cohort_to_persona  # noqa: E402
from sg_model.sampler import (  # noqa: E402
    cohort_summary,
    sample_by_cohort_counts,
    sample_population,
)


def test_load_sg_society_validates() -> None:
    society = load_sg_society()
    assert society.regions, "regions list must not be empty"
    assert society.channels, "channels list must not be empty"
    assert society.cohorts, "cohorts list must not be empty"
    assert society.calendar_events, "calendar_events list must not be empty"
    assert society.product_brief.product.brand == "Kyte"


def test_cohort_weights_normalise() -> None:
    society = load_sg_society()
    weights = society.cohort_weights_normalised()
    assert abs(sum(weights.values()) - 1.0) < 1e-9


def test_cohort_to_persona_produces_sg_attributes() -> None:
    society = load_sg_society()
    cohort = society.cohorts[0]
    profile = cohort_to_persona(cohort, society, user_id=1)
    assert isinstance(profile, SGOasisAgentProfile)
    assert profile.sg_attributes is not None
    assert profile.sg_attributes.cohort_id == cohort.id
    assert profile.country == "Singapore"
    # OASIS-required fields are populated.
    assert profile.bio
    assert profile.persona
    assert profile.user_name


def test_sample_population_is_deterministic_under_seed() -> None:
    society = load_sg_society()
    a = sample_population(society, n=50, seed=42)
    b = sample_population(society, n=50, seed=42)
    assert cohort_summary(a) == cohort_summary(b)


def test_sample_by_cohort_counts_exact() -> None:
    society = load_sg_society()
    chosen = society.cohorts[0].id
    profiles = sample_by_cohort_counts(society, {chosen: 7}, seed=1)
    assert len(profiles) == 7
    summary = cohort_summary(profiles)
    assert summary == {chosen: 7}


def test_product_brief_kpi_weights_resolve() -> None:
    society = load_sg_society()
    brief = society.product_brief
    drools_ids = {k.id for k in brief.kpis.drools}
    grain_ids = {k.id for k in brief.kpis.grain_zero}
    weighted_drools = set(brief.objective_function.kpi_weights["drools"].keys())
    weighted_grain = set(brief.objective_function.kpi_weights["grain_zero"].keys())
    assert weighted_drools <= drools_ids
    assert weighted_grain <= grain_ids


def test_oasis_reddit_emission_is_oasis_shaped() -> None:
    society = load_sg_society()
    profile = cohort_to_persona(society.cohorts[0], society, user_id=1)
    reddit_payload = profile.to_reddit_format()
    # OASIS-required field name is ``username`` (without underscore).
    assert "username" in reddit_payload, "OASIS Reddit format requires 'username' key"
    assert "name" in reddit_payload
    assert "persona" in reddit_payload
    assert "karma" in reddit_payload


if __name__ == "__main__":
    test_load_sg_society_validates()
    test_cohort_weights_normalise()
    test_cohort_to_persona_produces_sg_attributes()
    test_sample_population_is_deterministic_under_seed()
    test_sample_by_cohort_counts_exact()
    test_product_brief_kpi_weights_resolve()
    test_oasis_reddit_emission_is_oasis_shaped()
    print("All sg_model smoke tests passed.")
