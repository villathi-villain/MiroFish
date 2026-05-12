"""
Loader and Pydantic schema for the Singapore society model.

Reads the YAML files in this directory and validates them into a typed
``SGSociety`` aggregate. Validation is intentionally strict: unknown enum
values, missing references between cohorts and channel/trust archetypes,
and unresolved channel ids in product_brief.yaml all raise at load time.

Public API:
    load_sg_society(base_dir: Path | None = None) -> SGSociety

The loader is pure (no side effects). It is safe to call at import time of
downstream modules.
"""

from __future__ import annotations

from enum import Enum
from pathlib import Path
from typing import Any, Optional, Union

import yaml
from pydantic import BaseModel, Field, ValidationError, field_validator, model_validator


SG_MODEL_DIR = Path(__file__).resolve().parent


# ----------------------------------------------------------------------------
# Enums
# ----------------------------------------------------------------------------


class RegionId(str, Enum):
    central = "central"
    east = "east"
    north = "north"
    north_east = "north_east"
    west = "west"


class HousingType(str, Enum):
    HDB_3R_4R = "HDB_3R_4R"
    HDB_4R_5R = "HDB_4R_5R"
    HDB_room_rental = "HDB_room_rental"
    EC = "EC"
    Condo = "Condo"
    Landed = "Landed"
    Student_hostel_or_HDB_rental = "Student_hostel_or_HDB_rental"


class Ethnicity(str, Enum):
    Chinese = "Chinese"
    Malay = "Malay"
    Indian = "Indian"
    Others = "Others"


class Language(str, Enum):
    English = "English"
    Mandarin = "Mandarin"
    Malay = "Malay"
    Tamil = "Tamil"
    Singlish = "Singlish"
    Bengali = "Bengali"
    Tagalog = "Tagalog"


class AgeBand(str, Enum):
    gen_z = "gen_z"
    millennial = "millennial"
    gen_x = "gen_x"
    boomer = "boomer"


class Residency(str, Enum):
    Citizen = "Citizen"
    PR = "PR"
    EP = "EP"
    SP = "SP"
    WP = "WP"
    Student = "Student"
    Tourist = "Tourist"


class CPFTier(str, Enum):
    none = "none"
    standard = "standard"
    cpf_life_recipient = "cpf_life_recipient"


class AdoptionArchetype(str, Enum):
    Innovator = "Innovator"
    Early = "Early"
    Majority = "Majority"
    Late = "Late"
    Laggard = "Laggard"


# Age band bounds, used downstream when sampling a concrete age per agent.
# These bounds are deliberately rough; refine via TODO(calibrate) if SingStat
# age-cohort breakdowns warrant it.
AGE_BAND_BOUNDS: dict[AgeBand, tuple[int, int]] = {
    AgeBand.gen_z: (18, 26),
    AgeBand.millennial: (27, 42),
    AgeBand.gen_x: (43, 58),
    AgeBand.boomer: (59, 85),
}


# ----------------------------------------------------------------------------
# Regions
# ----------------------------------------------------------------------------


class Region(BaseModel):
    id: RegionId
    name: str
    planning_areas: list[str]
    population_share: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    housing_mix_hint: Optional[str] = None


class RegionsFile(BaseModel):
    regions: list[Region]


# ----------------------------------------------------------------------------
# Channels
# ----------------------------------------------------------------------------


class ChannelReachByAge(BaseModel):
    gen_z: float = Field(ge=0.0, le=1.0)
    millennial: float = Field(ge=0.0, le=1.0)
    gen_x: float = Field(ge=0.0, le=1.0)
    boomer: float = Field(ge=0.0, le=1.0)


class Channel(BaseModel):
    id: str
    family: str
    paid_or_organic: str
    notes: Optional[str] = None
    trust_prior: float = Field(ge=0.0, le=1.0)
    reach_by_age: ChannelReachByAge
    pdpa_sensitivity: Optional[str] = None
    cac_range_sgd: Optional[Any] = None  # TODO(source) ranges left as null
    suitable_for_kyte: Union[bool, str] = True


