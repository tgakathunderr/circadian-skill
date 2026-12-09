"""Circadian: an agent architecture that gains new capabilities by dreaming.

Wake acts, experiences and imagines; sleep extracts the themes of what gripped the agent, dreams new
situations on those themes, checks them against the world, and consolidates what worked into a
capability store that lives around a frozen language model.
"""

__version__ = "0.1.0"

from .mind import Mind, Recall, Settings  # noqa: E402

__all__ = ["Mind", "Recall", "Settings"]
