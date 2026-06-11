"""PromptIR — the platform-neutral scene intermediate representation.

This package is the stable kernel of StoryForge (docs/10 §4–5): it depends on
nothing but Pydantic and may be vendored by other tools. The flow is

    creative graph ──▶ PromptIR document ──▶ platform compiler ──▶ paste-ready prompt

Import side effect note: compilers self-register; import
`storyforge.promptir.platforms` to populate the registry.
"""

from storyforge.promptir.compiler import (
    CapabilityProfile,
    CompiledPrompt,
    PromptCompiler,
    get_compiler,
    list_profiles,
    register,
)
from storyforge.promptir.ir import IR_VERSION, PromptIR

__all__ = [
    "IR_VERSION",
    "PromptIR",
    "PromptCompiler",
    "CompiledPrompt",
    "CapabilityProfile",
    "register",
    "get_compiler",
    "list_profiles",
]
