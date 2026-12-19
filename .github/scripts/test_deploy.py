import unittest
from unittest.mock import call, patch

import deploy


class ReleaseTest(unittest.TestCase):
    def setUp(self):
        self.render = self.enterContext(patch.object(deploy, "render"))
        self.probe = self.enterContext(patch.object(deploy, "request"))
        self.enterContext(patch.object(deploy.time, "sleep"))
        self.old = [{"deploy": {"status": "live", "id": "old"}}]
        self.new = [{"deploy": {"status": "live", "id": "new"}}]
        self.probe.return_value = {"status": "ok", "database": "connected", "revision": "abc"}

    def run_release(self):
        deploy.release("image@digest", "https://example.onrender.com", "abc")

    def test_promotes_exact_digest_and_waits_for_live(self):
        self.render.side_effect = [self.old, {"id": "new"}, {"status": "queued"}, {"status": "live"}]
        self.run_release()
        self.render.assert_has_calls([call("/deploys", {"imageUrl": "image@digest"}),
                                      call("/deploys/new"), call("/deploys/new")])
        self.probe.assert_called_once_with("https://example.onrender.com/healthz")

    def test_wrong_version_rolls_back_and_fails_job(self):
        self.render.side_effect = [self.old, {"id": "new"}, {"status": "live"}, self.new,
                                   {"id": "restore"}, {"status": "live"}]
        self.probe.return_value["revision"] = "wrong"
        with self.assertRaisesRegex(RuntimeError, "rollback is live"):
            self.run_release()
        self.render.assert_has_calls([call("/rollback", {"deployId": "old"}),
                                      call("/deploys/restore")])

    def test_no_rollback_on_first_deployment_or_superseded_release(self):
        self.probe.side_effect = TimeoutError()
        for previous in ([], self.old):
            self.render.side_effect = [previous, {"id": "new"}, {"status": "live"}, self.old]
            with self.assertRaisesRegex(RuntimeError, "No safe rollback"):
                self.run_release()

    def test_render_failure_before_live_does_not_rollback(self):
        self.render.side_effect = [self.old, {"id": "new"}, {"status": "update_failed"}]
        with self.assertRaisesRegex(RuntimeError, "update_failed"):
            self.run_release()
        self.probe.assert_not_called()


@patch.dict(deploy.os.environ, {
    "RENDER_SERVICE_ID": "srv-test",
    "OTHER_SERVICE_ID": "srv-other",
    "RENDER_API_KEY": "test",
    "RENDER_URL": "https://example.onrender.com",
    "GITHUB_REPOSITORY": "owner/app",
    "GITHUB_SHA": "abc",
    "GH_TOKEN": "test",
    "IMAGE": "ghcr.io/owner/app@sha256:" + "a" * 64,
}, clear=True)
class PreflightTest(unittest.TestCase):
    def test_stale_commit_never_touches_render(self):
        with patch.object(deploy, "request", return_value={"object": {"sha": "other"}}) as api:
            with self.assertRaisesRegex(RuntimeError, "stale"):
                deploy.main()
            self.assertEqual(api.call_count, 1)

    def test_rejects_reused_service(self):
        deploy.os.environ["OTHER_SERVICE_ID"] = "srv-test"
        with self.assertRaisesRegex(ValueError, "separate"):
            deploy.main()

    def test_tag_cannot_replace_digest(self):
        deploy.os.environ["IMAGE"] = "ghcr.io/owner/app:latest"
        with self.assertRaisesRegex(ValueError, "digest"):
            deploy.main()

    def test_checks_service_before_release(self):
        service = {"healthCheckPath": "/healthz", "url": "https://example.onrender.com"}
        with patch.object(deploy, "request", side_effect=[
            {"object": {"sha": "abc"}}, {"serviceDetails": service}
        ]), patch.object(deploy, "release") as release:
            deploy.main()
            release.assert_called_once_with(deploy.os.environ["IMAGE"], service["url"], "abc")
