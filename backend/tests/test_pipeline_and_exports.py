import io
import json
import os
import tempfile
import unittest
import zipfile
from unittest.mock import patch
from docx import Document as DocxDocument
from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.app.core.database import Base
from backend.app.api.v1.api import health_check
from backend.app.api.v1.endpoints import auth as auth_ep
from backend.app.api.v1.endpoints import projects as projects_ep
from backend.app.api.v1.endpoints import requirements as req_ep
from backend.app.api.v1.endpoints import generator as generator_ep
from backend.app.api.v1.endpoints import exports as exports_ep
from backend.app.api.v1.endpoints import public as public_ep
from backend.app.models import UserRole
from backend.app.schemas.user import UserCreate
from backend.app.schemas.project import ProjectCreate
from backend.app.services.ai_service import ai_service
from backend.app.services.document_parser import extract_text_from_file


def _run_coro_sync(coro):
    """Execute async functions that resolve without external network I/O (safe in sandboxed test runs)."""
    try:
        coro.send(None)
    except StopIteration as stop:
        return stop.value
    finally:
        coro.close()
    raise AssertionError("Coroutine unexpectedly yielded an external awaitable")


class _InMemoryUploadFile:
    def __init__(self, filename: str, payload: bytes):
        self.filename = filename
        self._payload = payload

    async def read(self) -> bytes:
        return self._payload