class ChannelsFile(BaseModel):
    channels: list[Channel]


# ----------------------------------------------------------------------------
# Calendar
# ----------------------------------------------------------------------------


class CalendarEvent(BaseModel):
    id: str
    type: str
    calendar: str
    date: Optional[str] = None
    date_window: Optional[list[str]] = None
    duration_days: Optional[int] = None
    purchase_window_offset_days: Optional[int] = None
    affected_cohorts: Optional[Union[list[str], str]] = None
    pet_category_relevance: Optional[dict[str, str]] = None
    notes: Optional[str] = None


class PromoWindow(BaseModel):
    id: str
    anchor_event: str
    start_offset_days: int
    end_offset_days: int
    promo_intensity: str


class CalendarFile(BaseModel):
    events: list[CalendarEvent]
    promo_windows: list[PromoWindow] = Field(default_factory=list)


# ----------------------------------------------------------------------------
# Behaviour priors — loaded as untyped dicts at this layer. The dimensions are
# many and currently TODO(calibrate); a stricter schema is premature.
# ----------------------------------------------------------------------------


class BehaviorPriors(BaseModel):
    kiasu_kiasi: dict[str, Any]
    government_trust: dict[str, Any]
    payment_prefs: dict[str, Any]
    whatsapp_group_dynamics: dict[str, Any]
    price_comparison: dict[str, Any]
    jb_substitution: dict[str, Any]
    pdpa: dict[str, Any]
    chope_queue: dict[str, Any]


# ----------------------------------------------------------------------------
# Cohorts
# ----------------------------------------------------------------------------


class PetOwnership(BaseModel):
    dog_prob: float = Field(ge=0.0, le=1.0)
    cat_prob: float = Field(ge=0.0, le=1.0)
    multi_pet_prob: float = Field(ge=0.0, le=1.0)


class Cohort(BaseModel):
    id: str
    weight: float = Field(ge=0.0, le=1.0)
    region: RegionId
    planning_area_hint: str
    housing_type: HousingType
    ethnicity: Ethnicity
    age_band: AgeBand
    residency: Residency
    languages: list[Language]
    income_decile_range: list[int]  # length 2; [low, high] inclusive
    cpf_tier: CPFTier
    religion_distribution: dict[str, float]
    channel_weights_ref: str
    trust_priors_ref: str
    kiasu_index: float = Field(ge=0.0, le=1.0)
    price_elasticity: float
    network_degree: int = Field(ge=0)
    adoption_archetype: AdoptionArchetype
    pet_ownership: PetOwnership

    @field_validator("income_decile_range")
    @classmethod
    def _range_is_low_high(cls, v: list[int]) -> list[int]:
        if len(v) != 2 or not (1 <= v[0] <= v[1] <= 10):
            raise ValueError("income_decile_range must be [low, high] with 1 <= low <= high <= 10")
        return v

    @field_validator("religion_distribution")
    @classmethod
    def _religion_sums_close_to_one(cls, v: dict[str, float]) -> dict[str, float]:
        total = sum(v.values())
        if not (0.95 <= total <= 1.05):
            raise ValueError(f"religion_distribution must sum to ~1.0; got {total:.3f}")
        return v


class CohortsFile(BaseModel):
    channel_mix_archetypes: dict[str, dict[str, float]]
    trust_prior_templates: dict[str, dict[str, float]]
    cohorts: list[Cohort]

    @model_validator(mode="after")
    def _refs_resolve(self) -> "CohortsFile":
        for c in self.cohorts:
            if c.channel_weights_ref not in self.channel_mix_archetypes:
                raise ValueError(
                    f"cohort {c.id}: channel_weights_ref '{c.channel_weights_ref}' "
                    "not found in channel_mix_archetypes"
                )
            if c.trust_priors_ref not in self.trust_prior_templates:
                raise ValueError(
                    f"cohort {c.id}: trust_priors_ref '{c.trust_priors_ref}' "
                    "not found in trust_prior_templates"
                )
        return self


