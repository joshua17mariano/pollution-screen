"""Check repository paths and Make targets in the two launch guides."""

import os
import re
import shlex
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
READMES = ("README.md", "site/README.md")
# These documented inputs or outputs are deliberately absent in a fresh clone.
LOCAL_PATHS = {
    ".venv", ".venv/bin/python",
    "data/raw_samples", "data/build/pollution.duckdb", "docs/audit", "site/dist", "site/node_modules/.bin/astro",
}
SHELL_BLOCK = re.compile(r"^```(?:sh|bash|shell)\s*\n(.*?)^```", re.M | re.S)
LINK = re.compile(r"\[[^\]\n]+\]\(([^)\s]+)\)")
INLINE = re.compile(r"`([^`\n]+)`")
PATH_TOKEN = re.compile(r"(?:[.\w-]+/)+[.\w-]*|[\w.-]+\.(?:md|json|ya?ml|txt|mjs|py)")
MAKE_RULE = re.compile(r"^([a-zA-Z0-9_.-]+):(?!=)", re.M)


def check_readmes(root):
    root = root.resolve()
    targets = set(MAKE_RULE.findall((root / "Makefile").read_text(encoding="utf-8")))
    errors = []
    references = set()
    for readme in READMES:
        source = root / readme
        text = source.read_text(encoding="utf-8")
        commands = [line for block in SHELL_BLOCK.findall(text) for line in block.splitlines()]
        prose = SHELL_BLOCK.sub("", text)
        links = {target for target in LINK.findall(prose) if not urlsplit(target).scheme
                 and not urlsplit(target).netloc and urlsplit(target).path}
        for item in INLINE.findall(prose):
            if PATH_TOKEN.fullmatch(item):
                links.add(item)
            elif item.startswith(("make ", "npm ", "node ", "git ")):
                commands.append(item)

        for command in commands:
            words = shlex.split(command, comments=True)
            if not words:
                continue
            if words[0] == "make":
                for target in words[1:]:
                    if not target.startswith("-") and "=" not in target and target not in targets:
                        errors.append(f"{readme}: unknown make target {target}")
            for word in words:
                # Git show takes a revision followed by a path rooted at the repository.
                if words[:2] == ["git", "show"] and ":" in word:
                    path = word.split(":", 1)[1]
                    links.add(("/" + path) if PATH_TOKEN.fullmatch(path) else path)
                if PATH_TOKEN.fullmatch(word):
                    links.add(word)

        for link in sorted(links):
            path = unquote(urlsplit(link).path)
            location = root / path.lstrip("/") if path.startswith("/") else source.parent / path
            resolved = Path(os.path.abspath(location))
            if not resolved.is_relative_to(root):
                errors.append(f"{readme}: path leaves the repository: {link}")
                continue
            relative = resolved.relative_to(root).as_posix()
            references.add(relative)
            if relative not in LOCAL_PATHS and not resolved.exists():
                errors.append(f"{readme}: missing repository path {link}")
    return errors, references


if __name__ == "__main__":
    problems, paths = check_readmes(ROOT)
    if problems:
        raise SystemExit("\n".join(problems))
    print(f"README checks passed for Make targets and {len(paths)} repository paths.")
