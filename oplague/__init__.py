"""OPlague's functional modules and declarative framework planning."""

from .impact import DIMENSIONS, PROFILES, get_profile, rank_profiles, search_profiles
from .plugins import PluginError, PluginManager, list_plugins
from .clife import EvidenceSnapshot, WorkbenchState, choose_recovery, export_evidence, save_evidence, load_evidence
from .framework_scale import (
    FrameworkContract, FrameworkHealth, FrameworkScaleError,
    from_plugin_specs, resolve_pipeline, validate_catalog,
)

__all__ = [
    "DIMENSIONS", "PROFILES", "get_profile", "rank_profiles", "search_profiles",
    "PluginError", "PluginManager", "list_plugins",
    "EvidenceSnapshot", "WorkbenchState", "choose_recovery", "export_evidence",
    "save_evidence", "load_evidence",
    "FrameworkContract", "FrameworkHealth", "FrameworkScaleError",
    "from_plugin_specs", "resolve_pipeline", "validate_catalog",
]
