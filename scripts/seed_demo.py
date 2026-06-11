"""Seed the canonical demo project — "The Carrier" (docs worked example).

Usage (after `make infra && make migrate`):
    cd apps/api && python ../../scripts/seed_demo.py

Creates demo@storyforge.dev / carrier-demo-2026 with one project ready to
compile: story, Mara Voss + cast, episode 1, scene 1 "The Doorstep" with 3 shots.
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "apps" / "api"))

from sqlalchemy import select  # noqa: E402
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine  # noqa: E402

from storyforge.core.config import get_settings  # noqa: E402
from storyforge.core.security import hash_password  # noqa: E402
from storyforge.db.models import (  # noqa: E402
    Character,
    Episode,
    Project,
    Scene,
    Shot,
    Story,
    StoryBible,
    User,
    WorldEntity,
)
from storyforge.engines.character import AppearanceSpec, build_consistency_token  # noqa: E402

DEMO_EMAIL = "demo@storyforge.dev"


async def main() -> None:
    engine = create_async_engine(get_settings().database_url)
    async with async_sessionmaker(engine, expire_on_commit=False)() as s:
        if await s.scalar(select(User.id).where(User.email == DEMO_EMAIL)):
            print("demo user already exists — nothing to do")
            return

        user = User(email=DEMO_EMAIL, password_hash=hash_password("carrier-demo-2026"),
                    display_name="Demo Creator")
        s.add(user)
        await s.flush()

        project = Project(owner_id=user.id, title="The Carrier", genre="mystery",
                          format="series",
                          description="A detective discovers a mysterious package.",
                          settings={"aspect_ratio": "16:9", "aesthetic": ["neo-noir", "cinematic"]})
        s.add(project)
        await s.flush()

        story = Story(
            project_id=project.id, title="The Carrier",
            logline=("When a package with no sender appears on her doorstep, a disgraced "
                     "detective must deliver it across a city that wants them both to disappear."),
            synopsis=("Port Halden, present day. Ex-detective Mara Voss finds a string-tied "
                      "paper package on her doorstep — no sender, no postage, her name in a "
                      "hand she buried three years ago."),
            genre="mystery", themes=["guilt", "identity", "who watches the couriers"],
            tone="neo-noir, rain-soaked, slow-burn", structure="episodic",
            source_idea="A story about a detective who discovers a mysterious package.",
        )
        s.add(story)
        await s.flush()

        mara_appearance = AppearanceSpec(
            descriptor="woman late 40s", face="sharp gray eyes",
            hair="short silver-streaked black hair", build="wiry, upright posture",
            clothing="worn charcoal trench coat over navy turtleneck",
            distinguishing_marks="faded scar through left eyebrow",
        )
        mara = Character(
            project_id=project.id, name="Mara Voss", role="protagonist", age="47",
            background="Port Halden PD detective for nineteen years until the Aldermoor case.",
            personality={"traits": ["dry", "methodical", "guilt-driven"],
                         "speech_style": "short declaratives, harbor slang"},
            appearance=mara_appearance.model_dump(),
            voice_profile={"pitch": "low", "pace": "measured", "accent": "harbor"},
            consistency_token=build_consistency_token(mara_appearance),
        )
        s.add(mara)

        doorstep = WorldEntity(
            project_id=project.id, kind="building", name="Voss brownstone",
            description="Mara's walk-up above the harbor",
            visual_token="rain-soaked brownstone doorstep, Port Halden harbor district",
        )
        s.add_all([doorstep])
        await s.flush()

        ep1 = Episode(story_id=story.id, number=1, title="Signed, Unknown",
                      synopsis="The package arrives. Mara breaks her own rule and picks it up.")
        s.add(ep1)
        await s.flush()

        scene1 = Scene(
            episode_id=ep1.id, number=1, title="The Doorstep",
            description="Mara finds the package on her rain-soaked doorstep",
            location_id=doorstep.id, int_ext="ext", time_of_day="night",
            weather="steady rain", mood="uneasy stillness", visual_style="noir",
            sound_design="steady rain, distant foghorn", character_ids=[mara.id],
            script='MARA (whisper): "No sender. Of course."',
        )
        s.add(scene1)
        await s.flush()

        s.add_all([
            Shot(scene_id=scene1.id, number=1, description="empty street, one lit doorway",
                 shot_size="wide", angle="high", movement="static", duration_s=6),
            Shot(scene_id=scene1.id, number=2,
                 description="crouches over a string-tied paper package, looks up slowly",
                 shot_size="medium", angle="eye_level", movement="dolly_in", duration_s=8,
                 dialogue="Mara Voss: No sender. Of course."),
            Shot(scene_id=scene1.id, number=3,
                 description="the package: brown paper, knotted string, no postage",
                 shot_size="extreme_close_up", angle="overhead", movement="static",
                 duration_s=4),
        ])
        s.add(StoryBible(story_id=story.id, version=1, created_by=user.id, content={
            "canon_facts": ["The package is never opened on screen (season 1).",
                            "It rains in every exterior scene."],
            "terminology": {"package": "never 'crate' or 'box'"},
        }))
        await s.commit()
        print(f"Seeded '{project.title}' — login {DEMO_EMAIL} / carrier-demo-2026")
        print(f"Try: POST /api/v1/scenes/{scene1.id}/prompts/compile "
              '{"platforms": ["veo", "kling", "midjourney"]}')
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
