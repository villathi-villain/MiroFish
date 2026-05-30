"""
Adapter from SG cohort definitions to OASIS-compatible agent personas.

Defines ``SGOasisAgentProfile`` as a subclass of the existing
``OasisAgentProfile`` (``backend/app/services/oasis_profile_generator.py:29``).
The parent's ``to_reddit_format`` / ``to_twitter_format`` methods continue to
work — they emit the OASIS-compatible JSON / CSV the simulation subprocess
scripts expect. The new SG-specific fields are kept in a separate
``sg_attributes`` payload so they round-trip when needed but do not break
OASIS's strict profile schema when they don't.

This module performs only the cohort -> profile mapping. Population-level
sampling lives in ``sampler.py``.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field, asdict
from typing import Any, Optional

from .loader import (
    AGE_BAND_BOUNDS,
    AdoptionArchetype,
    AgeBand,
    CPFTier,
    Cohort,
    Ethnicity,
    HousingType,
    Language,
    PetOwnership,
    Region,
    RegionId,
    Residency,
    SGSociety,
)

# Try the real OASIS profile class first; fall back to a structurally
# identical local stub during tests where the broader backend may not
# import cleanly (Zep credentials, OpenAI keys, etc. are not required to
# validate the SG model). The fallback stub mirrors the public fields and
# emission methods only.
try:  # pragma: no cover - import-path branch
    from app.services.oasis_profile_generator import OasisAgentProfile as _BaseProfile
except Exception:  # pragma: no cover
    try:
        from backend.app.services.oasis_profile_generator import (  # type: ignore
            OasisAgentProfile as _BaseProfile,
        )
    except Exception:
        from datetime import datetime
        from typing import Dict, List

        @dataclass
        class _BaseProfile:  # type: ignore[no-redef]
            """Stub used when the real OASIS module cannot be imported.

            Mirrors backend/app/services/oasis_profile_generator.py:29-140
            so that downstream tests can run without the full Flask app
            wiring. Production code imports the real one.
            """

            user_id: int = 0
            user_name: str = ""
            name: str = ""
            bio: str = ""
            persona: str = ""
            karma: int = 1000
            friend_count: int = 100
            follower_count: int = 150
            statuses_count: int = 500
            age: Optional[int] = None
            gender: Optional[str] = None
            mbti: Optional[str] = None
            country: Optional[str] = None
            profession: Optional[str] = None
            interested_topics: List[str] = field(default_factory=list)
            source_entity_uuid: Optional[str] = None
            source_entity_type: Optional[str] = None
            created_at: str = field(
                default_factory=lambda: datetime.now().strftime("%Y-%m-%d")
            )

            def _oasis_common(self) -> Dict[str, Any]:
                # Mirror the OASIS-required emission: ``username`` (no
                # underscore), bio, persona, age, gender, mbti, country,
                # profession, interested_topics. Matches
                # backend/app/services/oasis_profile_generator.py:61-117.
                out: Dict[str, Any] = {
                    "user_id": self.user_id,
                    "username": self.user_name,
                    "name": self.name,
                    "bio": self.bio,
                    "persona": self.persona,
                    "created_at": self.created_at,
                }
                for k in ("age", "gender", "mbti", "country", "profession"):
                    v = getattr(self, k)
                    if v is not None:
                        out[k] = v
                if self.interested_topics:
                    out["interested_topics"] = self.interested_topics
                return out

            def to_reddit_format(self) -> Dict[str, Any]:
                out = self._oasis_common()
                out["karma"] = self.karma
                return out

            def to_twitter_format(self) -> Dict[str, Any]:
                out = self._oasis_common()
                out["friend_count"] = self.friend_count
                out["follower_count"] = self.follower_count
                out["statuses_count"] = self.statuses_count
                return out

            def to_dict(self) -> Dict[str, Any]:
                return asdict(self)


# ---------------------------------------------------------------------------
# SG-specific attribute payload kept alongside the base persona.
# ---------------------------------------------------------------------------


@dataclass
class SGAttributes:
    """SG-specific behavioural and demographic attributes for an agent.

    Carried by ``SGOasisAgentProfile`` as ``sg_attributes`` so that the
    OASIS-required base fields remain a flat, OASIS-compatible structure.
    """

    cohort_id: str
    region: str
    planning_area: str
    housing_type: str
    ethnicity: str
    languages: list[str]
    residency: str
    income_decile: int
    cpf_tier: str
    religion: Optional[str]
    channel_weights: dict[str, float]
    trust_priors: dict[str, float]
    kiasu_index: float
    price_elasticity: float
    network_degree: int
    adoption_archetype: str
    pet_ownership: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


# ---------------------------------------------------------------------------
# SG persona — OASIS compatible (parent emits OASIS JSON/CSV) with SG payload.
# ---------------------------------------------------------------------------


@dataclass
class SGOasisAgentProfile(_BaseProfile):
    """OASIS agent profile enriched with SG-specific attributes.

    The base class fields (user_id, user_name, name, bio, persona, karma,
    friend/follower counts, age, gender, mbti, country, profession,
    interested_topics, source_entity_*, created_at) are preserved.
    The SG payload lives in ``sg_attributes``. ``to_reddit_format`` /
    ``to_twitter_format`` are inherited unchanged; SG fields are emitted
    via ``to_sg_dict`` for the report-time tooling.
    """

    sg_attributes: Optional[SGAttributes] = None

    def to_sg_dict(self) -> dict[str, Any]:
        base = self.to_dict()
        if self.sg_attributes is not None:
            base["sg_attributes"] = self.sg_attributes.to_dict()
        return base


# ---------------------------------------------------------------------------
# Mapping helpers
# ---------------------------------------------------------------------------


def _sample_religion(distribution: dict[str, float], rng: random.Random) -> Optional[str]:
    """Sample one religion label from a discrete distribution. Returns None
    only if the distribution is empty.
    """
    if not distribution:
        return None
    labels = list(distribution.keys())
    weights = [distribution[k] for k in labels]
    return rng.choices(labels, weights=weights, k=1)[0]


def _sample_age(age_band: AgeBand, rng: random.Random) -> int:
    low, high = AGE_BAND_BOUNDS[age_band]
    return rng.randint(low, high)


def _sample_income_decile(low_high: list[int], rng: random.Random) -> int:
    return rng.randint(low_high[0], low_high[1])


def _resolve_planning_area(cohort: Cohort, region: Region, rng: random.Random) -> str:
    """Use cohort's hint planning area, falling back to a random one from the
    region. The hint is non-binding: cohorts may sample broader to avoid
    over-concentrating agents in a single area."""
    if cohort.planning_area_hint and rng.random() < 0.6:
        return cohort.planning_area_hint
    if region.planning_areas:
        return rng.choice(region.planning_areas)
    return cohort.planning_area_hint or "Unknown"


def _resolve_language(cohort: Cohort, rng: random.Random) -> Optional[str]:
    """Pick the cohort's primary language for the OASIS country field surrogate.
    OASIS doesn't have a 'language' field on profiles; we surface the dominant
    SG language register inside the persona bio instead. This helper exists
    for tests and downstream tooling.
    """
    if not cohort.languages:
        return None
    return cohort.languages[0].value


def _resolve_pet_ownership(pet_prob: PetOwnership, rng: random.Random) -> dict[str, Any]:
    """Sample whether this agent owns a dog, cat, or multiple pets.

    The three probabilities are interpreted as marginals; we draw
    independently and then enforce that ``multi_pet`` implies at least
    one species was drawn. If a single-pet draw misses on both and the
    multi_pet prob also misses, the agent has no pet.
    """
    has_dog = rng.random() < pet_prob.dog_prob
    has_cat = rng.random() < pet_prob.cat_prob
    has_multi = rng.random() < pet_prob.multi_pet_prob

    if has_multi and not (has_dog or has_cat):
        # multi_pet flagged but neither species drawn — pick one to satisfy.
        if rng.random() < 0.5:
            has_dog = True
        else:
            has_cat = True

    return {
        "owns_dog": has_dog,
        "owns_cat": has_cat,
        "owns_multiple": has_multi and (has_dog or has_cat),
        "any_pet": has_dog or has_cat,
    }


def _build_bio_and_persona(
    cohort: Cohort,
    region: Region,
    planning_area: str,
    age: int,
    pet: dict[str, Any],
    religion: Optional[str],
    income_decile: int,
) -> tuple[str, str]:
    """Compose a short bio and a longer persona string.

    The bio is the OASIS-displayable one-liner; the persona is the longer
    block that downstream LLMs treat as the agent's first-person identity.
    Both lean on the structured SG attributes so the simulator can reason
    about housing, region, and pet ownership without re-deriving them.
    """
    pet_phrase = ""
    if pet["owns_dog"] and pet["owns_cat"]:
        pet_phrase = " Lives with a dog and a cat."
    elif pet["owns_dog"]:
        pet_phrase = " Lives with a dog."
    elif pet["owns_cat"]:
        pet_phrase = " Lives with a cat."

    religion_phrase = f" {religion}." if religion and religion not in {"None"} else ""

    housing_label = cohort.housing_type.value.replace("_", " ")
    bio = (
        f"{cohort.ethnicity.value} Singaporean, {age}, "
        f"{housing_label} in {planning_area} ({region.name}).{pet_phrase}"
    )
    persona = (
        f"I'm {age}, {cohort.ethnicity.value} {cohort.residency.value.lower()} living in "
        f"{housing_label} housing at {planning_area} in the {region.name} region of Singapore."
        f"{religion_phrase} My household sits in income decile {income_decile} of 10."
        f"{pet_phrase} I speak {', '.join(l.value for l in cohort.languages)}. "
        f"My buying habits follow a {cohort.adoption_archetype.value.lower()}-adoption pattern; "
        f"I belong to about {cohort.network_degree} active WhatsApp groups."
    )
    return bio, persona


def cohort_to_persona(
    cohort: Cohort,
    society: SGSociety,
    user_id: int,
    *,
    rng: Optional[random.Random] = None,
) -> SGOasisAgentProfile:
    """Materialise one ``SGOasisAgentProfile`` instance from a cohort.

    Args:
        cohort: the cohort to sample from.
        society: the loaded ``SGSociety`` (provides channel and trust archetypes).
        user_id: integer user id for OASIS (must be unique within a simulation).
        rng: optional pre-seeded ``random.Random`` for deterministic sampling.

    Returns:
        A populated ``SGOasisAgentProfile``.
    """
    rng = rng or random.Random()

    region = society.region_by_id(cohort.region)
    planning_area = _resolve_planning_area(cohort, region, rng)
    age = _sample_age(cohort.age_band, rng)
    income_decile = _sample_income_decile(cohort.income_decile_range, rng)
    religion = _sample_religion(cohort.religion_distribution, rng)
    pet = _resolve_pet_ownership(cohort.pet_ownership, rng)

    bio, persona = _build_bio_and_persona(
        cohort=cohort,
        region=region,
        planning_area=planning_area,
        age=age,
        pet=pet,
        religion=religion,
        income_decile=income_decile,
    )

    channel_weights = dict(society.channel_mix_archetypes[cohort.channel_weights_ref])
    trust_priors = dict(society.trust_prior_templates[cohort.trust_priors_ref])

    interested_topics = ["singapore"]
    if pet["owns_dog"] or pet["owns_cat"]:
        interested_topics.append("pets")
    if pet["owns_dog"]:
        interested_topics.append("dogs")
    if pet["owns_cat"]:
        interested_topics.append("cats")
    if income_decile >= 8:
        interested_topics.append("premium_lifestyle")
    elif income_decile <= 3:
        interested_topics.append("value_deals")

    sg_attrs = SGAttributes(
        cohort_id=cohort.id,
        region=cohort.region.value,
        planning_area=planning_area,
        housing_type=cohort.housing_type.value,
        ethnicity=cohort.ethnicity.value,
        languages=[l.value for l in cohort.languages],
        residency=cohort.residency.value,
        income_decile=income_decile,
        cpf_tier=cohort.cpf_tier.value,
        religion=religion if religion != "None" else None,
        channel_weights=channel_weights,
        trust_priors=trust_priors,
        kiasu_index=cohort.kiasu_index,
        price_elasticity=cohort.price_elasticity,
        network_degree=cohort.network_degree,
        adoption_archetype=cohort.adoption_archetype.value,
        pet_ownership=pet,
    )

    user_name = f"sg_{cohort.id}_{user_id}"

    profile = SGOasisAgentProfile(
        user_id=user_id,
        user_name=user_name,
        name=user_name,
        bio=bio,
        persona=persona,
        age=age,
        country="Singapore",
        interested_topics=interested_topics,
        sg_attributes=sg_attrs,
    )
    return profile


__all__ = ["SGAttributes", "SGOasisAgentProfile", "cohort_to_persona"]
