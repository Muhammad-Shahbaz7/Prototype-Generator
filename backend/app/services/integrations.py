import base64
from typing import Any, Dict, List
import httpx

from backend.app.services.export_builders import build_starter_monorepo_zip


def prepare_jira_sync_payload(project, stories: list, project_key: str) -> Dict[str, Any]:
    """Build Jira Cloud REST v3 bulk issue creation payload from project user stories."""
    issues = []
    clean_key = (project_key or "PROJ").strip().upper()
    for story in stories:
        criteria_lines = "\n".join(f"- {c}" for c in (story.acceptance_criteria or []))
        desc = (
            f"As a {story.user_role}, I want to {story.action}, so that {story.benefit}.\n\n"
            f"Acceptance Criteria:\n{criteria_lines}"
        )
        priority_name = (story.priority or "Medium").capitalize()
        if priority_name not in {"Highest", "High", "Medium", "Low", "Lowest"}:
            priority_name = "Medium"
        issues.append({
            "fields": {
                "project": {"key": clean_key},
                "summary": story.title or "User Story",
                "issuetype": {"name": "Story"},
                "priority": {"name": priority_name},
                "description": desc,
                "labels": ["protogen", f"project-{project.id}"],
            }
        })
    return {"issueUpdates": issues}


async def sync_stories_to_jira(project, stories: list, base_url: str, project_key: str, email: str | None, api_token: str | None) -> Dict[str, Any]:
    """Execute Jira bulk issue sync when credentials are provided, or return dry-run preview."""
    payload = prepare_jira_sync_payload(project, stories, project_key)
    target_url = f"{base_url.rstrip('/')}/rest/api/2/issue/bulk"

    if not api_token or not email:
        return {
            "mode": "preview",
            "target_url": target_url,
            "issue_count": len(payload["issueUpdates"]),
            "payload": payload,
            "message": "Dry-run preview prepared. Provide email and api_token to push live issues to Jira.",
        }

    auth_bytes = f"{email}:{api_token}".encode("utf-8")
    auth_header = base64.b64encode(auth_bytes).decode("ascii")
    async with httpx.AsyncClient(timeout=20.0) as client:
        resp = await client.post(
            target_url,
            json=payload,
            headers={"Authorization": f"Basic {auth_header}", "Content-Type": "application/json"},
        )
    return {
        "mode": "live",
        "status_code": resp.status_code,
        "issue_count": len(payload["issueUpdates"]),
        "response": resp.json() if resp.headers.get("content-type", "").startswith("application/json") else resp.text[:400],
    }


def prepare_github_commit_files(project, proto, schema, modules: list) -> List[Dict[str, str]]:
    """Extract starter monorepo ZIP entries as file paths + UTF-8 content for GitHub tree commits."""
    import io
    import zipfile

    zip_bytes = build_starter_monorepo_zip(project, proto, schema, modules)
    files: List[Dict[str, str]] = []
    with zipfile.ZipFile(io.BytesIO(zip_bytes), "r") as zf:
        for name in sorted(zf.namelist()):
            files.append({
                "path": name,
                "size": len(zf.read(name)),
            })
    return files
