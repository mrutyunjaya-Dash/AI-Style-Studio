from pathlib import Path
from threading import Lock
from uuid import uuid4

import torch
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from ai_engine.pipeline import StyleDiffusionPipeline
from nst.engine import NeuralStyleTransfer


# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

OUTPUT_DIR = BASE_DIR / "output"

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True,
)


# ============================================================
# FASTAPI APPLICATION
# ============================================================

app = FastAPI(
    title="AI Style Studio API",
    description=(
        "AI-powered image style transfer "
        "and reference-based image generation API."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# ENGINE STATE
# ============================================================

_nst_engine = None
_style_engine = None

_generation_lock = Lock()


# ============================================================
# SUPPORTED IMAGE TYPES
# ============================================================

ALLOWED_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp",
}


# ============================================================
# ENGINE LOADERS
# ============================================================

def get_nst_engine() -> NeuralStyleTransfer:
    global _nst_engine

    if _nst_engine is None:

        device = torch.device(
            "cuda"
            if torch.cuda.is_available()
            else "cpu"
        )

        print()
        print("=" * 60)
        print("INITIALIZING NST ENGINE")
        print("=" * 60)
        print(f"Device: {device}")

        _nst_engine = NeuralStyleTransfer(
            device=device
        )

        print("NST engine ready.")
        print("=" * 60)

    return _nst_engine


def get_style_engine() -> StyleDiffusionPipeline:
    global _style_engine

    if _style_engine is None:

        print()
        print("=" * 60)
        print("INITIALIZING AI STYLE ENGINE")
        print("=" * 60)

        _style_engine = StyleDiffusionPipeline()

        print("AI style engine ready.")
        print("=" * 60)

    return _style_engine


# ============================================================
# FILE HANDLING
# ============================================================

def save_upload(
    upload: UploadFile,
    directory: Path,
) -> Path:

    directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    extension = Path(
        upload.filename or ""
    ).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:

        raise HTTPException(
            status_code=400,
            detail=(
                "Unsupported image format. "
                "Use JPG, JPEG, PNG, or WEBP."
            ),
        )

    file_path = (
        directory
        / f"{uuid4().hex}{extension}"
    )

    try:

        with file_path.open("wb") as file:

            file.write(
                upload.file.read()
            )

    finally:

        upload.file.close()

    return file_path


# ============================================================
# ROOT
# ============================================================

@app.get("/")
def root():

    return {
        "name": "AI Style Studio API",
        "status": "running",
        "version": "1.0.0",
    }


# ============================================================
# HEALTH CHECK
# ============================================================

@app.get("/health")
def health():

    cuda_available = torch.cuda.is_available()

    return {
        "status": "healthy",
        "cuda_available": cuda_available,
        "device": (
            "cuda"
            if cuda_available
            else "cpu"
        ),
    }


# ============================================================
# CLASSICAL NST ENDPOINT
# ============================================================

@app.post("/api/nst/generate")
def generate_nst(
    content_image: UploadFile = File(...),
    style_image: UploadFile = File(...),
):

    request_id = uuid4().hex

    request_directory = (
        OUTPUT_DIR
        / "requests"
        / request_id
    )

    try:

        # ----------------------------------------------------
        # Save uploaded content image
        # ----------------------------------------------------

        content_path = save_upload(
            content_image,
            request_directory / "content",
        )

        # ----------------------------------------------------
        # Save uploaded style image
        # ----------------------------------------------------

        style_path = save_upload(
            style_image,
            request_directory / "style",
        )

        # ----------------------------------------------------
        # Output
        # ----------------------------------------------------

        output_path = (
            OUTPUT_DIR
            / f"nst_{request_id}.png"
        )

        # ----------------------------------------------------
        # Load/reuse NST engine
        # ----------------------------------------------------

        engine = get_nst_engine()

        print()
        print("=" * 60)
        print(
            f"STARTING NST REQUEST: {request_id}"
        )
        print("=" * 60)

        # ----------------------------------------------------
        # Generate
        # ----------------------------------------------------

        with _generation_lock:

            engine.generate(
                content_path=content_path,
                style_path=style_path,
                output_path=output_path,
            )

        print("NST generation completed.")

        # ----------------------------------------------------
        # Return image
        # ----------------------------------------------------

        return FileResponse(
            path=output_path,
            media_type="image/png",
            filename="styled_image.png",
        )

    except HTTPException:
        raise

    except Exception as exc:

        print(
            f"NST generation failed: {exc}"
        )

        raise HTTPException(
            status_code=500,
            detail="NST image generation failed.",
        ) from exc


# ============================================================
# MODERN AI STYLE ENDPOINT
# ============================================================

@app.post("/api/style/generate")
def generate_ai_style(
    content_image: UploadFile = File(...),

    reference_image: UploadFile = File(...),

    prompt: str = Form(
        (
            "a detailed artistic portrait, "
            "preserving the subject and composition, "
            "rendered in the visual style of the "
            "reference image"
        )
    ),

    negative_prompt: str = Form(
        (
            "low quality, blurry, distorted, "
            "deformed, bad anatomy, artifacts, "
            "extra face, duplicate person, "
            "text, watermark"
        )
    ),

    style_strength: float = Form(
        0.45
    ),

    strength: float = Form(
        0.40
    ),

    guidance_scale: float = Form(
        7.0
    ),

    steps: int = Form(
        30
    ),

    seed: int = Form(
        42
    ),
):

    # ========================================================
    # VALIDATION
    # ========================================================

    if not 0.0 <= style_strength <= 1.0:

        raise HTTPException(
            status_code=400,
            detail=(
                "style_strength must be "
                "between 0 and 1."
            ),
        )

    if not 0.0 <= strength <= 1.0:

        raise HTTPException(
            status_code=400,
            detail=(
                "strength must be "
                "between 0 and 1."
            ),
        )

    if guidance_scale <= 0:

        raise HTTPException(
            status_code=400,
            detail=(
                "guidance_scale must be "
                "greater than 0."
            ),
        )

    if not 1 <= steps <= 100:

        raise HTTPException(
            status_code=400,
            detail=(
                "steps must be "
                "between 1 and 100."
            ),
        )

    if not 0 <= seed <= 2**32 - 1:

        raise HTTPException(
            status_code=400,
            detail=(
                "seed must be between "
                "0 and 4294967295."
            ),
        )

    # ========================================================
    # REQUEST ID
    # ========================================================

    request_id = uuid4().hex

    request_directory = (
        OUTPUT_DIR
        / "requests"
        / request_id
    )

    try:

        # ====================================================
        # SAVE CONTENT IMAGE
        # ====================================================

        content_path = save_upload(
            content_image,
            request_directory / "content",
        )

        # ====================================================
        # SAVE REFERENCE IMAGE
        # ====================================================

        reference_path = save_upload(
            reference_image,
            request_directory / "reference",
        )

        # ====================================================
        # OUTPUT
        # ====================================================

        output_path = (
            OUTPUT_DIR
            / f"style_{request_id}.png"
        )

        # ====================================================
        # LOAD/REUSE AI ENGINE
        # ====================================================

        engine = get_style_engine()

        print()
        print("=" * 60)
        print(
            f"STARTING AI STYLE REQUEST: {request_id}"
        )
        print("=" * 60)

        print(
            f"Style strength : {style_strength}"
        )

        print(
            f"Strength       : {strength}"
        )

        print(
            f"Guidance scale : {guidance_scale}"
        )

        print(
            f"Steps          : {steps}"
        )

        print(
            f"Seed           : {seed}"
        )

        print("=" * 60)

        # ====================================================
        # GENERATE
        # ====================================================

        with _generation_lock:

            engine.generate(
                content_path=content_path,
                reference_path=reference_path,
                output_path=output_path,
                prompt=prompt,
                negative_prompt=negative_prompt,
                style_scale=style_strength,
                strength=strength,
                guidance_scale=guidance_scale,
                steps=steps,
                seed=seed,
            )

        print(
            "AI style generation completed."
        )

        # ====================================================
        # RETURN GENERATED IMAGE
        # ====================================================

        return FileResponse(
            path=output_path,
            media_type="image/png",
            filename="ai_styled_image.png",
        )

    except HTTPException:
        raise

    except Exception as exc:

        print(
            f"AI style generation failed: {exc}"
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "AI style generation failed."
            ),
        ) from exc