"""Golden tests for PromptIR compilers (docs/19 M5 acceptance criteria).

Properties enforced here:
1. Determinism — same IR → byte-identical output.
2. Consistency tokens appear VERBATIM in every platform's output.
3. Capability gaps surface as warnings, never silent drops.
"""

import pytest

import storyforge.promptir.platforms  # noqa: F401  (populate registry)
from storyforge.promptir import PromptIR, get_compiler, list_profiles
from storyforge.promptir.ir import (
    AudioIR,
    CameraAngle,
    CameraIR,
    CameraMovement,
    ConstraintsIR,
    DialogueLine,
    Intent,
    IntExt,
    LightingIR,
    SettingIR,
    ShotSize,
    StyleIR,
    SubjectIR,
    TimeOfDay,
)

ALL_PLATFORMS = ["veo", "kling", "runway", "pika", "luma", "midjourney", "flux", "stable_diffusion"]
VIDEO_PLATFORMS = ["veo", "kling", "runway", "pika", "luma"]
IMAGE_PLATFORMS = ["midjourney", "flux", "stable_diffusion"]

MARA_TOKEN = (
    "woman late 40s, sharp gray eyes, short silver-streaked black hair, "
    "worn charcoal trench coat over navy turtleneck, faded scar through left eyebrow"
)


def canon_ir(duration: float = 8.0) -> PromptIR:
    """Scene 1, Shot 2 of 'The Carrier' — the canonical fixture from the docs."""
    return PromptIR(
        intent=Intent.CINEMATIC,
        description="Mara crouches over the package on her doorstep",
        subjects=[
            SubjectIR(
                ref="character:mara-voss",
                token=MARA_TOKEN,
                action="crouches over a string-tied paper package, looks up slowly",
                emotion="wary",
            )
        ],
        setting=SettingIR(
            token="rain-soaked brownstone doorstep, Port Halden harbor district",
            int_ext=IntExt.EXT,
            time_of_day=TimeOfDay.NIGHT,
            weather="steady rain",
        ),
        camera=CameraIR(
            shot_size=ShotSize.MEDIUM,
            angle=CameraAngle.EYE_LEVEL,
            movement=CameraMovement.DOLLY_IN,
            lens="35mm",
            depth_of_field="shallow",
        ),
        lighting=LightingIR(
            style="noir",
            key="hard sodium streetlight",
            fill="cool blue from flickering shop sign",
            mood="uneasy stillness",
        ),
        style=StyleIR(medium="live_action", aesthetic=["neo-noir", "cinematic"]),
        audio=AudioIR(
            dialogue=[DialogueLine(speaker="Mara Voss", line="No sender. Of course.")],
            sfx=["steady rain", "distant foghorn"],
            music="single low cello note",
        ),
        constraints=ConstraintsIR(duration_s=duration, aspect_ratio="16:9"),
        negative=["text overlays", "watermarks", "extra people"],
    )


def test_all_eight_platforms_registered():
    assert {p.platform for p in list_profiles()} == set(ALL_PLATFORMS)


@pytest.mark.parametrize("platform", ALL_PLATFORMS)
def test_compile_is_deterministic(platform: str):
    a = get_compiler(platform).compile(canon_ir())
    b = get_compiler(platform).compile(canon_ir())
    assert a == b


@pytest.mark.parametrize("platform", ALL_PLATFORMS)
def test_consistency_token_injected_verbatim(platform: str):
    compiled = get_compiler(platform).compile(canon_ir())
    assert MARA_TOKEN in compiled.text, f"{platform} must carry the token verbatim"


@pytest.mark.parametrize("platform", VIDEO_PLATFORMS)
def test_video_platforms_emit_video_kind(platform: str):
    assert get_compiler(platform).compile(canon_ir()).kind == "video"


@pytest.mark.parametrize("platform", IMAGE_PLATFORMS)
def test_image_platforms_warn_about_motion_and_dialogue(platform: str):
    compiled = get_compiler(platform).compile(canon_ir())
    assert compiled.kind == "image"
    assert any("image-only" in w for w in compiled.warnings)


def test_veo_carries_audio_and_dialogue():
    compiled = get_compiler("veo").compile(canon_ir())
    assert "Audio:" in compiled.text
    assert '"No sender. Of course."' in compiled.text
    assert compiled.params["duration_s"] == 8.0


def test_veo_clamps_duration_with_warning():
    compiled = get_compiler("veo").compile(canon_ir(duration=20))
    assert compiled.params["duration_s"] == 8
    assert any("exceeds" in w and "clamped" in w for w in compiled.warnings)


def test_silent_video_platforms_warn_about_audio():
    for platform in ["kling", "runway", "pika", "luma"]:
        compiled = get_compiler(platform).compile(canon_ir())
        assert any("audio" in w.lower() for w in compiled.warnings), platform


def test_kling_negative_prompt_is_a_param():
    compiled = get_compiler("kling").compile(canon_ir())
    assert "text overlays" in compiled.params["negative_prompt"]


def test_runway_drops_negative_with_warning_and_leads_with_camera():
    compiled = get_compiler("runway").compile(canon_ir())
    assert any("negative" in w for w in compiled.warnings)
    assert compiled.text.lower().startswith("slow dolly-in")


def test_pika_uses_flag_params():
    compiled = get_compiler("pika").compile(canon_ir())
    assert compiled.params["-camera"] == "zoom in"
    assert "text overlays" in compiled.params["-neg"]


def test_midjourney_flags_and_no_list():
    compiled = get_compiler("midjourney").compile(canon_ir())
    assert "--ar 16:9" in compiled.text
    assert "--style raw" in compiled.text
    assert "--no text overlays" in compiled.text


def test_stable_diffusion_params_block():
    compiled = get_compiler("stable_diffusion").compile(canon_ir())
    assert compiled.params["width"] == 1344 and compiled.params["height"] == 768
    assert "watermarks" in compiled.params["negative_prompt"]
    assert "masterpiece" in compiled.text


def test_unknown_platform_raises_helpfully():
    with pytest.raises(KeyError, match="no compiler for platform"):
        get_compiler("acme-video-9000")


def test_minimal_ir_compiles_everywhere():
    """An IR with only a description must still compile on every platform."""
    ir = PromptIR(description="a lighthouse keeper waves at a passing ship")
    for platform in ALL_PLATFORMS:
        compiled = get_compiler(platform).compile(ir)
        assert "lighthouse keeper" in compiled.text
