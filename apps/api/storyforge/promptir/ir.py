"""PromptIR v1.0 — the data model.

Spec prose: docs/10-ai-architecture.md §4. Design rules:

* Camera/lighting/timing grammar is **enums** — compilers translate enum values
  into each platform's vocabulary. Free text lives only in tokens, actions, and
  descriptions.
* Consistency tokens arrive verbatim from the story bible and must be injected
  verbatim into output (paraphrase = drift).
* Audio is always present in the IR even for silent platforms — compilers drop
  it with a warning so nothing disappears silently.
"""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, Field

IR_VERSION = "1.0"


class Intent(StrEnum):
    CINEMATIC = "cinematic"
    ANIMATION = "animation"
    REALISTIC = "realistic"
    COMMERCIAL = "commercial"
    DOCUMENTARY = "documentary"


class ShotSize(StrEnum):
    EXTREME_WIDE = "extreme_wide"
    WIDE = "wide"
    FULL = "full"
    MEDIUM = "medium"
    CLOSE_UP = "close_up"
    EXTREME_CLOSE_UP = "extreme_close_up"


class CameraAngle(StrEnum):
    EYE_LEVEL = "eye_level"
    LOW = "low"
    HIGH = "high"
    OVERHEAD = "overhead"
    DUTCH = "dutch"
    POV = "pov"


class CameraMovement(StrEnum):
    STATIC = "static"
    PAN = "pan"
    TILT = "tilt"
    DOLLY_IN = "dolly_in"
    DOLLY_OUT = "dolly_out"
    TRACKING = "tracking"
    CRANE = "crane"
    HANDHELD = "handheld"
    ORBIT = "orbit"
    ZOOM_IN = "zoom_in"
    ZOOM_OUT = "zoom_out"


class IntExt(StrEnum):
    INT = "int"
    EXT = "ext"


class TimeOfDay(StrEnum):
    DAWN = "dawn"
    DAY = "day"
    DUSK = "dusk"
    NIGHT = "night"


class SubjectIR(BaseModel):
    """One subject in the shot — usually a character from the bible."""

    ref: str = ""  # graph reference, e.g. "character:mara-voss"
    token: str = ""  # canonical visual descriptor — injected VERBATIM
    action: str = ""  # what they do in this shot
    emotion: str = ""


class SettingIR(BaseModel):
    token: str = ""  # canonical location descriptor (world_entities.visual_token)
    int_ext: IntExt = IntExt.EXT
    time_of_day: TimeOfDay = TimeOfDay.DAY
    weather: str = ""


class CameraIR(BaseModel):
    shot_size: ShotSize = ShotSize.MEDIUM
    angle: CameraAngle = CameraAngle.EYE_LEVEL
    movement: CameraMovement = CameraMovement.STATIC
    lens: str = ""  # "35mm", "85mm", "anamorphic"
    depth_of_field: str = ""  # "shallow", "deep"


class LightingIR(BaseModel):
    style: str = ""  # "noir", "golden hour", "high-key"
    key: str = ""  # key light description
    fill: str = ""
    mood: str = ""


class StyleIR(BaseModel):
    medium: str = "live_action"  # live_action | 3d_animation | 2d_animation | anime | stop_motion
    aesthetic: list[str] = Field(default_factory=list)  # ["neo-noir", "cinematic"]
    palette: list[str] = Field(default_factory=list)


class DialogueLine(BaseModel):
    speaker: str
    line: str
    delivery: str = ""  # "whispered", "shouted over rain"


class AudioIR(BaseModel):
    dialogue: list[DialogueLine] = Field(default_factory=list)
    sfx: list[str] = Field(default_factory=list)
    music: str = ""
    ambience: str = ""

    @property
    def is_empty(self) -> bool:
        return not (self.dialogue or self.sfx or self.music or self.ambience)


class ConstraintsIR(BaseModel):
    duration_s: float = 8.0
    aspect_ratio: str = "16:9"
    resolution: str = "1080p"
    fps: int | None = None


class ContinuityIR(BaseModel):
    prev_shot_id: str = ""
    seed_hint: int | None = None
    notes: str = ""


class PromptIR(BaseModel):
    """A complete platform-neutral specification of one shot."""

    version: str = IR_VERSION
    intent: Intent = Intent.CINEMATIC
    description: str = ""  # one-line summary of the shot
    subjects: list[SubjectIR] = Field(default_factory=list)
    setting: SettingIR = Field(default_factory=SettingIR)
    camera: CameraIR = Field(default_factory=CameraIR)
    lighting: LightingIR = Field(default_factory=LightingIR)
    style: StyleIR = Field(default_factory=StyleIR)
    audio: AudioIR = Field(default_factory=AudioIR)
    constraints: ConstraintsIR = Field(default_factory=ConstraintsIR)
    negative: list[str] = Field(default_factory=list)
    continuity: ContinuityIR = Field(default_factory=ContinuityIR)
