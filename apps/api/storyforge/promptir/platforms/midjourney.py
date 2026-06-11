"""Midjourney compiler (image — keyframes & thumbnails).

Dialect: comma-separated visual tokens, most important first, ending with
`--`-flags. Negative list maps to `--no`. Motion/dialogue are out of scope for
an image model and warned about by the base class.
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
from storyforge.promptir.ir import Intent, PromptIR


class MidjourneyCompiler(PromptCompiler):
    profile = CapabilityProfile(
        platform="midjourney",
        display_name="Midjourney",
        modality="image",
        max_duration_s=None,
        aspect_ratios=("16:9", "9:16", "1:1", "4:5", "3:2", "2:3"),
        supports_audio=False,
        supports_negative=True,  # via --no
        supports_camera_syntax=False,
        supports_seed=True,
        docs_url="https://docs.midjourney.com/",
        version="1",
    )

    def compile(self, ir: PromptIR) -> CompiledPrompt:
        warnings = self.capability_warnings(ir)

        medium = {
            Intent.CINEMATIC: "cinematic film still",
            Intent.ANIMATION: "animation still",
            Intent.REALISTIC: "photorealistic photograph",
            Intent.COMMERCIAL: "commercial photography",
            Intent.DOCUMENTARY: "documentary photograph",
        }[ir.intent]

        tokens = [
            medium,
            setting_phrase(ir).removeprefix("EXT:").removeprefix("INT:").strip(),
            subjects_phrase(ir) or ir.description,
            shot_size_phrase(ir),
            lighting_phrase(ir),
            *ir.style.aesthetic,
            *ir.style.palette,
        ]
        if ir.camera.lens:
            tokens.append(ir.camera.lens)
        if ir.camera.depth_of_field:
            tokens.append(f"{ir.camera.depth_of_field} depth of field")

        flags = [f"--ar {ir.constraints.aspect_ratio}", "--v 7"]
        if ir.intent in (Intent.CINEMATIC, Intent.REALISTIC, Intent.DOCUMENTARY):
            flags.append("--style raw")
        if ir.negative:
            flags.append("--no " + ", ".join(ir.negative))
        if ir.continuity.seed_hint is not None:
            flags.append(f"--seed {ir.continuity.seed_hint}")

        text = ", ".join(t for t in tokens if t) + " " + " ".join(flags)
        params = {
            "ar": ir.constraints.aspect_ratio,
            "v": "7",
            "raw": ir.intent in (Intent.CINEMATIC, Intent.REALISTIC, Intent.DOCUMENTARY),
        }
        return self.finalize(ir, text, params, warnings)


register(MidjourneyCompiler)
