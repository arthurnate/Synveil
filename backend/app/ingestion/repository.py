import re
from pathlib import Path
from uuid import uuid4

from git import Repo

from app.core.config import settings
from app.schemas.repository import RepositoryInfo


GITHUB_URL_PATTERN = re.compile(
    r"https://github\.com/"
    r"([A-Za-z0-9][A-Za-z0-9-]*)/"
    r"([A-Za-z0-9_.-]+)/?"
)


def validate_github_url(url: str) -> tuple[str, str]:

    match = GITHUB_URL_PATTERN.fullmatch(url.strip())

    if not match:
        raise ValueError(
            "Please provide a valid public GitHub repository URL."
        )

    owner, name = match.groups()

    if name.endswith(".git"):
        name = name[:-4]

    if name in {"", ".", ".."}:
        raise ValueError("Invalid repository name.")

    return owner, name


def clone_repository(url: str) -> RepositoryInfo:

    owner, name = validate_github_url(url)

    normalized_url = (
        f"https://github.com/{owner}/{name}.git"
    )

    repository_id = (
        f"{owner}_{name}_{uuid4().hex[:8]}"
    )

    clone_path = (
        settings.storage_dir
        / "repositories"
        / repository_id
    )

    clone_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    print(f"Cloning {owner}/{name}...")

    repo = Repo.clone_from(
        normalized_url,
        str(clone_path),
        depth=1,
        env={"GIT_TERMINAL_PROMPT": "0"}
    )

    return RepositoryInfo(
        url=normalized_url,
        owner=owner,
        name=name,
        local_path=clone_path,
        commit_hash=repo.head.commit.hexsha
    )