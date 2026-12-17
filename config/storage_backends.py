import os

import requests
from django.core.files.base import ContentFile
from django.core.files.storage import Storage
from django.core.exceptions import ImproperlyConfigured


class ImageKitStorage(Storage):
    upload_url = "https://upload.imagekit.io/api/v1/files/upload"

    def __init__(self):
        self.private_key = os.environ.get("IMAGEKIT_PRIVATE_KEY", "")
        self.url_endpoint = os.environ.get("IMAGEKIT_URL_ENDPOINT", "").rstrip("/")
        self.folder = os.environ.get("IMAGEKIT_FOLDER", "/nacos-connect").strip()
        if not self.private_key or not self.url_endpoint:
            raise ImproperlyConfigured(
                "IMAGEKIT_PRIVATE_KEY and IMAGEKIT_URL_ENDPOINT are required "
                "when ImageKit storage is enabled."
            )

    def _save(self, name, content):
        try:
            response = requests.post(
                self.upload_url,
                auth=(self.private_key, ""),
                data={"fileName": os.path.basename(name), "folder": self.folder},
                files={"file": (os.path.basename(name), content.read())},
                timeout=120,
            )
        except requests.RequestException as exc:
            raise IOError(f"ImageKit upload request failed: {exc}") from exc
        if not response.ok:
            raise IOError(f"ImageKit upload failed ({response.status_code}): {response.text[:500]}")
        try:
            payload = response.json()
        except requests.exceptions.JSONDecodeError as exc:
            raise IOError("ImageKit upload returned an invalid response.") from exc
        file_id = payload.get("fileId")
        file_path = (payload.get("filePath") or payload.get("name") or "").lstrip("/")
        if not file_id or not file_path:
            raise IOError("ImageKit upload response did not include fileId and filePath.")
        return f"{file_id}|{file_path}"

    def url(self, name):
        file_path = name.split("|", 1)[1] if "|" in name else name
        return f"{self.url_endpoint}/{file_path.lstrip('/')}"

    def exists(self, name):
        return False

    def delete(self, name):
        if "|" not in name:
            return
        file_id = name.split("|", 1)[0]
        requests.delete(
            f"https://api.imagekit.io/v1/files/{file_id}",
            auth=(self.private_key, ""),
            timeout=30,
        )

    def _open(self, name, mode="rb"):
        response = requests.get(self.url(name), timeout=60)
        response.raise_for_status()
        return ContentFile(response.content, name=name)

