"""Luma (Dream Machine / Ray) compiler.

Dialect: one natural-language sentence with motion described explicitly —
Luma responds best to verbs and continuous motion phrasing. No negative
prompts; loop is a real parameter.
"""

from __future__ import annotations

from storyforge.promptir.compiler import (
    CapabilityProfile,
    CompiledPrompt,
    PromptCompiler,
    camera_phrase,
    lighting_phrase,
    register,
    setting_phrase,
    style_phrase,
    subjects_phrase,
)
from storyforge.promptir.ir import PromptIR


class LumaCompiler(PromptCompiler):
    profile = CapabilityProfile(
        platform="luma",
        display_name="Luma Dream Machine",
        modality="video",
        max_duration_s=9,
        aspect_ratios=("16:9", "9:16", "1:1", "4:3", "21:9"),
        supports_audio=False,
        supports_negative=False,
        supports_camera_syntax=True,
        supports_seed=False,
        docs_url="https://lumalabs.ai/dream-machine",
        version="1",
    )

    def compile(self, ir: PromptIR) -> CompiledPrompt:
        warnings = self.capability_warnings(ir)

        subject = subjects_phrase(ir) or ir.description
        bits = [
            subject,
            f"in {setting_phrase(ir)}" if setting_phrase(ir) else "",
            camera_phrase(ir),
            lighting_phrase(ir),
            style_phrase(ir),
        ]
        text = ", ".join(b for b in bits if b) + "."

        params: dict[str, object] = {
            "aspect_ratio": ir.constraints.aspect_ratio,
            "loop": False,
            "duration": f"{int(self.clamped_duration(ir))}s",
        }
        return self.finalize(ir, text, params, warnings)


register(LumaCompiler)
