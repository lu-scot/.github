"""Generate or check the shared section without evaluating consumer code."""
import argparse
import difflib
import hashlib
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
START = "<!-- shared:start -->\n"
END = "<!-- shared:end -->"
EXTRAS = ("releases", "feature-inventory", "web-coverage", "container-logging",
          "bilingual-ui", "repowise")


def detect(repo, paths):
    found = set()
    for path in paths:
        if set(path.parts) & {"node_modules", "vendor", "target", "dist", "build"}:
            continue
        if path.name == "Cargo.toml":
            found.add("rust")
        if path.name == "tsconfig.json":
            found.add("typescript")
        if "ios" in path.parts and path.suffix in {".swift", ".m", ".mm"}:
            found.add("ios")
        if path.name == "AndroidManifest.xml" or (
                "android" in path.parts and path.suffix in {".kt", ".java"}):
            found.add("android")
        if path.name == "package.json":
            manifest = repo / path
            if manifest.resolve() != manifest:
                raise ValueError(f"Refusing linked manifest: {path}")
            data = json.loads(manifest.read_text())
            for key in ("dependencies", "devDependencies", "peerDependencies"):
                found.update({"typescript", "react", "svelte"}.intersection(data.get(key, {})))
    return [k for k in ("rust", "typescript", "react", "svelte", "ios", "android") if k in found]


def generate(current, config, stack):
    extras = config.get("modules", [])
    if set(extras) - set(EXTRAS):
        raise ValueError("Check unknown modules in .agent-rules.json")
    modules = stack + [k for k in EXTRAS if k in extras]
    shared = (ROOT / "AGENTS.md").read_text() + "\n" + "".join(
        (ROOT / "templates" / (k + ".md")).read_text() + "\n" for k in modules)
    digest = hashlib.sha256(shared.encode()).hexdigest()
    if not current:
        if config.get("digest"):
            raise ValueError("Restore the missing AGENTS.md before updating")
        current = "version: 0\n- always update version (+1) when editing this file\n\n" + START + END + "\n"
    if current.count(START) != 1 or current.count(END) != 1:
        raise ValueError("Review AGENTS.md manually: missing or duplicate shared markers")
    prefix, rest = current.split(START)
    old, marker, local = rest.partition(END)
    if not marker or not re.match(r"^version: [0-9]+\n", prefix):
        raise ValueError("Check marker order and version line")
    proposed = prefix + START + shared + END + local
    if (hashlib.sha256(old.encode()).hexdigest() if old else None) != config.get("digest"):
        raise ValueError("Shared section changed locally. Review before updating:\n" +
                         "".join(difflib.unified_diff(old.splitlines(True), shared.splitlines(True))))
    if proposed != current:
        proposed = re.sub(r"^version: (\d+)", lambda m: f"version: {int(m[1])+1}", proposed)
    return proposed, {"modules": extras, "digest": digest}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("repo", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    repo = args.repo.resolve()
    paths = subprocess.check_output(["git", "ls-files", "-z"], cwd=repo, text=True)
    stack = detect(repo, [Path(p) for p in paths.split("\0") if p])
    print("Detected:", ", ".join(stack) or "base only")
    doc, cfg = repo / "AGENTS.md", repo / ".agent-rules.json"
    if doc.is_symlink() or cfg.is_symlink():
        raise ValueError("Refusing linked policy files")
    old = doc.read_text() if doc.exists() else ""
    config = json.loads(cfg.read_text()) if cfg.exists() else {}
    new, updated = generate(old, config, stack)
    if old == new and config == updated:
        return 0
    print("".join(difflib.unified_diff(old.splitlines(True), new.splitlines(True),
                                      "a/AGENTS.md", "b/AGENTS.md")))
    if not args.write:
        print("Review changes, then run sync.py PATH --write locally.")
        return 1
    doc.write_text(new)
    cfg.write_text(json.dumps(updated, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
