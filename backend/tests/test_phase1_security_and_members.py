import os
import tempfile
import unittest
from fastapi import HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import ValidationError
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.app.core.database import Base
from backend.app.main import app
from backend.app.api.deps import get_current_user, get_project_for_user
from backend.app.api.v1.endpoints import auth as auth_ep
from backend.app.api.v1.endpoints import projects as projects_ep
from backend.app.api.v1.endpoints import generator as generator_ep
from backend.app.api.v1.endpoints import exports as exports_ep
from backend.app.models import UserRole
from backend.app.schemas.user import UserCreate
from backend.app.schemas.project import ProjectCreate, ProjectMemberCreate


class Phase1SecurityAndMembersTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db_fd, cls.db_path = tempfile.mkstemp(suffix=".db")
        cls.engine = create_engine(
            f"sqlite:///{cls.db_path}",
            connect_args={"check_same_thread": False},
        )
        cls.TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=cls.engine)
        Base.metadata.create_all(bind=cls.engine)

    @classmethod
    def tearDownClass(cls):
        cls.engine.dispose()
        os.close(cls.db_fd)
        if os.path.exists(cls.db_path):
            os.remove(cls.db_path)

    def setUp(self):
        self.db = self.TestingSessionLocal()

    def tearDown(self):
        self.db.close()

    def test_validation_idor_and_team_membership_flow(self):
        # 1. Validation: invalid email & short password rejected
        with self.assertRaises(ValidationError):
            UserCreate(email="not-an-email", password="secret123", full_name="Bad", role=UserRole.PROJECT_MANAGER)

        with self.assertRaises(ValidationError):
            UserCreate(email="valid@example.com", password="123", full_name="Short", role=UserRole.PROJECT_MANAGER)

        # 2. Register PM A, PM B, and Developer C (testing email normalization)
        pm_a_res = auth_ep.register(
            UserCreate(
                email="  PM.Alpha@Example.com ",
                password="StrongPass1!",
                full_name="PM Alpha",
                role=UserRole.PROJECT_MANAGER,
            ),
            db=self.db,
        )
        pm_a = pm_a_res["user"]
        self.assertEqual(pm_a.email, "pm.alpha@example.com")

        # Login with uppercase works via normalization and returns valid JWT
        login_res = auth_ep.login(
            form_data=OAuth2PasswordRequestForm(username="PM.ALPHA@EXAMPLE.COM", password="StrongPass1!"),
            db=self.db,
        )
        resolved_pm_a = get_current_user(db=self.db, token=login_res["access_token"])
        self.assertEqual(resolved_pm_a.id, pm_a.id)

        pm_b = auth_ep.register(
            UserCreate(
                email="pm.beta@example.com",
                password="StrongPass2!",
                full_name="PM Beta",
                role=UserRole.PROJECT_MANAGER,
            ),
            db=self.db,
        )["user"]

        dev_c = auth_ep.register(
            UserCreate(
                email="dev.charlie@example.com",
                password="StrongPass3!",
                full_name="Dev Charlie",
                role=UserRole.DEVELOPER,
            ),
            db=self.db,
        )["user"]

        # 3. Developer cannot create a project
        with self.assertRaises(HTTPException) as ctx:
            projects_ep.create_project(
                ProjectCreate(name="Dev Project", category="SaaS Platform", description="Test"),
                db=self.db,
                current_user=dev_c,
            )
        self.assertEqual(ctx.exception.status_code, 403)

        # 4. PM A creates project
        project = projects_ep.create_project(
            ProjectCreate(name="Alpha Portal", category="Web Application", description="Core portal"),
            db=self.db,
            current_user=pm_a,
        )

        # 5. IDOR protection: PM B and unassigned Dev C are blocked by get_project_for_user
        for unauthorized_user in (pm_b, dev_c):
            with self.assertRaises(HTTPException) as ctx:
                get_project_for_user(project_id=project.id, db=self.db, current_user=unauthorized_user)
            self.assertEqual(ctx.exception.status_code, 403)

        # Verify generator & export endpoints require `project` from get_project_for_user
        # and succeed when authorized
        mods = generator_ep.get_project_modules(project.id, db=self.db, current_user=pm_a, project=project)
        self.assertEqual(mods, [])
        stories = generator_ep.get_user_stories(project.id, db=self.db, current_user=pm_a, project=project)
        self.assertEqual(stories, [])
        schema = generator_ep.get_database_schema(project.id, db=self.db, current_user=pm_a, project=project)
        self.assertEqual(schema["tables"], [])

        # 6. PM A assigns Developer C by email (case-insensitive)
        member = projects_ep.add_project_member(
            project_id=project.id,
            member_in=ProjectMemberCreate(email="DEV.CHARLIE@EXAMPLE.COM", role=UserRole.DEVELOPER),
            db=self.db,
            current_user=pm_a,
            project=project,
        )
        self.assertEqual(member.user_id, dev_c.id)

        # Assigned Developer C now sees project in their list and passes get_project_for_user
        dev_projects = projects_ep.list_projects(scope="mine", search=None, status_filter=None, skip=0, limit=100, db=self.db, current_user=dev_c)
        self.assertEqual([p.id for p in dev_projects], [project.id])

        authorized_proj = get_project_for_user(project_id=project.id, db=self.db, current_user=dev_c)
        self.assertEqual(authorized_proj.id, project.id)

        # Assigned Developer can run exports
        md_resp = exports_ep.export_srs_markdown(project.id, db=self.db, current_user=dev_c, project=authorized_proj)
        self.assertEqual(md_resp.status_code, 200)
        zip_resp = exports_ep.export_prototype_zip(project.id, db=self.db, current_user=dev_c, project=authorized_proj)
        self.assertEqual(zip_resp.status_code, 200)

        # 7. Assigned Developer cannot remove members (owner/admin only)
        with self.assertRaises(HTTPException) as ctx:
            projects_ep.remove_project_member(
                project_id=project.id,
                member_user_id=dev_c.id,
                db=self.db,
                current_user=dev_c,
                project=authorized_proj,
            )
        self.assertEqual(ctx.exception.status_code, 403)

        # 8. Owner PM A removes Developer C, and Developer loses access
        projects_ep.remove_project_member(
            project_id=project.id,
            member_user_id=dev_c.id,
            db=self.db,
            current_user=pm_a,
            project=project,
        )
        with self.assertRaises(HTTPException) as ctx:
            get_project_for_user(project_id=project.id, db=self.db, current_user=dev_c)
        self.assertEqual(ctx.exception.status_code, 403)

    def test_all_project_routes_enforce_project_access_dependency(self):
        def collect_dep_calls(dependant):
            calls = {dep.call for dep in getattr(dependant, "dependencies", [])}
            for sub in getattr(dependant, "dependencies", []):
                calls |= collect_dep_calls(sub)
            return calls

        missing = []
        for route in app.routes:
            path = getattr(route, "path", "")
            if "{project_id}" in path and hasattr(route, "dependant"):
                calls = collect_dep_calls(route.dependant)
                if get_project_for_user not in calls:
                    missing.append(f"{sorted(route.methods)} {path}")

        self.assertEqual(missing, [], f"Routes missing get_project_for_user: {missing}")


if __name__ == "__main__":
    unittest.main()
