"""Endpoints of backend server 2 (cloud VM).

    GET  /                   service info
    GET  /version            the deployed version, e.g. {"version": "1.1.0"}
    POST /get/resolution     {"image": "<base64>"} -> {"width": 512, "height": 512, ...}
    POST /convert/grayscale  {"image": "<base64>"} -> {"image": "<base64 gray PNG>", ...}

The image can also be sent as a multipart file field called "image" (handy for curl).
"""

import base64
import binascii
import io
import json
import logging
import os

from django.conf import settings
from django.http import HttpRequest, JsonResponse
from django.views.decorators.http import require_GET, require_POST
from PIL import Image, UnidentifiedImageError

logger = logging.getLogger("imagetools")


class BadImageError(ValueError):
    """The request did not contain a readable image."""


def app_version() -> str:
    """The version written by semantic-release (VERSION file) or given by the CD workflow."""
    version = os.environ.get("APP_VERSION")
    if version:
        return version
    version_file = settings.BASE_DIR / "VERSION"
    return version_file.read_text().strip() if version_file.exists() else "unknown"


def read_image(request: HttpRequest) -> Image.Image:
    """Return the image of the request, sent as base64 JSON or as a multipart file."""
    if request.content_type == "application/json":
        try:
            data = json.loads(request.body or b"{}")
        except json.JSONDecodeError as exc:
            raise BadImageError("The body is not valid JSON.") from exc
        encoded = str(data.get("image", ""))
        if encoded.startswith("data:") and "," in encoded:  # also accept a data URL
            encoded = encoded.split(",", 1)[1]
        try:
            raw = base64.b64decode(encoded, validate=True)
        except (binascii.Error, ValueError) as exc:
            raise BadImageError("The image is not valid base64.") from exc
    else:
        upload = request.FILES.get("image")
        if upload is None:
            raise BadImageError("Send the image as JSON {'image': base64} or as a file field.")
        raw = upload.read()
    if not raw:
        raise BadImageError("The image is empty.")
    try:
        image = Image.open(io.BytesIO(raw))
        image.load()
    except (UnidentifiedImageError, OSError) as exc:
        raise BadImageError("The data is not an image.") from exc
    return image


@require_GET
def info(request: HttpRequest) -> JsonResponse:
    return JsonResponse(
        {
            "service": "backend-cloud",
            "version": app_version(),
            "endpoints": ["POST /get/resolution", "POST /convert/grayscale"],
        }
    )


@require_GET
def version(request: HttpRequest) -> JsonResponse:
    return JsonResponse({"version": app_version()})


@require_POST
def get_resolution(request: HttpRequest) -> JsonResponse:
    """Return the width and height of the received image."""
    try:
        image = read_image(request)
    except BadImageError as exc:
        logger.warning("resolution request rejected: %s", exc)
        return JsonResponse({"error": str(exc)}, status=400)
    width, height = image.size
    logger.info("resolution request: %dx%d %s image", width, height, image.format)
    return JsonResponse(
        {"width": width, "height": height, "mode": image.mode, "format": image.format}
    )


@require_POST
def convert_grayscale(request: HttpRequest) -> JsonResponse:
    """Convert the received image to grayscale and send it back as a base64 PNG."""
    try:
        image = read_image(request)
    except BadImageError as exc:
        logger.warning("grayscale request rejected: %s", exc)
        return JsonResponse({"error": str(exc)}, status=400)
    gray = image.convert("L")  # L = one 8-bit channel: 0.299 R + 0.587 G + 0.114 B
    buffer = io.BytesIO()
    gray.save(buffer, format="PNG")
    width, height = gray.size
    logger.info("grayscale request: %dx%d %s image -> grayscale PNG", width, height, image.format)
    return JsonResponse(
        {
            "image": base64.b64encode(buffer.getvalue()).decode(),
            "width": width,
            "height": height,
            "mode": gray.mode,
        }
    )
