"""Kling compiler.

Dialect: subject → action → scene ordering, explicit camera-movement terms,
style/lighting tail. Negative prompt is a real API/UI parameter. No audio.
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


class KlingCompiler(PromptCompiler):
    profile = CapabilityProfile(
        platform="kling",
        display_name="Kling",
        modality="video",
        max_duration_s=10,
        aspect_ratios=("16:9", "9:16", "1:1"),
        supports_audio=False,
        supports_negative=True,
        supports_camera_syntax=True,
        supports_seed=False,
        docs_url="https://klingai.com/",
        version="1",
    )

    def compile(self, ir: PromptIR) -> CompiledPrompt:
        warnings = self.capability_warnings(ir)

        parts = [
            subjects_phrase(ir) or ir.description,
            setting_phrase(ir),
            f"Camera: {camera_phrase(ir)}",
        ]
        tail = ", ".join(p for p in (lighting_phrase(ir), style_phrase(ir)) if p)
        if tail:
            parts.append(tail)
        text = ". ".join(p for p in parts if p) + "."

        params: dict[str, object] = {
            "duration": int(self.clamped_duration(ir)),
            "aspect_ratio": ir.constraints.aspect_ratio,
            "mode": "professional",
        }
        if ir.negative:
            params["negative_prompt"] = ", ".join(ir.negative)
        return self.finalize(ir, text, params, warnings)


register(KlingCompiler)
