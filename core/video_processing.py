import json
import os
import shutil
import subprocess
import tempfile

from django.core.files.uploadedfile import SimpleUploadedFile
from imageio_ffmpeg import get_ffmpeg_exe


# Aim below the 25 MB hard limit, leaving room for container overhead.
TARGET_BYTES = 24 * 1024 * 1024
MAX_BYTES = 25 * 1024 * 1024


def _duration(path):
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        ffmpeg = get_ffmpeg_exe()
        sibling = os.path.join(os.path.dirname(ffmpeg), "ffprobe.exe")
        if os.path.isfile(sibling):
            ffprobe = sibling
    if not ffprobe:
        return None
    try:
        result = subprocess.run(
            [ffprobe, "-v", "error", "-show_entries", "format=duration",
             "-of", "json", path],
            capture_output=True, text=True, check=True,
        )
        return float(json.loads(result.stdout)["format"]["duration"])
    except (subprocess.SubprocessError, ValueError, KeyError, json.JSONDecodeError):
        return None


def compress_video(upload):
    suffix = os.path.splitext(upload.name)[1].lower() or ".mp4"
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as source:
        for chunk in upload.chunks():
            source.write(chunk)
        source_path = source.name

    output_fd, output_path = tempfile.mkstemp(suffix=".mp4")
    os.close(output_fd)
    ffmpeg = get_ffmpeg_exe()
    duration = _duration(source_path)
    if duration and duration > 0:
        video_kbps = max(50, int((TARGET_BYTES * 8 / duration / 1000) - 96))
    else:
        video_kbps = 700

    pass_log = tempfile.mktemp(prefix="nacos_ffmpeg_")
    try:
        for pass_number in (1, 2):
            command = [
                ffmpeg, "-y", "-i", source_path, "-c:v", "libx264",
                "-b:v", f"{video_kbps}k", "-pass", str(pass_number),
                "-passlogfile", pass_log,
            ]
            if pass_number == 1:
                command += ["-vf", "scale=min(1280\\,iw):min(1280\\,ih):force_original_aspect_ratio=decrease",
                            "-pix_fmt", "yuv420p", "-an", "-f", "null", os.devnull]
            else:
                command += ["-vf", "scale=min(1280\\,iw):min(1280\\,ih):force_original_aspect_ratio=decrease",
                            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k",
                            "-movflags", "+faststart", output_path]
            subprocess.run(command, capture_output=True, check=True)
        if not os.path.isfile(output_path) or os.path.getsize(output_path) == 0:
            return None
        if os.path.getsize(output_path) > MAX_BYTES:
            return None
        with open(output_path, "rb") as output:
            return SimpleUploadedFile(
                os.path.splitext(upload.name)[0] + ".mp4",
                output.read(),
                content_type="video/mp4",
            )
    except subprocess.SubprocessError as exc:
        stderr = getattr(exc, "stderr", "") or ""
        if isinstance(stderr, bytes):
            stderr = stderr.decode("utf-8", "replace")
        detail = " ".join(stderr.split())[:500]
        raise RuntimeError(f"Video processing failed. {detail or str(exc)}") from exc
    except OSError as exc:
        raise RuntimeError(f"Video processing could not access a temporary file: {exc}") from exc
    finally:
        for path in (source_path, output_path):
            try:
                os.unlink(path)
            except OSError:
                pass
        for path in (pass_log, pass_log + "-0.log", pass_log + "-1.log"):
            try:
                os.unlink(path)
            except OSError:
                pass
