"""Flux compiler (image).

Dialect: one dense natural-language paragraph — Flux follows long descriptive
prose better than tag lists and has no weight/negative syntax.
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
    style_phrase,
    subjects_phrase,
)
from storyforge.promptir.ir import PromptIR


class FluxCompiler(PromptCompiler):
    profile = CapabilityProfile(
        platform="flux",
        display_name="Flux",
        modality="image",
        max_duration_s=None,
        aspect_ratios=("16:9", "9:16", "1:1", "4:5", "3:2", "21:9"),
        supports_audio=False,
        supports_negative=False,
        supports_camera_syntax=False,
        supports_seed=True,
        docs_url="https://blackforestlabs.ai/",
        version="1",
    )

    def compile(self, ir: PromptIR) -> CompiledPrompt:
        warnings = self.capability_warnings(ir)

        sentences = [
            f"A {shot_size_phrase(ir)} of {subjects_phrase(ir) or ir.description}.",
            f"The setting is {setting_phrase(ir)}." if setting_phrase(ir) else "",
            f"Lighting: {lighting_phrase(ir)}." if lighting_phrase(ir) else "",
            f"Overall style: {style_phrase(ir)}." if style_phrase(ir) else "",
        ]
        params: dict[str, object] = {"aspect_ratio": ir.constraints.aspect_ratio}
        if ir.continuity.seed_hint is not None:
            params["seed"] = ir.continuity.seed_hint
        return self.finalize(ir, " ".join(s for s in sentences if s), params, warnings)


register(FluxCompiler)