# ----------------------------------------------------------------------------
# Product brief
# ----------------------------------------------------------------------------


class ProductLine(BaseModel):
    id: str
    name: str
    tier: str
    species: list[str]
    typical_packs: list[str]
    primary_channels: list[str]
    price_index_anchor: str


class Product(BaseModel):
    brand: str
    category: str
    market: str
    lines: list[ProductLine]


class Friction(BaseModel):
    id: str
    barrier: str
    severity: str
    affected_channels: list[str]
    cost_anchor_sgd: Optional[Any] = None
    tracked_event: Optional[str] = None


class FrictionsByLine(BaseModel):
    drools: list[Friction]
    grain_zero: list[Friction]


class KPI(BaseModel):
    id: str
    definition: str
    measurement_note: str
    direction: str


class KPIsByLine(BaseModel):
    drools: list[KPI]
    grain_zero: list[KPI]


class Constraint(BaseModel):
    id: str
    rule: str
    source: Optional[str] = None


class ObjectiveFunction(BaseModel):
    weighting_basis: str
    line_weights: dict[str, float]
    kpi_weights: dict[str, dict[str, float]]
    horizon_weights: dict[str, str]

    @model_validator(mode="after")
    def _weights_make_sense(self) -> "ObjectiveFunction":
        line_total = sum(self.line_weights.values())
        if not (0.95 <= line_total <= 1.05):
            raise ValueError(f"objective_function.line_weights must sum to ~1.0; got {line_total:.3f}")
        for line, weights in self.kpi_weights.items():
            total = sum(weights.values())
            if not (0.95 <= total <= 1.05):
                raise ValueError(
                    f"objective_function.kpi_weights[{line}] must sum to ~1.0; got {total:.3f}"
                )
        return self


class InitialConditions(BaseModel):
    state: str
    doors_stocked: Optional[int] = None
    vet_clinics_placed: Optional[int] = None
    active_dtc_subscribers: Optional[int] = None
    baseline_units_per_store_per_week: Optional[float] = None
    note: Optional[str] = None


class ProductBrief(BaseModel):
    product: Product
    frictions: FrictionsByLine
    kpis: KPIsByLine
    constraints: list[Constraint]
    objective_function: ObjectiveFunction
    initial_conditions: InitialConditions

    @model_validator(mode="after")
    def _kpi_weight_ids_resolve(self) -> "ProductBrief":
        # Every KPI weight key must reference a defined KPI id within its line.
        for line in ("drools", "grain_zero"):
            defined = {k.id for k in getattr(self.kpis, line)}
            weighted = set(self.objective_function.kpi_weights.get(line, {}).keys())
            unknown = weighted - defined
            if unknown:
                raise ValueError(
                    f"objective_function.kpi_weights[{line}] references unknown KPI ids: {unknown}"
                )
        return self


# ----------------------------------------------------------------------------
# Aggregate
# ----------------------------------------------------------------------------


