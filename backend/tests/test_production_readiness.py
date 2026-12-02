import unittest
from backend.app.core.config import DEFAULT_INSECURE_SECRET, Settings
from scripts.preflight_check import verify_alembic_chain, verify_docker_packaging


class ProductionReadinessTest(unittest.TestCase):
    def test_alembic_migration_chain_and_docker_packaging(self):
        chain = verify_alembic_chain()
        self.assertEqual(
            chain,
            [
                "0001_initial_schema",
                "0002_prototype_sharing",
                "0003_project_comments",
                "0004_revoked_tokens",
                "0005_enterprise_governance",
            ],
        )
        verify_docker_packaging()

    def test_production_settings_validation_blocks_insecure_defaults(self):
        insecure = Settings(
            ENVIRONMENT="production",
            SECRET_KEY=DEFAULT_INSECURE_SECRET,
            ALLOW_SQLITE_FALLBACK=True,
            DATABASE_URL="sqlite:///./app.db",
            REDIS_URL=None,
        )
        errors = insecure.validate_production_readiness()
        self.assertEqual(len(errors), 4)

        valid_prod = Settings(
            ENVIRONMENT="production",
            SECRET_KEY="a" * 64,
            ALLOW_SQLITE_FALLBACK=False,
            DATABASE_URL="postgresql://postgres:strongpass@db:5432/prototype_generator",
            REDIS_URL="redis://redis:6379/0",
        )
        self.assertEqual(valid_prod.validate_production_readiness(), [])


if __name__ == "__main__":
    unittest.main()
