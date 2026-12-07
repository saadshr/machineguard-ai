"""Raw-input validation; observed ranges are warnings, never safety limits."""
from numbers import Real
import numpy as np
from .config import RAW_FEATURES, RANGES


def validate_input(raw):
    if not isinstance(raw, dict) or set(raw) != set(RAW_FEATURES):
        raise ValueError('Provide exactly the six operating parameters; no identifiers or failure labels.')
    if not isinstance(raw['Type'], str) or raw['Type'] not in ('L', 'M', 'H'):
        raise ValueError('Machine type must be L, M or H.')
    warnings = []
    for name in RAW_FEATURES[1:]:
        value = raw[name]
        if isinstance(value, (bool, np.bool_)) or not isinstance(value, Real) or not np.isfinite(value):
            raise ValueError(f'{name}: enter a finite number, not a boolean or missing value.')
        if value < 0 or (name != 'Tool wear [min]' and value == 0):
            raise ValueError(f'{name}: must be positive (tool wear may be zero).')
        low, high = RANGES[name]
        if not low <= value <= high:
            warnings.append(f'{name}: {value:g} is outside the observed range {low:g}–{high:g}. The model is extrapolating.')
    return warnings