class PipelineAndExportsTest(unittest.TestCase):
    def setUp(self):
        self.db_fd, self.db_path = tempfile.mkstemp(suffix=".db")
        self.engine = create_engine(
            f"sqlite:///{self.db_path}",
            connect_args={"check_same_thread": False},
        )
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        Base.metadata.create_all(bind=self.engine)
        self.db = SessionLocal()

        # Force deterministic mock/heuristic mode for offline tests
        self._orig_provider = ai_service.provider
        ai_service.provider = "mock"

        self.pm = auth_ep.register(
            UserCreate(email="pipeline@corp.com", password="Password123", full_name="Pipeline Lead", role=UserRole.PROJECT_MANAGER),
            db=self.db,
        )["user"]
        self.project = projects_ep.create_project(
            ProjectCreate(
                name="Telehealth Clinic Portal",
                category="Healthcare & Clinical Systems",
                description="Doctor appointments, digital prescriptions, and patient billing.",
            ),
            db=self.db,
            current_user=self.pm,
        )

    def tearDown(self):
        ai_service.provider = self._orig_provider
        self.db.close()
        self.engine.dispose()
        os.close(self.db_fd)
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def test_document_parser_and_upload_validation(self):
        # Text & Markdown
        self.assertEqual(extract_text_from_file("spec.txt", b"Hello SRS"), "Hello SRS")

        # DOCX in-memory parsing
        doc = DocxDocument()
        doc.add_paragraph("Patient Portal Requirement 1")
        buf = io.BytesIO()
        doc.save(buf)
        parsed = extract_text_from_file("spec.docx", buf.getvalue())
        self.assertIn("Patient Portal Requirement 1", parsed)

        # Unsupported extension rejected
        bad_file = _InMemoryUploadFile("malware.exe", b"MZ")
        with self.assertRaises(HTTPException) as ctx:
            _run_coro_sync(
                req_ep.upload_document(
                    project_id=self.project.id,
                    file=bad_file,
                    db=self.db,
                    current_user=self.pm,
                    project=self.project,
                )
            )
        self.assertEqual(ctx.exception.status_code, 400)

        # Valid TXT upload saved into requirements
        good_file = _InMemoryUploadFile("brief.txt", b"Online doctor booking and e-prescriptions")
        upload_res = _run_coro_sync(
            req_ep.upload_document(
                project_id=self.project.id,
                file=good_file,
                db=self.db,
                current_user=self.pm,
                project=self.project,
            )
        )
        self.assertEqual(upload_res["filename"], "brief.txt")

    def test_full_generation_pipeline_versioning_and_exports(self):
        # Save requirements
        req_ep.save_requirements(
            project_id=self.project.id,
            data=req_ep.RequirementsInput(
                raw_input="Build a telehealth platform with doctor scheduling, patient records, and prescriptions.",
                problem_statement="Patients wait too long for consultations.",
                target_audience="Clinics and patients",
            ),
            db=self.db,
            current_user=self.pm,
            project=self.project,
        )

        # Analyze & Clarify
        analysis = _run_coro_sync(
            generator_ep.analyze_project_requirements(
                project_id=self.project.id, db=self.db, current_user=self.pm, project=self.project
            )
        )
        self.assertTrue(analysis.get("functional_requirements"))

        clarified = _run_coro_sync(
            generator_ep.clarify_project_requirements(
                project_id=self.project.id,
                clarification=generator_ep.ClarificationInput(answers={"Q1": "Support HIPAA compliance"}),
                db=self.db,
                current_user=self.pm,
                project=self.project,
            )
        )
        self.assertIn("project_purpose", clarified)

        # Modules, Stories, Schema, Prototype
        modules = _run_coro_sync(
            generator_ep.generate_modules(project_id=self.project.id, db=self.db, current_user=self.pm, project=self.project)
        )
        self.assertGreater(len(modules), 0)

        stories = _run_coro_sync(
            generator_ep.generate_user_stories(project_id=self.project.id, db=self.db, current_user=self.pm, project=self.project)
        )
        self.assertGreater(len(stories), 0)

        # Update story inline
        first_story_id = stories[0]["id"]
        upd_res = generator_ep.update_user_story(
            project_id=self.project.id,
            story_id=first_story_id,
            story_update=generator_ep.UserStoryUpdate(title="Updated Story Title", priority="High"),
            db=self.db,
            current_user=self.pm,
            project=self.project,
        )
        self.assertIn("updated", upd_res["message"].lower())
        refreshed_stories = generator_ep.get_user_stories(
            project_id=self.project.id, db=self.db, current_user=self.pm, project=self.project
        )
        self.assertEqual(refreshed_stories[0]["title"], "Updated Story Title")

        # Health endpoint probe
        health = health_check(db=self.db)
        self.assertEqual(health["status"], "healthy")
        self.assertEqual(health["database"], "connected")

        schema = _run_coro_sync(
            generator_ep.generate_database_schema(project_id=self.project.id, db=self.db, current_user=self.pm, project=self.project)
        )
        self.assertIn("tables", schema)
        self.assertTrue(schema.get("sql_ddl"))

        proto = _run_coro_sync(
            generator_ep.generate_prototype(project_id=self.project.id, db=self.db, current_user=self.pm, project=self.project)
        )
        self.assertEqual(proto["version"], 1)
        self.assertEqual(proto["test_suite"]["status"], "PASSED")

        # Modify prototype -> v2, compare, and restore v1
        modified = _run_coro_sync(
            generator_ep.modify_prototype(
                project_id=self.project.id,
                req=generator_ep.ModificationRequest(instruction="Switch theme to emerald green"),
                db=self.db,
                current_user=self.pm,
                project=self.project,
            )
        )
        self.assertEqual(modified["version"], 2)

        comparison = generator_ep.compare_prototype_version(
            project_id=self.project.id, version_number=2, db=self.db, current_user=self.pm, project=self.project
        )
        self.assertEqual(comparison["previous_version"], 1)

        restored = generator_ep.restore_prototype_version(
            project_id=self.project.id, version_number=1, db=self.db, current_user=self.pm, project=self.project
        )
        self.assertEqual(restored["version"], 1)

        history = generator_ep.get_ai_history(
            project_id=self.project.id, db=self.db, current_user=self.pm, project=self.project
        )
        prompt_types = {h["prompt_type"] for h in history}
        self.assertTrue(
            {
                "requirement_analysis",
                "clarification_refinement",
                "module_generation",
                "user_story_generation",
                "database_schema_generation",
                "prototype_generation",
                "prototype_modification",
            }.issubset(prompt_types)
        )
        analysis_hist = next(h for h in history if h["prompt_type"] == "requirement_analysis")
        self.assertIn("telemetry", analysis_hist["response_payload"])
        self.assertTrue(all("telemetry" in h["response_payload"] for h in history if isinstance(h.get("response_payload"), dict)))

        # Public share lifecycle
        share_res = generator_ep.enable_prototype_share(
            project_id=self.project.id, db=self.db, current_user=self.pm, project=self.project
        )
        self.assertTrue(share_res["share_enabled"])
        token = share_res["share_token"]

        shared_view = public_ep.get_shared_prototype(share_token=token, db=self.db)
        self.assertEqual(shared_view["project_name"], "Telehealth Clinic Portal")
        self.assertGreater(len(shared_view["screens"]), 0)

        # Public stakeholder feedback on shared link
        guest_fb = public_ep.add_shared_prototype_comment(
            share_token=token,
            feedback=public_ep.PublicFeedbackCreate(guest_name="Dr. Ayesha", body="Looks clean, add clinic hours."),
            db=self.db,
        )
        self.assertIn("[External Reviewer: Dr. Ayesha]", guest_fb["body"])
        public_comments = public_ep.list_shared_prototype_comments(share_token=token, db=self.db)
        self.assertEqual(len(public_comments), 1)

        # Visual screen editor creates a new version snapshot
        edited_screens = json.loads(json.dumps(shared_view["screens"]))
        edited_screens[0]["title"] = "Custom Edited Dashboard"
        visual_res = generator_ep.update_prototype_screens_visually(
            project_id=self.project.id,
            payload=generator_ep.VisualScreensUpdate(screens=edited_screens, summary="Renamed dashboard"),
            db=self.db,
            current_user=self.pm,
            project=self.project,
        )
        self.assertEqual(visual_res["screens"][0]["title"], "Custom Edited Dashboard")
        self.assertGreater(visual_res["version"], 1)

        generator_ep.disable_prototype_share(
            project_id=self.project.id, db=self.db, current_user=self.pm, project=self.project
        )
        with self.assertRaises(HTTPException) as ctx:
            public_ep.get_shared_prototype(share_token=token, db=self.db)
        self.assertEqual(ctx.exception.status_code, 404)

        # SSE pipeline stream produces all 5 stages + complete event
        sse_resp = _run_coro_sync(
            generator_ep.stream_full_pipeline(
                project_id=self.project.id, db=self.db, current_user=self.pm, project=self.project
            )
        )
        async_iter = sse_resp.body_iterator
        streamed_stages = []
        while True:
            try:
                nxt = async_iter.__anext__()
                try:
                    nxt.send(None)
                except StopIteration as stop:
                    chunk = stop.value
                finally:
                    nxt.close()
                if isinstance(chunk, bytes):
                    chunk = chunk.decode("utf-8")
                if chunk.startswith("data: "):
                    evt = json.loads(chunk[6:].strip())
                    if evt.get("status") in ("done", "complete"):
                        streamed_stages.append(evt.get("stage"))
            except StopAsyncIteration:
                break
        self.assertEqual(streamed_stages, ["analysis", "modules", "stories", "database", "prototype", "complete"])

        # Exports verification
        md_resp = exports_ep.export_srs_markdown(self.project.id, db=self.db, current_user=self.pm, project=self.project)
        md_text = md_resp.body.decode("utf-8")
        self.assertIn("Telehealth Clinic Portal", md_text)
        self.assertIn("| Table | Columns | Description |", md_text)

        with patch("starlette.responses.iterate_in_threadpool", side_effect=lambda x: x):
            pdf_resp = exports_ep.export_srs_pdf(self.project.id, db=self.db, current_user=self.pm, project=self.project)
            pdf_bytes = b"".join(list(pdf_resp.body_iterator))
            self.assertTrue(pdf_bytes.startswith(b"%PDF"))

            docx_resp = exports_ep.export_srs_docx(self.project.id, db=self.db, current_user=self.pm, project=self.project)
            docx_bytes = b"".join(list(docx_resp.body_iterator))
            parsed_docx = DocxDocument(io.BytesIO(docx_bytes))
            self.assertTrue(any("Telehealth Clinic Portal" in p.text for p in parsed_docx.paragraphs))
            self.assertGreaterEqual(len(parsed_docx.tables), 1)

        csv_resp = exports_ep.export_stories_csv(self.project.id, db=self.db, current_user=self.pm, project=self.project)
        csv_text = csv_resp.body.decode("utf-8")
        self.assertIn("Issue Key,Summary,Issue Type,Priority", csv_text)
        self.assertIn("TELEH-1", csv_text)

        sql_resp = exports_ep.export_sql_ddl(self.project.id, db=self.db, current_user=self.pm, project=self.project)
        self.assertIn("CREATE TABLE", sql_resp.body.decode("utf-8"))

        json_resp = exports_ep.export_project_json(self.project.id, db=self.db, current_user=self.pm, project=self.project)
        exported_json = json.loads(json_resp.body.decode("utf-8"))
        self.assertEqual(exported_json["project"]["name"], "Telehealth Clinic Portal")

        with patch("starlette.responses.iterate_in_threadpool", side_effect=lambda x: x):
            zip_resp = exports_ep.export_prototype_zip(self.project.id, db=self.db, current_user=self.pm, project=self.project)
            zip_bytes = b"".join(list(zip_resp.body_iterator))
        with zipfile.ZipFile(io.BytesIO(zip_bytes), "r") as zf:
            names = set(zf.namelist())
            self.assertTrue(
                {
                    "README.md",
                    "docker-compose.yml",
                    "database/init.sql",
                    "backend/app/main.py",
                    "backend/app/database.py",
                    "backend/app/models.py",
                    "backend/app/generated_routes.py",
                    "backend/tests/test_generated_api.py",
                    "docs/openapi.json",
                    "frontend/src/App.jsx",
                }.issubset(names)
            )
            generated_openapi = json.loads(zf.read("docs/openapi.json").decode("utf-8"))
            self.assertEqual(generated_openapi["openapi"], "3.1.0")
            generated_models = zf.read("backend/app/models.py").decode("utf-8")
            generated_routes = zf.read("backend/app/generated_routes.py").decode("utf-8")
            compile(generated_models, "backend/app/models.py", "exec")
            compile(generated_routes, "backend/app/generated_routes.py", "exec")
            self.assertIn("MODEL_REGISTRY", generated_models)
            self.assertIn("Session = Depends(get_db)", generated_routes)
            generated_app = zf.read("frontend/src/App.jsx").decode("utf-8")
            self.assertIn("filteredRows", generated_app)
            self.assertNotIn("JSON.stringify(currentScreen, null, 2)", generated_app)

        openapi_resp = exports_ep.export_openapi_spec(self.project.id, db=self.db, current_user=self.pm, project=self.project)
        openapi_json = json.loads(openapi_resp.body.decode("utf-8"))
        self.assertEqual(openapi_json["openapi"], "3.1.0")
        self.assertIn("/health", openapi_json["paths"])

        trace = generator_ep.get_project_traceability_matrix(
            self.project.id, db=self.db, current_user=self.pm, project=self.project
        )
        self.assertGreater(trace["total_requirements"], 0)
        self.assertEqual(trace["coverage_pct"], 100.0)

        # Phase 11: Persistent pipeline jobs, activity timeline, Jira/GitHub integrations, and token budget
        jobs = generator_ep.list_generation_jobs(self.project.id, db=self.db, current_user=self.pm, project=self.project)
        self.assertEqual(len(jobs), 1)
        self.assertEqual(jobs[0].status, "completed")
        self.assertEqual(jobs[0].progress_pct, 100)

        from backend.app.schemas.project import GitHubPushRequest, JiraSyncRequest
        jira_preview = _run_coro_sync(
            projects_ep.trigger_jira_sync(
                self.project.id,
                JiraSyncRequest(base_url="https://acme.atlassian.net", project_key="TELE"),
                db=self.db,
                current_user=self.pm,
                project=self.project,
            )
        )
        self.assertEqual(jira_preview["mode"], "preview")
        self.assertGreaterEqual(jira_preview["issue_count"], 1)

        gh_manifest = projects_ep.prepare_github_push(
            self.project.id,
            GitHubPushRequest(repo_full_name="acme/telehealth"),
            db=self.db,
            current_user=self.pm,
            project=self.project,
        )
        self.assertGreaterEqual(gh_manifest["file_count"], 8)

        activity = projects_ep.get_project_activity_feed(self.project.id, db=self.db, project=self.project)
        self.assertTrue(any(item["kind"] == "audit" for item in activity))
        self.assertTrue(any(item["kind"] == "ai" for item in activity))

        from backend.app.models import AIInteractionHistory, Organization
        org = Organization(name="Quota Org", slug="quota-org", owner_id=self.pm.id, ai_token_budget=100)
        self.db.add(org)
        self.db.flush()
        self.project.organization_id = org.id
        self.db.add(AIInteractionHistory(
            project_id=self.project.id,
            instruction="Budget test",
            prompt_type="requirement_analysis",
            model_used="gemini-1.5-flash",
            response_payload={"telemetry": {"total_tokens": 120}},
        ))
        self.db.commit()
        with self.assertRaises(HTTPException) as budget_ctx:
            generator_ep._enforce_project_token_budget(self.db, self.project)
        self.assertEqual(budget_ctx.exception.status_code, 402)


if __name__ == "__main__":
    unittest.main()
