"""Pika compiler.

Dialect: short punchy description + flag-style parameters (the Pika community
syntax: `-camera`, `-neg`, `-ar`, `-motion`). Camera movement maps to Pika's
zoom/pan vocabulary; richer moves degrade to the closest supported one.
"""

from __future__ import annotations

from storyforge.promptir.compiler import (
    CapabilityProfile,
    CompiledPrompt,
    PromptCompiler,
    register,
    setting_phrase,
    style_phrase,
    subjects_phrase,
)
from storyforge.promptir.ir import CameraMovement, PromptIR

_PIKA_CAMERA: dict[CameraMovement, str] = {
    CameraMovement.STATIC: "",
    CameraMovement.PAN: "pan right",
    CameraMovement.TILT: "tilt up",
    CameraMovement.DOLLY_IN: "zoom in",
    CameraMovement.DOLLY_OUT: "zoom out",
    CameraMovement.TRACKING: "pan right",
    CameraMovement.CRANE: "tilt down",
    CameraMovement.HANDHELD: "",
    CameraMovement.ORBIT: "rotate",
    CameraMovement.ZOOM_IN: "zoom in",
    CameraMovement.ZOOM_OUT: "zoom out",
}


class PikaCompiler(PromptCompiler):
    profile = CapabilityProfile(
        platform="pika",
        display_name="Pika",
        modality="video",
        max_duration_s=10,
        aspect_ratios=("16:9", "9:16", "1:1", "4:5"),
        supports_audio=False,
        supports_negative=True,
        supports_camera_syntax=True,
        supports_seed=True,
        docs_url="https://pika.art/",
        version="1",
    )

    def compile(self, ir: PromptIR) -> CompiledPrompt:
        warnings = self.capability_warnings(ir)

        subject = subjects_phrase(ir) or ir.description
        text = f"{subject}. {setting_phrase(ir)}, {style_phrase(ir)}."

        pika_cam = _PIKA_CAMERA[ir.camera.movement]
        if not pika_cam and ir.camera.movement not in (
            CameraMovement.STATIC,
            CameraMovement.HANDHELD,
        ):
            warnings.append(
                f"pika has no equivalent for camera movement '{ir.camera.movement.value}'"
            )

        params: dict[str, object] = {
            "-ar": ir.constraints.aspect_ratio,
            "-motion": 2,
        }
        if pika_cam:
            params["-camera"] = pika_cam
        if ir.negative:
            params["-neg"] = ", ".join(ir.negative)
        if ir.continuity.seed_hint is not None:
            params["-seed"] = ir.continuity.seed_hint
        return self.finalize(ir, text, params, warnings)


register(PikaCompiler)
