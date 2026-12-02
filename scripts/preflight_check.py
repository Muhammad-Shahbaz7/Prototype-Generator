"""Pre-flight verification script for migrations, Docker packaging, and production config."""
import argparse
import ast
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from backend.app.core.config import Settings  # noqa: E402


def verify_alembic_chain() -> list[str]:
    versions_dir = ROOT / "backend" / "alembic" / "versions"
    files = sorted(p for p in versions_dir.glob("*.py") if not p.name.startswith("__"))
    if not files:
        raise AssertionError("No Alembic migration files found.")

    revisions: dict[str, tuple[str | None, str]] = {}
    for path in files:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        rev_val = None
        down_val = "__unset__"
        funcs = set()
        for node in tree.body:
            if isinstance(node, ast.FunctionDef):
                funcs.add(node.name)
            elif isinstance(node, (ast.Assign, ast.AnnAssign)):
                targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                value_node = node.value
                for t in targets:
                    if isinstance(t, ast.Name) and t.id == "revision" and isinstance(value_node, ast.Constant):
                        rev_val = value_node.value
                    elif isinstance(t, ast.Name) and t.id == "down_revision" and isinstance(value_node, ast.Constant):
                        down_val = value_node.value
        if not rev_val or down_val == "__unset__" or not {"upgrade", "downgrade"}.issubset(funcs):
            raise AssertionError(f"Invalid Alembic migration structure in {path.name}")
        revisions[rev_val] = (down_val, path.name)

    roots = [r for r, (d, _) in revisions.items() if d is None]
    if len(roots) != 1:
        raise AssertionError(f"Expected 1 root migration, found {roots}")

    ordered: list[str] = []
    cur: str | None = roots[0]
    while cur is not None:
        ordered.append(cur)
        children = [r for r, (d, _) in revisions.items() if d == cur]
        if len(children) > 1:
            raise AssertionError(f"Branching Alembic head from {cur}: {children}")
        cur = children[0] if children else None

    if len(ordered) != len(revisions):
        raise AssertionError("Orphaned Alembic migration detected in backend/alembic/versions")
    return ordered


def verify_docker_packaging() -> None:
    compose = (ROOT / "docker-compose.yml").read_text(encoding="utf-8")
    backend_df = (ROOT / "backend" / "Dockerfile").read_text(encoding="utf-8")
    frontend_df = (ROOT / "frontend" / "Dockerfile").read_text(encoding="utf-8")
    nginx_conf = (ROOT / "frontend" / "nginx.conf").read_text(encoding="utf-8")

    for required in ["postgres:15-alpine", "redis:7-alpine", "context: .", "dockerfile: backend/Dockerfile", "service_healthy"]:
        if required not in compose:
            raise AssertionError(f"docker-compose.yml missing '{required}'")
    if "alembic -c backend/alembic.ini upgrade head" not in backend_df or "PYTHONPATH=/app" not in backend_df:
        raise AssertionError("backend/Dockerfile missing PYTHONPATH=/app or Alembic startup migration")
    if "nginx.conf" not in frontend_df or "proxy_pass" not in nginx_conf:
        raise AssertionError("frontend Docker/Nginx reverse proxy configuration incomplete")


def main() -> int:
    parser = argparse.ArgumentParser(description="ProtoGen Pre-Flight Readiness Verification")
    parser.add_argument("--strict-prod", action="store_true", help="Fail unless production secrets and PostgreSQL/Redis URLs are set")
    args = parser.parse_args()

    chain = verify_alembic_chain()
    verify_docker_packaging()

    if args.strict_prod:
        candidate = Settings()
        errors = candidate.validate_production_readiness()
        if errors:
            for err in errors:
                print(f"[BLOCKER] {err}")
            return 1
        if candidate.AI_PROVIDER != "mock" and not (candidate.GEMINI_API_KEY or candidate.OPENAI_API_KEY):
            print("[BLOCKER] Live AI_PROVIDER configured without GEMINI_API_KEY or OPENAI_API_KEY.")
            return 1

    print(f"[OK] Alembic linear migration chain verified ({len(chain)} revisions): {' -> '.join(chain)}")
    print("[OK] Docker Compose + backend/frontend Dockerfiles + Nginx packaging verified.")
    if args.strict_prod:
        print("[OK] Strict production configuration checks passed.")
    else:
        print("[INFO] Run with --strict-prod after populating production .env secrets before live deployment.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