class SGSociety(BaseModel):
    """Validated aggregate of the SG society model + Kyte product brief."""

    regions: list[Region]
    channels: list[Channel]
    calendar_events: list[CalendarEvent]
    promo_windows: list[PromoWindow]
    behavior_priors: BehaviorPriors
    channel_mix_archetypes: dict[str, dict[str, float]]
    trust_prior_templates: dict[str, dict[str, float]]
    cohorts: list[Cohort]
    product_brief: ProductBrief

    # Convenience indexes ------------------------------------------------

    def region_by_id(self, region_id: RegionId) -> Region:
        for r in self.regions:
            if r.id == region_id:
                return r
        raise KeyError(region_id)

    def channel_by_id(self, channel_id: str) -> Channel:
        for c in self.channels:
            if c.id == channel_id:
                return c
        raise KeyError(channel_id)

    def cohort_by_id(self, cohort_id: str) -> Cohort:
        for c in self.cohorts:
            if c.id == cohort_id:
                return c
        raise KeyError(cohort_id)

    def cohort_weights_normalised(self) -> dict[str, float]:
        total = sum(c.weight for c in self.cohorts)
        if total <= 0:
            raise ValueError("cohort weights must sum to > 0")
        return {c.id: c.weight / total for c in self.cohorts}

    @model_validator(mode="after")
    def _cross_file_refs_resolve(self) -> "SGSociety":
        channel_ids = {c.id for c in self.channels}

        # Cohort channel-archetype keys must be defined channels.
        for arch_name, weights in self.channel_mix_archetypes.items():
            for ch in weights.keys():
                if ch not in channel_ids:
                    raise ValueError(
                        f"channel_mix_archetype '{arch_name}' references unknown channel '{ch}'"
                    )

        # Product brief frictions and product lines must reference defined channels.
        for line_name in ("drools", "grain_zero"):
            line = next(l for l in self.product_brief.product.lines if l.id == line_name)
            for ch in line.primary_channels:
                if ch not in channel_ids:
                    raise ValueError(
                        f"product line '{line_name}' primary_channels references unknown channel '{ch}'"
                    )
            for friction in getattr(self.product_brief.frictions, line_name):
                for ch in friction.affected_channels:
                    if ch not in channel_ids:
                        raise ValueError(
                            f"friction '{friction.id}' affected_channels references unknown channel '{ch}'"
                        )

        # Tracked-event ids on frictions must resolve to a calendar event.
        event_ids = {e.id for e in self.calendar_events}
        for line_name in ("drools", "grain_zero"):
            for friction in getattr(self.product_brief.frictions, line_name):
                if friction.tracked_event and friction.tracked_event not in event_ids:
                    raise ValueError(
                        f"friction '{friction.id}' tracked_event '{friction.tracked_event}' "
                        "not found in calendar_events"
                    )

        return self


# ----------------------------------------------------------------------------
# Loader
# ----------------------------------------------------------------------------


def _load_yaml(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if not isinstance(data, dict):
        raise ValueError(f"{path}: expected top-level mapping, got {type(data).__name__}")
    return data


def load_sg_society(base_dir: Optional[Path] = None) -> SGSociety:
    """Load and validate all SG society YAML files.

    Args:
        base_dir: directory containing the YAML files. Defaults to the
            package directory.

    Raises:
        pydantic.ValidationError: if any file is malformed or cross-file
            references do not resolve.
        FileNotFoundError: if any expected YAML file is missing.
    """
    base = Path(base_dir) if base_dir is not None else SG_MODEL_DIR

    regions = RegionsFile(**_load_yaml(base / "regions.yaml"))
    channels = ChannelsFile(**_load_yaml(base / "channels.yaml"))
    calendar = CalendarFile(**_load_yaml(base / "calendar.yaml"))
    behavior = BehaviorPriors(**_load_yaml(base / "behavior_priors.yaml"))
    cohorts = CohortsFile(**_load_yaml(base / "cohorts.yaml"))
    product_brief = ProductBrief(**_load_yaml(base / "product_brief.yaml"))

    return SGSociety(
        regions=regions.regions,
        channels=channels.channels,
        calendar_events=calendar.events,
        promo_windows=calendar.promo_windows,
        behavior_priors=behavior,
        channel_mix_archetypes=cohorts.channel_mix_archetypes,
        trust_prior_templates=cohorts.trust_prior_templates,
        cohorts=cohorts.cohorts,
        product_brief=product_brief,
    )


__all__ = [
    # enums
    "RegionId",
    "HousingType",
    "Ethnicity",
    "Language",
    "AgeBand",
    "Residency",
    "CPFTier",
    "AdoptionArchetype",
    "AGE_BAND_BOUNDS",
    # models
    "Region",
    "Channel",
    "CalendarEvent",
    "PromoWindow",
    "BehaviorPriors",
    "Cohort",
    "PetOwnership",
    "Product",
    "ProductLine",
    "Friction",
    "FrictionsByLine",
    "KPI",
    "KPIsByLine",
    "Constraint",
    "ObjectiveFunction",
    "InitialConditions",
    "ProductBrief",
    "SGSociety",
    # loader
    "load_sg_society",
]
