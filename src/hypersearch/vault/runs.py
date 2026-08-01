"""RunManager: research run isolation — vault/runs/<date>_<slug>/ + manifest."""

import json
import re
from datetime import UTC, datetime
from pathlib import Path

from hypersearch.vault.store import _vault_root

# Canonical pipeline phase names (T19). "init" is the starting phase.
PHASES = [
    "init",
    "decompose",
    "sweep",
    "analysis",
    "contradictions",
    "draft",
    "critique",
    "patch",
    "finalize",
]


def _slugify(topic: str) -> str:
    """Turn a topic string into a filesystem-safe slug."""
    slug = topic.lower().strip()
    slug = re.sub(r"[^\w\s-]", "", slug)
    slug = re.sub(r"[\s_]+", "-", slug)
    slug = re.sub(r"-+", "-", slug)
    return slug.strip("-")[:80]


class RunManager:
    """Manage isolated research run directories and manifests."""

    def __init__(self) -> None:
        self.root = _vault_root()
        self.runs_dir = self.root / "runs"

    @property
    def _current_run_link(self) -> Path:
        return self.runs_dir / "_current"

    def init_run(self, topic: str) -> dict:
        """Create a new run directory with manifest. Returns run metadata."""
        slug = _slugify(topic)
        date = datetime.now(UTC).strftime("%Y-%m-%d")
        run_id = f"{date}_{slug}"
        run_dir = self.runs_dir / run_id

        if run_dir.exists():
            return {
                "run_id": run_id,
                "run_dir": str(run_dir.relative_to(self.root.parent)),
                "status": "exists",
                "error": "Run directory already exists. Use a different topic or remove the existing run.",
            }

        run_dir.mkdir(parents=True, exist_ok=False)

        now = datetime.now(UTC).isoformat()
        manifest = {
            "run_id": run_id,
            "topic": topic,
            "slug": slug,
            "created_at": now,
            "phase": "init",
            "source_ids": [],
            "tool_calls": 0,
            "errors": [],
            "profile": "full",
        }
        manifest_path = run_dir / "manifest.json"
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

        # Create empty artifact placeholders
        (run_dir / "query.md").write_text("", encoding="utf-8")
        (run_dir / "plan.md").write_text("", encoding="utf-8")

        # Symlink _current → run_dir
        if self._current_run_link.exists() or self._current_run_link.is_symlink():
            self._current_run_link.unlink()
        self._current_run_link.symlink_to(run_dir.name, target_is_directory=True)

        return {
            "run_id": run_id,
            "run_dir": str(run_dir.relative_to(self.root.parent)),
            "status": "created",
        }

    def _current_run_dir(self) -> Path:
        """Resolve the active run directory. Raises ValueError with a user-readable message."""
        link = self._current_run_link
        if not link.is_symlink():
            raise ValueError("No active run. Run 'hypersearch run init <topic>' first.")

        # Broken symlink: is_symlink() is True but the target is gone
        # (Path.exists() follows the link and returns False for dangling ones).
        if not link.exists():
            raise ValueError("Current run symlink is broken — target does not exist.")

        try:
            return link.resolve()
        except (FileNotFoundError, RuntimeError):
            raise ValueError("Current run symlink is broken — target does not exist.")

    def _load_manifest(self, run_dir: Path) -> dict:
        """Read and parse manifest.json from a run dir. Raises ValueError if missing/corrupt."""
        manifest_path = run_dir / "manifest.json"
        if not manifest_path.exists():
            raise ValueError("Manifest missing — run directory may be corrupted.")
        try:
            return json.loads(manifest_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            raise ValueError("Manifest corrupted — cannot parse JSON.")

    def status(self) -> dict:
        """Return the current run manifest, or empty if no run active."""
        try:
            run_dir = self._current_run_dir()
        except ValueError as e:
            return {"active_run": None, "message": str(e)}

        try:
            manifest = self._load_manifest(run_dir)
        except ValueError as e:
            return {"active_run": run_dir.name, "message": str(e)}

        # Count artifacts present
        artifacts = {}
        for name in ["query.md", "plan.md", "draft.md", "critique.md", "contradictions.md", "final_report.md"]:
            f = run_dir / name
            if f.exists():
                artifacts[name] = f.stat().st_size
        manifest["_artifacts"] = artifacts
        return manifest

    def track(
        self,
        *,
        phase: str | None = None,
        add_sources: list[str] | None = None,
    ) -> dict:
        """Update the active run manifest: phase and/or source_ids. Returns updated manifest.

        At least one of phase or add_sources is required. source_ids are deduplicated.
        Raises ValueError on invalid phase, missing/broken run, or missing/corrupt manifest.
        """
        if phase is None and not add_sources:
            raise ValueError("At least one of --phase or --add-source is required")
        if phase is not None and phase not in PHASES:
            raise ValueError(f"Unknown phase {phase!r}. Known phases: {', '.join(PHASES)}")

        run_dir = self._current_run_dir()
        manifest = self._load_manifest(run_dir)

        if phase is not None:
            manifest["phase"] = phase
        if add_sources:
            existing = set(manifest.get("source_ids", []))
            for sid in add_sources:
                if sid not in existing:
                    manifest["source_ids"].append(sid)
                    existing.add(sid)

        manifest_path = run_dir / "manifest.json"
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        return manifest

    def close(self) -> None:
        pass
