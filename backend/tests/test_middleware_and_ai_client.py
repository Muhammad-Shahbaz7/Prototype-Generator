import unittest
from unittest.mock import patch
from backend.app.core.middleware import LoginAttemptTracker, MetricsCollector, SlidingWindowRateLimiter
from backend.app.core.redis_store import DistributedStateStore
from backend.app.api.v1.api import get_system_metrics, get_prometheus_metrics
from backend.app.services.ai.client import LLMProviderClient
from backend.app.services.ai.validators import clean_json_str, validate_ai_list, validate_ai_object


class _FakeResp:
    def __init__(self, status_code: int, payload: dict):
        self.status_code = status_code
        self._payload = payload
        self.text = str(payload)

    def json(self):
        return self._payload


class MiddlewareAndAIClientTest(unittest.TestCase):
    def test_sliding_window_rate_limiter(self):
        limiter = SlidingWindowRateLimiter(window_seconds=60)
        self.assertEqual(limiter.allow("auth", "1.2.3.4", 2, now=100.0)[0], True)
        self.assertEqual(limiter.allow("auth", "1.2.3.4", 2, now=110.0)[0], True)

        allowed, retry_after = limiter.allow("auth", "1.2.3.4", 2, now=120.0)
        self.assertFalse(allowed)
        self.assertGreaterEqual(retry_after, 1)

        # Different IP or bucket is independent
        self.assertTrue(limiter.allow("auth", "5.6.7.8", 2, now=120.0)[0])
        self.assertTrue(limiter.allow("ai", "1.2.3.4", 2, now=120.0)[0])

        # Window expiry resets allowance
        self.assertTrue(limiter.allow("auth", "1.2.3.4", 2, now=161.0)[0])

    def test_ai_json_clean_and_validators(self):
        raw = "```json\n{\"name\": \"Module A\", \"items\": [1, 2]}\n```"
        cleaned = clean_json_str(raw)
        self.assertEqual(cleaned, '{"name": "Module A", "items": [1, 2]}')

        obj = validate_ai_object({"a": 1, "b": 2}, expected_keys=["a", "b"])
        self.assertEqual(obj["a"], 1)
        with self.assertRaises(ValueError):
            validate_ai_object({"a": 1}, expected_keys=["a", "missing"])

        items = validate_ai_list([{"id": 1}, {"id": 2}], expected_keys=["id"])
        self.assertEqual(len(items), 2)
        with self.assertRaises(ValueError):
            validate_ai_list({"not": "a list"})

    def test_llm_client_retry_and_telemetry(self):
        client = LLMProviderClient(
            provider="gemini",
            model_name="gemini-1.5-flash",
            gemini_key="AIzaFakeTestKeyForUnitTest",
            max_retries=1,
        )

        async def fake_post_with_retry(url, body, headers, provider_label):
            return _FakeResp(
                200,
                {
                    "candidates": [{"content": {"parts": [{"text": "```json\n{\"ok\": true}\n```"}]}}],
                    "usageMetadata": {"promptTokenCount": 120, "candidatesTokenCount": 30, "totalTokenCount": 150},
                },
            )

        with patch.object(client, "_post_with_retry", side_effect=fake_post_with_retry):
            coro = client.complete_json("prompt", "system")
            try:
                coro.send(None)
            except StopIteration as stop:
                out = stop.value
            finally:
                coro.close()

        self.assertEqual(out, '{"ok": true}')
        self.assertEqual(client.last_usage["provider"], "gemini")
        self.assertEqual(client.last_usage["total_tokens"], 150)
        self.assertIn("latency_ms", client.last_usage)

    def test_metrics_collector_snapshot(self):
        collector = MetricsCollector()
        collector.record(200, 12.5)
        collector.record(429, 2.5)
        snap = collector.snapshot()
        self.assertEqual(snap["total_requests"], 2)
        self.assertEqual(snap["rate_limited_requests"], 1)
        self.assertEqual(snap["avg_latency_ms"], 7.5)
        self.assertEqual(snap["status_counts"]["200"], 1)
        self.assertEqual(snap["status_counts"]["429"], 1)
        self.assertIn("total_requests", get_system_metrics())

        prom_text = collector.prometheus_text()
        self.assertIn("protogen_http_requests_total 2", prom_text)
        self.assertIn('protogen_http_responses_by_status{status="429"} 1', prom_text)
        prom_resp = get_prometheus_metrics()
        self.assertIn("protogen_http_latency_avg_ms", prom_resp.body.decode("utf-8"))

    def test_login_lockout_redis_fallback_and_llm_failover(self):
        from fastapi import HTTPException

        tracker = LoginAttemptTracker(max_attempts=3, lockout_seconds=60)
        self.assertEqual(tracker.record_failure("u@test.com", now=10.0), 0)
        self.assertEqual(tracker.record_failure("u@test.com", now=11.0), 0)
        self.assertEqual(tracker.record_failure("u@test.com", now=12.0), 60)
        self.assertGreater(tracker.check_locked("u@test.com", now=20.0), 0)
        tracker.clear("u@test.com")
        self.assertEqual(tracker.check_locked("u@test.com", now=20.0), 0)

        store = DistributedStateStore(redis_url=None)
        self.assertEqual(store.backend_name, "memory")
        store.set_flag("revoked:abc", "1", ttl_seconds=60)
        self.assertEqual(store.get_flag("revoked:abc"), "1")

        # Provider failover from primary gemini to fallback mock
        client = LLMProviderClient(
            provider="gemini",
            model_name="gemini-1.5-flash",
            gemini_key="AIzaFakeKey",
            fallback_provider="mock",
            max_retries=0,
        )

        async def fail_post(*args, **kwargs):
            return _FakeResp(503, {"error": {"message": "upstream unavailable"}})

        with patch.object(client, "_post_with_retry", side_effect=fail_post):
            coro = client.complete_json("prompt", "system")
            try:
                coro.send(None)
            except StopIteration as stop:
                out = stop.value
            finally:
                coro.close()

        self.assertIsNone(out)
        self.assertEqual(client.last_usage.get("failover_from"), "gemini")

    def test_runtime_config_and_senior_engineering_artifacts(self):
        from backend.app.api.v1.api import get_runtime_config
        from backend.app.services.ai.senior_engineering import (
            build_senior_engineering_artifacts,
            synthesize_realistic_records,
        )

        cfg = get_runtime_config()
        self.assertIn("brand_name", cfg)
        self.assertEqual(cfg["default_currency"], "AED")
        self.assertGreaterEqual(len(cfg["starter_templates"]), 1)

        rows = synthesize_realistic_records("Escrow Contract", prefix="ESC", count=3, currency="AED", is_financial=True)
        self.assertEqual(len(rows), 3)
        self.assertIn("AED", rows[0]["owner"])
        self.assertNotIn("Sarah Connor", str(rows))

        senior = build_senior_engineering_artifacts(
            project_title="Dubai PropTech Escrow Portal",
            project_category="Real Estate",
            raw_text="AED leasing, RERA compliance, and invoice tax handling in Dubai",
            functional_reqs=[{"id": "FR-01", "title": "Escrow Contract Tracking", "description": "Manage contracts"}],
        )
        self.assertGreaterEqual(len(senior["adrs"]), 3)
        self.assertGreaterEqual(len(senior["threat_model"]), 5)
        self.assertEqual(senior["enterprise_compliance"]["primary_language"], "English (en-AE / Global Enterprise)")
        self.assertEqual(senior["enterprise_compliance"]["vat_rate_pct"], 5)
        self.assertTrue(any("PDPL" in c for c in senior["enterprise_compliance"]["controls"]))


if __name__ == "__main__":
    unittest.main()
