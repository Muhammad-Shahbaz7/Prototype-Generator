"""Live HTTP + PostgreSQL + Redis E2E Smoke Test (run after `docker-compose up --build`)."""
import argparse
import sys
import uuid
import httpx


def run_smoke(api_base: str, frontend_url: str) -> None:
    client = httpx.Client(timeout=30.0)
    unique = uuid.uuid4().hex[:8]
    email = f"smoke_{unique}@enterprise.ae"
    password = "SmokePassword123!"

    print(f"[1/8] Checking service health at {api_base}/health ...")
    health = client.get(f"{api_base}/health")
    assert health.status_code == 200, f"Health check failed: {health.status_code} {health.text}"
    assert health.json().get("database") == "connected"

    print(f"[2/8] Checking frontend reverse proxy at {frontend_url} ...")
    fe = client.get(frontend_url)
    assert fe.status_code == 200 and "<html" in fe.text.lower()

    print("[3/8] Verifying runtime system config and Prometheus metrics ...")
    cfg = client.get(f"{api_base}/system/config")
    assert cfg.status_code == 200 and "brand_name" in cfg.json()
    prom = client.get(f"{api_base}/metrics/prometheus")
    assert prom.status_code == 200 and "protogen_http_requests_total" in prom.text

    print("[4/8] Registering user, logging in, and rotating refresh token ...")
    reg = client.post(
        f"{api_base}/auth/register",
        json={"email": email, "password": password, "full_name": "E2E Smoke Lead", "role": "project_manager"},
    )
    assert reg.status_code == 201, reg.text
    tokens = reg.json()
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}

    refreshed = client.post(f"{api_base}/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
    assert refreshed.status_code == 200, refreshed.text
    headers = {"Authorization": f"Bearer {refreshed.json()['access_token']}"}
    latest_refresh = refreshed.json()["refresh_token"]

    print("[5/8] Creating UAE enterprise project & saving requirements ...")
    proj_res = client.post(
        f"{api_base}/projects/",
        headers=headers,
        json={
            "name": "UAE Real Estate Leasing Smoke Test",
            "category": "PropTech & Real Estate",
            "description": "Dubai RERA Ejari leasing, AED invoicing with 5% FTA VAT, and owner portal.",
        },
    )
    assert proj_res.status_code == 201, proj_res.text
    project_id = proj_res.json()["id"]

    save_req = client.post(
        f"{api_base}/requirements/{project_id}",
        headers=headers,
        json={
            "raw_input": "Manage properties, Ejari contracts, AED rent invoices with 5% VAT, and maintenance tickets in Dubai.",
            "problem_statement": "Manual spreadsheet leasing delays",
            "target_audience": "Property Managers, Landlords, Tenants",
        },
    )
    assert save_req.status_code == 200, save_req.text

    print("[6/8] Executing 5-stage SSE pipeline and verifying traceability + jobs ...")
    with client.stream("POST", f"{api_base}/projects/{project_id}/ai/pipeline/stream", headers=headers) as stream:
        assert stream.status_code == 200
        body = "".join(stream.iter_text())
        assert '"status": "complete"' in body, body[-500:]

    trace = client.get(f"{api_base}/projects/{project_id}/traceability", headers=headers)
    assert trace.status_code == 200 and trace.json()["coverage_pct"] > 0

    jobs = client.get(f"{api_base}/projects/{project_id}/jobs", headers=headers)
    assert jobs.status_code == 200 and jobs.json()[0]["status"] == "completed"

    print("[7/8] Verifying OpenAPI 3.1, PDF, CSV, and Monorepo ZIP exports ...")
    for ext, expected_prefix in [
        ("export/openapi", b"{"),
        ("export/srs-pdf", b"%PDF"),
        ("export/stories-csv", b"Issue Key"),
        ("export/prototype-zip", b"PK"),
    ]:
        resp = client.get(f"{api_base}/projects/{project_id}/{ext}", headers=headers)
        assert resp.status_code == 200 and resp.content.startswith(expected_prefix), f"{ext} failed"

    print("[8/8] Logging out and verifying token revocation ...")
    out = client.post(f"{api_base}/auth/logout", headers=headers, json={"refresh_token": latest_refresh})
    assert out.status_code == 200
    revoked_check = client.get(f"{api_base}/auth/me", headers=headers)
    assert revoked_check.status_code == 401

    print("[SUCCESS] Full live HTTP + PostgreSQL + Redis E2E smoke test passed!")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--api-base", default="http://127.0.0.1:8000/api/v1")
    parser.add_argument("--frontend-url", default="http://127.0.0.1:5173")
    args = parser.parse_args()
    try:
        run_smoke(args.api_base, args.frontend_url)
    except Exception as exc:
        print(f"[FAILED] E2E smoke test failed: {exc}")
        sys.exit(1)
