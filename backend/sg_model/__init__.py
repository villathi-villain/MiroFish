"""
Singapore society and product brief model for MiroFish.

This module encodes a structured representation of Singaporean consumer and
business behaviour that the OASIS agent generator consumes in place of generic
personas. It is intentionally self-contained: no MiroFish modules depend on it
yet. Wiring into the simulation pipeline happens in later deliverables.

Deliverable 1+2 scope:
    - YAML data files describing regions, cohorts, channels, calendar, behaviour
      priors, and the Kyte product brief.
    - Pydantic-validated loader (see ``loader.py``).
    - SG-aware agent persona subclass (see ``persona_adapter.py``) preserving
      OASIS subprocess compatibility.
    - Weighted population sampler (see ``sampler.py``).

Numeric claims that come from a public source carry a citation comment with the
URL and access date. Parameters that are model knobs (not lookups) are tagged
``TODO(calibrate)``. Unknowns are tagged ``TODO(source)`` and must not be
fabricated by future edits.
"""

from .loader import (
    SGSociety,
    Cohort,
    Region,
    Channel,
    CalendarEvent,
    BehaviorPriors,
    ProductBrief,
    load_sg_society,
)
from .persona_adapter import SGOasisAgentProfile, cohort_to_persona

__all__ = [
    "SGSociety",
    "Cohort",
    "Region",
    "Channel",
    "CalendarEvent",
    "BehaviorPriors",
    "ProductBrief",
    "load_sg_society",
    "SGOasisAgentProfile",
    "cohort_to_persona",
]
