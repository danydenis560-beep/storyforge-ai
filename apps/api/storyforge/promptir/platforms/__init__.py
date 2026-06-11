"""Platform compilers — importing this package populates the registry.

Adding a platform: one file here + register() + a golden test.
Recipe with worked example: docs/16-contributor-guide.md §7.
"""

from storyforge.promptir.platforms import (  # noqa: F401  (import = register)
    flux,
    kling,
    luma,
    midjourney,
    pika,
    runway,
    stable_diffusion,
    veo,
)

__all__ = ["veo", "kling", "runway", "pika", "luma", "midjourney", "flux", "stable_diffusion"]
