"""App boots and serves health + public compiler endpoints without DB or keys."""

from fastapi.testclient import TestClient

from storyforge.main import app

client = TestClient(app)


def test_healthz():
    r = client.get("/healthz")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_platform_profiles_public():
    r = client.get("/api/v1/promptir/platforms")
    assert r.status_code == 200
    platforms = {p["platform"] for p in r.json()}
    assert {
        "veo",
        "kling",
        "runway",
        "pika",
        "luma",
        "midjourney",
        "flux",
        "stable_diffusion",
    } <= platforms


def test_raw_ir_compile_endpoint():
    ir = {"description": "a lighthouse in a storm", "constraints": {"duration_s": 6}}
    r = client.post("/api/v1/promptir/compile", json={"ir": ir, "platforms": ["veo", "kling"]})
    assert r.status_code == 200
    body = r.json()
    assert len(body) == 2
    assert all("lighthouse" in item["content"] for item in body)


def test_unknown_platform_is_400_problem_json():
    r = client.post(
        "/api/v1/promptir/compile",
        json={"ir": {"description": "x"}, "platforms": ["definitely-not-real"]},
    )
    assert r.status_code == 400
    assert r.headers["content-type"].startswith("application/problem+json")


def test_auth_required_is_problem_json():
    r = client.get("/api/v1/projects")
    assert r.status_code == 401
    assert r.json()["type"].endswith("/unauthorized")
