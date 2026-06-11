"""Runway compiler.

Dialect: terse, keyword-first. Camera direction leads (`slow dolly-in:`), then
subject + action, scene, style tags. Official guidance favors positive phrasing
only — no negative prompts (we warn instead of dropping silently). Seed is a
real parameter for continuity.
"""

from __future__ import annotations

from storyforge.promptir.compiler import (
    CapabilityProfile,
    CompiledPrompt,
    PromptCompiler,
    lighting_phrase,
    movement_phrase,
    register,
    setting_phrase,
    shot_size_phrase,
    subjects_phrase,
)
from storyforge.promptir.ir import PromptIR


class RunwayCompiler(PromptCompiler):
    profile = CapabilityProfile(
        platform="runway",
        display_name="Runway",
        modality="video",
        max_duration_s=10,
        aspect_ratios=("16:9", "9:16", "1:1", "4:3"),
        supports_audio=False,
        supports_negative=False,
        supports_camera_syntax=True,
        supports_seed=True,
        docs_url="https://help.runwayml.com/",
        version="1",
    )

    def compile(self, ir: PromptIR) -> CompiledPrompt:
        warnings = self.capability_warnings(ir)

        camera_lead = f"{movement_phrase(ir)}, {shot_size_phrase(ir)}"
        subject = subjects_phrase(ir) or ir.description
        style_tags = ", ".join(t for t in (*ir.style.aesthetic, lighting_phrase(ir)) if t)
        text = f"{camera_lead}: {subject}. {setting_phrase(ir)}."
        if style_tags:
            text += f" {style_tags}."

        params: dict[str, object] = {
            "duration": int(self.clamped_duration(ir)),
            "ratio": ir.constraints.aspect_ratio.replace(":", "_"),
        }
        if ir.continuity.seed_hint is not None:
            params["seed"] = ir.continuity.seed_hint
        return self.finalize(ir, text, params, warnings)


register(RunwayCompiler)
