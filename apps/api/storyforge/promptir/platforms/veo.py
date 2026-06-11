"""Google Veo compiler.

Dialect: flowing cinematic natural language. Veo 3+ generates native audio, so
the prompt carries an explicit `Audio:` clause and quoted dialogue. Camera and
lighting read best as dedicated sentences. Source guides: official Veo prompt
documentation (link in capability table, docs/10 §5).
"""

from __future__ import annotations

from storyforge.promptir.compiler import (
    CapabilityProfile,
    CompiledPrompt,
    PromptCompiler,
    audio_phrase,
    camera_phrase,
    lighting_phrase,
    register,
    setting_phrase,
    style_phrase,
    subjects_phrase,
)
from storyforge.promptir.ir import PromptIR


class VeoCompiler(PromptCompiler):
    profile = CapabilityProfile(
        platform="veo",
        display_name="Google Veo",
        modality="video",
        max_duration_s=8,
        aspect_ratios=("16:9", "9:16"),
        supports_audio=True,
        supports_negative=True,  # expressed in-prose ("Avoid: …"), not as a parameter
        supports_camera_syntax=True,
        supports_seed=False,
        docs_url="https://deepmind.google/models/veo/",
        version="1",
    )

    def compile(self, ir: PromptIR) -> CompiledPrompt:
        warnings = self.capability_warnings(ir)

        sentences: list[str] = []
        opener = style_phrase(ir)
        if opener:
            sentences.append(f"{opener.capitalize()} scene, {ir.setting.time_of_day.value}.")
        if setting_phrase(ir):
            sentences.append(f"{setting_phrase(ir)}.")
        if subjects_phrase(ir):
            sentences.append(f"{subjects_phrase(ir)}.")
        elif ir.description:
            sentences.append(f"{ir.description}.")
        sentences.append(f"Camera: {camera_phrase(ir)}.")
        if lighting_phrase(ir):
            sentences.append(f"Lighting: {lighting_phrase(ir)}.")
        audio = audio_phrase(ir)
        if audio:
            sentences.append(audio)
        if ir.negative:
            # Veo takes avoid-instructions in prose, not a parameter.
            sentences.append("Avoid: " + ", ".join(ir.negative) + ".")
        if ir.continuity.notes:
            sentences.append(f"Continuity: {ir.continuity.notes}.")

        params = {
            "duration_s": self.clamped_duration(ir),
            "aspect_ratio": ir.constraints.aspect_ratio,
        }
        return self.finalize(ir, " ".join(sentences), params, warnings)


register(VeoCompiler)
