"""Smoke test: unified edit model handles both txt2img and reference-image edit.

Builds a FluxPipeline (which now loads Flux2KleinEdit) and verifies:
  1. txt2img path (no reference images) returns valid PNG bytes.
  2. (optional) edit path (reference image + strength) returns valid PNG bytes.

When image_paths is falsy, Flux2KleinEdit's reference conditioning is a no-op,
so the same pipeline yields pure txt2img — this is the basis of the unified
edit-model approach.

Run (txt2img only):
  uv run python backend/tests/smoke_reference_image.py <model_dir>

Run (txt2img + edit):
  uv run python backend/tests/smoke_reference_image.py <model_dir> <reference_image_path>
"""
from __future__ import annotations

import sys

from backend.pipeline import FluxPipeline, PipelineConfig

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"

PROMPT = "A serene mountain lake at dawn, soft mist, photorealistic."
SEED = 42
STEPS = 4
H = W = 512


def main() -> int:
    if len(sys.argv) < 2:
        print("usage: smoke_reference_image.py <model_dir> [reference_image_path]", file=sys.stderr)
        return 2
    model_dir = sys.argv[1]
    reference_path = sys.argv[2] if len(sys.argv) > 2 else None

    print(f"Building FluxPipeline(bonsai-ternary-mlx, baked_model_path={model_dir})...", flush=True)
    pipe = FluxPipeline(
        PipelineConfig(
            backend="bonsai-ternary-mlx",
            baked_model_path=model_dir,
            te_4bit=True,
            evict_text_encoder=True,
        )
    )

    print("Generating txt2img (no reference)...", flush=True)
    png = pipe.generate_png(prompt=PROMPT, seed=SEED, steps=STEPS, height=H, width=W)
    assert png.startswith(PNG_MAGIC), "txt2img output is not a valid PNG"
    print(f"  txt2img OK: {len(png)} bytes, peak={pipe.last_peak_memory_mb:.1f} MB", flush=True)

    if reference_path is not None:
        print(f"Generating edit (reference={reference_path}, strength=0.65)...", flush=True)
        png_edit = pipe.generate_png(
            prompt=PROMPT,
            seed=SEED,
            steps=STEPS,
            height=H,
            width=W,
            image_paths=[reference_path],
            image_strength=0.65,
        )
        assert png_edit.startswith(PNG_MAGIC), "edit output is not a valid PNG"
        print(f"  edit OK: {len(png_edit)} bytes, peak={pipe.last_peak_memory_mb:.1f} MB", flush=True)

    print("SMOKE PASS", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
