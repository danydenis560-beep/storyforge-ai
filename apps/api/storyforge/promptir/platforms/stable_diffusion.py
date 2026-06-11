"""Stable Diffusion compiler (image — SD/SDXL/ComfyUI-style endpoints).

Dialect: tag-style positive prompt, dedicated negative prompt, and explicit
sampler parameters. Resolution derives from aspect ratio at ~1MP (SDXL native).
"""

from __future__ import annotations

from storyforge.promptir.compiler import (
    CapabilityProfile,
    CompiledPrompt,
    PromptCompiler,
    lighting_phrase,
    register,
    setting_phrase,
    shot_size_phrase,
    subjects_phrase,
)
from storyforge.promptir.ir import PromptIR

_RESOLUTIONS: dict[str, tuple[int, int]] = {
    "16:9": (1344, 768),
    "9:16": (768, 1344),
    "1:1": (1024, 1024),
    "4:5": (896, 1152),
    "3:2": (1216, 832),
    "4:3": (1152, 896),
}

_DEFAULT_NEGATIVE = ["blurry", "low quality", "deformed", "watermark", "text"]


class StableDiffusionCompiler(PromptCompiler):
    profile = CapabilityProfile(
        platform="stable_diffusion",
        display_name="Stable Diffusion / SDXL",
        modality="image",
        max_duration_s=None,
        aspect_ratios=tuple(_RESOLUTIONS),
        supports_audio=False,
        supports_negative=True,
        supports_camera_syntax=False,
        supports_seed=True,
        docs_url="https://stability.ai/",
        version="1",
    )

    def compile(self, ir: PromptIR) -> CompiledPrompt:
        warnings = self.capability_warnings(ir)

        tags = [
            subjects_phrase(ir) or ir.description,
            setting_phrase(ir),
            shot_size_phrase(ir),
            lighting_phrase(ir),
            *ir.style.aesthetic,
            "masterpiece",
            "best quality",
            "highly detailed",
        ]
        text = ", ".join(t for t in tags if t)

        width, height = _RESOLUTIONS.get(ir.constraints.aspect_ratio, (1024, 1024))
        params: dict[str, object] = {
            "negative_prompt": ", ".join([*ir.negative, *_DEFAULT_NEGATIVE]),
            "width": width,
            "height": height,
            "steps": 30,
            "cfg_scale": 7.0,
            "sampler": "dpmpp_2m_karras",
        }
        if ir.continuity.seed_hint is not None:
            params["seed"] = ir.continuity.seed_hint
        return self.finalize(ir, text, params, warnings)


register(StableDiffusionCompiler)
