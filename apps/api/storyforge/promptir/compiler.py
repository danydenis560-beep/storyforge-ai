"""Compiler base class, capability profiles, registry, and shared phrase helpers.

A compiler is deterministic: same IR + same compiler version → byte-identical
output (golden-tested). Anything the platform can't express becomes a warning,
never a silent drop (docs/19 §M5 AC).
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel, Field

from storyforge.promptir.ir import CameraMovement, PromptIR, ShotSize

COMPILER_API_VERSION = "1"


class CapabilityProfile(BaseModel):
    platform: str
    display_name: str = ""
    modality: str = "video"  # video | image
    max_duration_s: float | None = None
    aspect_ratios: tuple[str, ...] = ("16:9",)
    supports_audio: bool = False
    supports_negative: bool = False
    supports_camera_syntax: bool = True
    supports_seed: bool = False
    docs_url: str = ""
    version: str = "1"  # bump when the dialect changes → enables batch recompile


class CompiledPrompt(BaseModel):
    platform: str
    kind: str  # video | image
    text: str
    params: dict[str, Any] = Field(default_factory=dict)
    warnings: list[str] = Field(default_factory=list)
    ir_version: str = "1.0"
    compiler_version: str = ""


class PromptCompiler(ABC):
    profile: CapabilityProfile

    @abstractmethod
    def compile(self, ir: PromptIR) -> CompiledPrompt: ...

    # ── shared capability checking ───────────────────────────────────────────
    def capability_warnings(self, ir: PromptIR) -> list[str]:
        """Standard warnings every compiler should start from."""
        w: list[str] = []
        p = self.profile
        if p.max_duration_s is not None and ir.constraints.duration_s > p.max_duration_s:
            w.append(
                f"duration {ir.constraints.duration_s:g}s exceeds {p.platform} max "
                f"{p.max_duration_s:g}s — clamped"
            )
        if not p.supports_audio and not ir.audio.is_empty and p.modality == "video":
            w.append(f"{p.platform} does not generate audio: dialogue/sfx/music cues omitted")
        if not p.supports_negative and ir.negative:
            w.append(
                f"{p.platform} has no negative prompt: "
                f"avoid-list dropped ({len(ir.negative)} items)"
            )
        has_motion = ir.camera.movement != CameraMovement.STATIC
        if p.modality == "image" and (ir.audio.dialogue or has_motion):
            w.append(f"{p.platform} is image-only: motion and dialogue omitted")
        if ir.constraints.aspect_ratio not in p.aspect_ratios:
            w.append(
                f"aspect ratio {ir.constraints.aspect_ratio} unsupported on {p.platform} "
                f"(supported: {', '.join(p.aspect_ratios)})"
            )
        return w

    def clamped_duration(self, ir: PromptIR) -> float:
        if self.profile.max_duration_s is None:
            return ir.constraints.duration_s
        return min(ir.constraints.duration_s, self.profile.max_duration_s)

    def finalize(
        self, ir: PromptIR, text: str, params: dict[str, Any], warnings: list[str]
    ) -> CompiledPrompt:
        return CompiledPrompt(
            platform=self.profile.platform,
            kind=self.profile.modality,
            text=" ".join(text.split()),  # normalize whitespace, keep determinism
            params=params,
            warnings=warnings,
            ir_version=ir.version,
            compiler_version=f"{self.profile.platform}/{self.profile.version}+api{COMPILER_API_VERSION}",
        )


# ── Registry ─────────────────────────────────────────────────────────────────
_REGISTRY: dict[str, PromptCompiler] = {}


def register(cls: type[PromptCompiler]) -> type[PromptCompiler]:
    """Class decorator/call: instantiate and register a compiler by platform name."""
    instance = cls()
    _REGISTRY[instance.profile.platform] = instance
    return cls


def get_compiler(platform: str) -> PromptCompiler:
    try:
        return _REGISTRY[platform]
    except KeyError:
        known = ", ".join(sorted(_REGISTRY))
        known = known or "(none registered — import storyforge.promptir.platforms)"
        raise KeyError(f"no compiler for platform '{platform}'; known: {known}") from None


def list_profiles() -> list[CapabilityProfile]:
    return [c.profile for _, c in sorted(_REGISTRY.items())]


# ── Shared phrase helpers (compilers compose these) ──────────────────────────
_SHOT_SIZE_PHRASE: dict[ShotSize, str] = {
    ShotSize.EXTREME_WIDE: "extreme wide shot",
    ShotSize.WIDE: "wide shot",
    ShotSize.FULL: "full shot",
    ShotSize.MEDIUM: "medium shot",
    ShotSize.CLOSE_UP: "close-up",
    ShotSize.EXTREME_CLOSE_UP: "extreme close-up",
}

_MOVEMENT_PHRASE: dict[CameraMovement, str] = {
    CameraMovement.STATIC: "static camera",
    CameraMovement.PAN: "smooth pan",
    CameraMovement.TILT: "tilt",
    CameraMovement.DOLLY_IN: "slow dolly-in",
    CameraMovement.DOLLY_OUT: "slow dolly-out",
    CameraMovement.TRACKING: "tracking shot",
    CameraMovement.CRANE: "crane shot",
    CameraMovement.HANDHELD: "handheld camera",
    CameraMovement.ORBIT: "orbiting camera",
    CameraMovement.ZOOM_IN: "slow zoom-in",
    CameraMovement.ZOOM_OUT: "slow zoom-out",
}


def shot_size_phrase(ir: PromptIR) -> str:
    return _SHOT_SIZE_PHRASE[ir.camera.shot_size]


def movement_phrase(ir: PromptIR) -> str:
    return _MOVEMENT_PHRASE[ir.camera.movement]


def camera_phrase(ir: PromptIR) -> str:
    """e.g. 'slow dolly-in from medium shot, eye level, 35mm, shallow depth of field'"""
    parts = [movement_phrase(ir), shot_size_phrase(ir)]
    if ir.camera.angle.value != "eye_level":
        parts.append(f"{ir.camera.angle.value.replace('_', ' ')} angle")
    if ir.camera.lens:
        parts.append(ir.camera.lens)
    if ir.camera.depth_of_field:
        parts.append(f"{ir.camera.depth_of_field} depth of field")
    return ", ".join(parts)


def subjects_phrase(ir: PromptIR) -> str:
    """Tokens injected verbatim; actions appended. The consistency contract lives here."""
    rendered = []
    for s in ir.subjects:
        bits = [b for b in (s.token, s.action) if b]
        if s.emotion:
            bits.append(f"({s.emotion})")
        if len(bits) > 1:
            rendered.append(" — ".join([bits[0], ", ".join(bits[1:])]))
        elif bits:
            rendered.append(bits[0])
    return "; ".join(rendered)


def setting_phrase(ir: PromptIR) -> str:
    s = ir.setting
    bits = [
        f"{s.int_ext.value.upper()}:" if s.token else "",
        s.token,
        s.time_of_day.value,
        s.weather,
    ]
    return " ".join(b for b in bits if b).strip()


def lighting_phrase(ir: PromptIR) -> str:
    li = ir.lighting
    bits = [
        li.style and f"{li.style} lighting",
        li.key and f"key: {li.key}",
        li.fill and f"fill: {li.fill}",
        li.mood and f"mood: {li.mood}",
    ]
    return ", ".join(b for b in bits if b)


def style_phrase(ir: PromptIR) -> str:
    bits = [ir.style.medium.replace("_", " "), *ir.style.aesthetic]
    if ir.style.palette:
        bits.append("palette: " + ", ".join(ir.style.palette))
    return ", ".join(b for b in bits if b)


def audio_phrase(ir: PromptIR) -> str:
    """For audio-capable platforms (Veo): one 'Audio:' clause + quoted dialogue."""
    a = ir.audio
    cues = [*a.sfx]
    if a.ambience:
        cues.append(a.ambience)
    if a.music:
        cues.append(a.music)
    out = f"Audio: {', '.join(cues)}." if cues else ""
    for d in a.dialogue:
        delivery = f", {d.delivery}" if d.delivery else ""
        out += f' {d.speaker}{delivery}: "{d.line}"'
    return out.strip()
