"""Predefined circuit templates and validated loaders."""


def load_predefined_circuits():
    """Return fresh validated circuit instances for callers/tests."""
    # Local import keeps ``generation.builder -> data.tracks.predefined`` from
    # cycling back through this public loader while the builder initializes.
    from generation.builder import build_all_predefined_circuits

    return build_all_predefined_circuits()


__all__ = ["load_predefined_circuits"]

