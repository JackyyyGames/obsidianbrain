import os
import subprocess
import requests

BRAIN_URL = os.getenv("BRAIN_URL", "https://brain.kimuserver.com")
NEXTCLOUD_CONTAINER = os.getenv("NEXTCLOUD_CONTAINER", "nextcloud_app")
NEXTCLOUD_SCAN_PATH = os.getenv("NEXTCLOUD_SCAN_PATH", "Jackyyy/files/Brain")


def _post(endpoint: str, payload: dict):
    url = f"{BRAIN_URL.rstrip('/')}/{endpoint.lstrip('/')}"
    response = requests.post(url, json=payload, timeout=30)
    response.raise_for_status()
    return response.json()


def scan_nextcloud():
    subprocess.run(
        [
            "docker", "exec", "-u", "www-data",
            NEXTCLOUD_CONTAINER,
            "php", "occ", "files:scan",
            f"--path={NEXTCLOUD_SCAN_PATH}",
        ],
        check=False,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def list_directory(path: str = "/"):
    return _post("/list_directory", {
        "path": path,
        "prettyPrint": True
    })


def search_notes(query: str, limit: int = 5):
    return _post("/search_notes", {
        "query": query,
        "limit": limit,
        "searchContent": True,
        "searchFrontmatter": True,
        "prettyPrint": True
    })


def read_note(path: str):
    return _post("/read_note", {
        "path": path,
        "prettyPrint": True
    })


def write_note(path: str, content: str, mode: str = "overwrite"):
    result = _post("/write_note", {
        "path": path,
        "content": content,
        "mode": mode
    })
    scan_nextcloud()
    return result

def patch_note(path: str, old_string: str, new_string: str, replace_all: bool = False):
    result = _post("/patch_note", {
        "path": path,
        "oldString": old_string,
        "newString": new_string,
        "replaceAll": replace_all
    })
    scan_nextcloud()
    return result
