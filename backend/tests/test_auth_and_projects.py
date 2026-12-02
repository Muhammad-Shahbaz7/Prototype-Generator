import os
import tempfile
import unittest
from fastapi import HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.app.core.database import Base
from backend.app.api.deps import get_current_user
from backend.app.api.v1.endpoints import auth as auth_ep
from backend.app.api.v1.endpoints import projects as projects_ep
from backend.app.models import UserRole, ProjectStatus
from backend.app.schemas.user import UserCreate, UserUpdate
from backend.app.schemas.token import (
    RefreshTokenRequest,
    LogoutRequest,
    ForgotPasswordRequest,
    ResetPasswordRequest,
)
from backend.app.schemas.project import (
    ProjectCreate,
    ProjectUpdate,
    ProjectMemberCreate,
    ProjectCommentCreate,
    SpecApprovalRequest,
)


class AuthAndProjectsTest(unittest.TestCase):
    def setUp(self):
        self.db_fd, self.db_path = tempfile.mkstemp(suffix=".db")
        self.engine = create_engine(
            f"sqlite:///{self.db_path}",
            connect_args={"check_same_thread": False},
        )
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        Base.metadata.create_all(bind=self.engine)
        self.db = SessionLocal()

    def tearDown(self):
        self.db.close()
        self.engine.dispose()
        os.close(self.db_fd)
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def test_single_admin_rule_profile_update_and_admin_rbac(self):
        self.assertFalse(auth_ep.check_admin_exists(db=self.db)["admin_exists"])

        admin = auth_ep.register(
            UserCreate(email="admin@corp.com", password="AdminPassword1", full_name="Root Admin", role=UserRole.ADMIN),
            db=self.db,
        )["user"]
        self.assertTrue(auth_ep.check_admin_exists(db=self.db)["admin_exists"])

        # Second public admin registration must be blocked
        with self.assertRaises(HTTPException) as ctx:
            auth_ep.register(
                UserCreate(email="admin2@corp.com", password="AdminPassword2", full_name="Second", role=UserRole.ADMIN),
                db=self.db,
            )
        self.assertEqual(ctx.exception.status_code, 400)

        pm = auth_ep.register(
            UserCreate(email="pm@corp.com", password="PmPassword1", full_name="PM One", role=UserRole.PROJECT_MANAGER),
            db=self.db,
        )["user"]

        # Update PM profile & password
        updated_pm = auth_ep.update_profile(
            UserUpdate(full_name="PM Updated", password="NewPmPassword1"),
            db=self.db,
            current_user=pm,
        )
        self.assertEqual(updated_pm.full_name, "PM Updated")

        login_ok = auth_ep.login(
            form_data=OAuth2PasswordRequestForm(username="pm@corp.com", password="NewPmPassword1"),
            db=self.db,
        )
        self.assertIn("access_token", login_ok)

        # Admin cannot deactivate self
        with self.assertRaises(HTTPException) as ctx:
            auth_ep.toggle_user_status(user_id=admin.id, db=self.db, current_user=admin)
        self.assertEqual(ctx.exception.status_code, 400)

        # Admin can list users, change role, toggle status, and read system stats
        users = auth_ep.list_users(db=self.db, current_user=admin)
        self.assertEqual(len(users), 2)

        promoted = auth_ep.update_user_role(user_id=pm.id, new_role="developer", db=self.db, current_user=admin)
        self.assertEqual(promoted.role, UserRole.DEVELOPER)

        toggled = auth_ep.toggle_user_status(user_id=pm.id, db=self.db, current_user=admin)
        self.assertFalse(toggled.is_active)

        stats = auth_ep.get_system_stats(db=self.db, current_user=admin)
        self.assertEqual(stats["total_users"], 2)
        self.assertIn("approved_specs", stats)
        self.assertIn("shared_prototypes", stats)

    def test_project_crud_scope_and_ownership_guards(self):
        admin = auth_ep.register(
            UserCreate(email="admin@corp.com", password="AdminPassword1", full_name="Admin", role=UserRole.ADMIN),
            db=self.db,
        )["user"]
        pm1 = auth_ep.register(
            UserCreate(email="pm1@corp.com", password="PmPassword1", full_name="PM 1", role=UserRole.PROJECT_MANAGER),
            db=self.db,
        )["user"]
        pm2 = auth_ep.register(
            UserCreate(email="pm2@corp.com", password="PmPassword2", full_name="PM 2", role=UserRole.PROJECT_MANAGER),
            db=self.db,
        )["user"]

        p1 = projects_ep.create_project(
            ProjectCreate(name="Proj 1", category="SaaS Platform", description="First"),
            db=self.db,
            current_user=pm1,
        )
        p2 = projects_ep.create_project(
            ProjectCreate(name="Proj 2", category="Fintech", description="Second"),
            db=self.db,
            current_user=pm2,
        )

        # Strict isolation for PM1
        pm1_list = projects_ep.list_projects(scope="mine", db=self.db, current_user=pm1)
        self.assertEqual([p.id for p in pm1_list], [p1.id])

        # Admin scope='all' sees both, and search/status_filter works
        all_list = projects_ep.list_projects(scope="all", search=None, status_filter=None, skip=0, limit=100, db=self.db, current_user=admin)
        self.assertEqual(len(all_list), 2)

        filtered = projects_ep.list_projects(scope="all", search="Proj 1", status_filter=None, skip=0, limit=100, db=self.db, current_user=admin)
        self.assertEqual([p.id for p in filtered], [p1.id])

        # Update & delete by owner
        updated = projects_ep.update_project(
            project_id=p1.id,
            project_update=ProjectUpdate(name="Proj 1 Renamed", status=ProjectStatus.SPEC_APPROVED),
            db=self.db,
            current_user=pm1,
            project=p1,
        )
        self.assertEqual(updated.name, "Proj 1 Renamed")
        self.assertEqual(updated.status, ProjectStatus.SPEC_APPROVED)

        # Non-owner PM2 cannot delete p1
        with self.assertRaises(HTTPException) as ctx:
            projects_ep.delete_project(project_id=p1.id, db=self.db, current_user=pm2, project=p1)
        self.assertEqual(ctx.exception.status_code, 403)

        projects_ep.delete_project(project_id=p1.id, db=self.db, current_user=pm1, project=p1)
        self.assertEqual(len(projects_ep.list_projects(scope="all", search=None, status_filter=None, skip=0, limit=100, db=self.db, current_user=admin)), 1)

    def test_project_review_comments_and_spec_approval_workflow(self):
        pm = auth_ep.register(
            UserCreate(email="lead@corp.com", password="Password1", full_name="Lead PM", role=UserRole.PROJECT_MANAGER),
            db=self.db,
        )["user"]
        dev = auth_ep.register(
            UserCreate(email="dev@corp.com", password="Password2", full_name="Dev One", role=UserRole.DEVELOPER),
            db=self.db,
        )["user"]

        proj = projects_ep.create_project(
            ProjectCreate(name="Review Portal", category="SaaS Platform", description="Spec review"),
            db=self.db,
            current_user=pm,
        )
        projects_ep.add_project_member(
            project_id=proj.id,
            member_in=ProjectMemberCreate(email="dev@corp.com", role=UserRole.DEVELOPER),
            db=self.db,
            current_user=pm,
            project=proj,
        )

        # Assigned developer posts a review comment
        comment = projects_ep.add_project_comment(
            project_id=proj.id,
            comment_in=ProjectCommentCreate(section="architecture", body="Add Redis caching layer"),
            db=self.db,
            current_user=dev,
            project=proj,
        )
        self.assertEqual(comment.section, "architecture")
        self.assertFalse(comment.is_resolved)

        # Toggle resolved
        resolved = projects_ep.toggle_comment_resolved(
            project_id=proj.id, comment_id=comment.id, db=self.db, current_user=pm, project=proj
        )
        self.assertTrue(resolved.is_resolved)

        # Developer cannot formally approve spec
        with self.assertRaises(HTTPException) as ctx:
            projects_ep.approve_project_specification(
                project_id=proj.id,
                approval=SpecApprovalRequest(note="Attempt"),
                db=self.db,
                current_user=dev,
                project=proj,
            )
        self.assertEqual(ctx.exception.status_code, 403)

        # PM approves spec -> SPEC_APPROVED + audit sign-off comment
        approved = projects_ep.approve_project_specification(
            project_id=proj.id,
            approval=SpecApprovalRequest(note="Ready for Sprint 1"),
            db=self.db,
            current_user=pm,
            project=proj,
        )
        self.assertEqual(approved.status, ProjectStatus.SPEC_APPROVED)

        all_comments = projects_ep.list_project_comments(project_id=proj.id, db=self.db, project=proj)
        self.assertEqual(len(all_comments), 2)
        self.assertTrue(any("[SPEC APPROVED]" in c.body for c in all_comments))

    def test_refresh_token_rotation_logout_revocation_and_password_reset(self):
        reg = auth_ep.register(
            UserCreate(email="authflow@corp.com", password="InitialPassword1", full_name="Auth Flow", role=UserRole.PROJECT_MANAGER),
            db=self.db,
        )
        user = reg["user"]
        access_token = reg["access_token"]
        refresh_token = reg["refresh_token"]
        self.assertTrue(access_token and refresh_token)

        # Bearer check accepts access token and rejects refresh token
        authed = get_current_user(db=self.db, token=access_token)
        self.assertEqual(authed.id, user.id)
        with self.assertRaises(HTTPException) as ctx:
            get_current_user(db=self.db, token=refresh_token)
        self.assertEqual(ctx.exception.status_code, 401)

        # Refresh rotates token and revokes old refresh token
        rotated = auth_ep.refresh_access_token(RefreshTokenRequest(refresh_token=refresh_token), db=self.db)
        self.assertNotEqual(rotated["refresh_token"], refresh_token)
        with self.assertRaises(HTTPException) as ctx:
            auth_ep.refresh_access_token(RefreshTokenRequest(refresh_token=refresh_token), db=self.db)
        self.assertEqual(ctx.exception.status_code, 401)

        # Logout revokes both active access token and new refresh token
        auth_ep.logout(
            body=LogoutRequest(refresh_token=rotated["refresh_token"]),
            token=rotated["access_token"],
            current_user=user,
            db=self.db,
        )
        with self.assertRaises(HTTPException) as ctx:
            get_current_user(db=self.db, token=rotated["access_token"])
        self.assertEqual(ctx.exception.status_code, 401)

        # Password reset flow updates credentials and prevents single-use token replay
        forgot = auth_ep.forgot_password(ForgotPasswordRequest(email="authflow@corp.com"), db=self.db)
        reset_tok = forgot.get("reset_token")
        self.assertTrue(reset_tok)

        auth_ep.reset_password(ResetPasswordRequest(token=reset_tok, new_password="ResetPassword99"), db=self.db)
        with self.assertRaises(HTTPException) as ctx:
            auth_ep.reset_password(ResetPasswordRequest(token=reset_tok, new_password="AnotherPassword1"), db=self.db)
        self.assertEqual(ctx.exception.status_code, 400)

        logged_in = auth_ep.login(
            form_data=OAuth2PasswordRequestForm(username="authflow@corp.com", password="ResetPassword99"),
            db=self.db,
        )
        self.assertIn("refresh_token", logged_in)

    def test_audit_logs_organizations_and_login_lockout(self):
        from backend.app.api.v1.endpoints import orgs as orgs_ep
        from backend.app.core.middleware import login_tracker
        from backend.app.schemas.project import OrganizationCreate

        admin = auth_ep.register(
            UserCreate(email="govadmin@corp.com", password="AdminPassword1", full_name="Gov Admin", role=UserRole.ADMIN),
            db=self.db,
        )["user"]

        # Create multi-tenant organization workspace
        org = orgs_ep.create_organization(
            OrganizationCreate(name="DigitalSofts Cloud", ai_token_budget=5000),
            db=self.db,
            current_user=admin,
        )
        self.assertEqual(org.slug, "digitalsofts-cloud")
        self.assertEqual(len(orgs_ep.list_organizations(db=self.db, current_user=admin)), 1)

        proj = projects_ep.create_project(
            ProjectCreate(name="Audit Gov Project", category="Security", organization_id=org.id),
            db=self.db,
            current_user=admin,
        )
        self.assertEqual(proj.organization_id, org.id)

        # Repeated wrong logins trigger temporary brute-force lockout (429)
        login_tracker.clear("govadmin@corp.com")
        for _ in range(login_tracker.max_attempts - 1):
            with self.assertRaises(HTTPException) as ctx:
                auth_ep.login(
                    form_data=OAuth2PasswordRequestForm(username="govadmin@corp.com", password="WrongPassword!"),
                    db=self.db,
                )
            self.assertEqual(ctx.exception.status_code, 401)

        with self.assertRaises(HTTPException) as locked_ctx:
            auth_ep.login(
                form_data=OAuth2PasswordRequestForm(username="govadmin@corp.com", password="WrongPassword!"),
                db=self.db,
            )
        self.assertEqual(locked_ctx.exception.status_code, 429)
        login_tracker.clear("govadmin@corp.com")

        # Audit logs recorded immutable events for organization, project, and failed logins
        logs = auth_ep.list_audit_logs(db=self.db, current_user=admin)
        actions = {l.action for l in logs}
        self.assertIn("organization.created", actions)
        self.assertIn("project.created", actions)
        self.assertIn("auth.login_failed", actions)


if __name__ == "__main__":
    unittest.main()
