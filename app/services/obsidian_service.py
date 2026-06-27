import subprocess
import requests
from app.core.config import BRAIN_URL, NEXTCLOUD_CONTAINER, NEXTCLOUD_SCAN_PATH


def post(endpoint: str, payload: dict):
    url = f"{BRAIN_URL.rstrip('/')}/{endpoint.lstrip('/')}"
    response = requests.post(url, json=payload, timeout=60)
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


def search_notes(query: str, limit: int = 10):
    return post("/search_notes", {
        "query": query,
        "limit": limit,
        "searchContent": True,
        "searchFrontmatter": True,
        "prettyPrint": True,
    })


def read_note(path: str):
    return post("/read_note", {
        "path": path,
        "prettyPrint": True,
    })


def write_note(path: str, content: str, mode: str = "overwrite"):
    result = post("/write_note", {
        "path": path,
        "content": content,
        "mode": mode,
    })
    scan_nextcloud()
    return result


def patch_note(path: str, old_string: str, new_string: str, replace_all: bool = False):
    result = post("/patch_note", {
        "path": path,
        "oldString": old_string,
        "newString": new_string,
        "replaceAll": replace_all,
    })
    scan_nextcloud()
    return result


def list_directory(path: str = "/"):
    return post("/list_directory", {
        "path": path,
        "prettyPrint": True,
    })

def read_note_content(path: str) -> str:
    data = read_note(path)
    if isinstance(data, dict):
        return data.get("content", "")
    return str(data)


def read_note_frontmatter(path: str) -> dict:
    data = read_note(path)
    if isinstance(data, dict):
        return data.get("fm", {}) or {}
    return {}
