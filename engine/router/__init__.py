"""Natural-language `/start` router.

Resolves a user's start-style command (Korean or English, multiple
phrasings) into one of a small set of **product modes**. Infrastructure
modes are not defined here — by construction they cannot be returned.

Per 03-6 specification:
    1. Semantic recognition (no hard-coded keyword list).
    2. Strict separation: ProductMode enum holds only product-facing modes.
       InfrastructureMode is NOT defined in this package.
    3. Fall-through to an Onboarding screen when the user's intent is
       under-specified.
"""

from __future__ import annotations

from engine.router.intent_recognizer import (
    Intent,
    IntentRecognizer,
    IntentVerb,
)
from engine.router.onboarding import Onboarding, OnboardingOption
from engine.router.product_modes import (
    PRODUCT_MODE_REGISTRY,
    ProductMode,
    ProductModeSpec,
)
from engine.router.start_router import (
    InfrastructureModeRequestedError,
    RouteAction,
    RouteResult,
    StartRouter,
)

__all__ = [
    "PRODUCT_MODE_REGISTRY",
    "InfrastructureModeRequestedError",
    "Intent",
    "IntentRecognizer",
    "IntentVerb",
    "Onboarding",
    "OnboardingOption",
    "ProductMode",
    "ProductModeSpec",
    "RouteAction",
    "RouteResult",
    "StartRouter",
]
