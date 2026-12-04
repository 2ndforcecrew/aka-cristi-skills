"""Tests for one-command setup: previews, opt-in boundaries, and capability status."""
import unittest
from unittest.mock import patch

from tools import full_setup


class FullSetupTests(unittest.TestCase):
    def setUp(self):
        self.status = {
            "python": "3.11", "git": "AVAILABLE", "codex_cli": "MISSING",
            "workspace_keyring": "MISSING", "workspace_oauth_client_id": "NOT_CONFIGURED",
        }
        self.previewer = patch("tools.full_setup.quick_install.execute")
        self.pre = self.previewer.start()
        self.addCleanup(self.previewer.stop)
        self.pre.side_effect = lambda **kw: (
            {"status": "FILES_VERIFIED", "rules": "PASS",
             "roles": {"research": "PASS", "coding": "PASS",
                       "qa": "PASS", "automation": "PASS"},
             "skills": {"chef-orchestrator": "PASS"}} if kw.get("apply")
            else {"status": "PREVIEW", "applied": False}
        )

    @patch("tools.full_setup.dependency_status")
    def test_preview_has_no_install_or_auth(self, status):
        status.return_value = self.status
        result = full_setup.run(workspace=True, test_agents=True)
        self.assertEqual(result["core_install"], "PREVIEW_ONLY")
        self.assertEqual(result["workspace"], "NOT_RUN")
        self.assertEqual(result["live_agents"], "NOT_RUN")
        self.assertEqual(self.pre.call_count, 1)

    @patch("tools.full_setup.dependency_status")
    def test_consent_declined_no_writes(self, status):
        status.return_value = self.status
        result = full_setup.run(interactive=True, workspace=True, input_fn=lambda _: "NO")
        self.assertEqual(result["core_install"], "CANCELLED")
        self.assertEqual(self.pre.call_count, 1)

    @patch("tools.quick_install.run_runtime_verification")
    @patch("tools.full_setup._call", return_value=False)
    @patch("tools.full_setup.dependency_status")
    def test_install_and_report_missing_optional_capabilities(self, status, call, verify):
        status.return_value = self.status
        # 与本文件其余新测试一致：mock 运行时验证，不调模型、不碰真实 ~/.codex。
        verify.return_value = {"status": "NOT_RUN", "invoked": False,
                               "reason": "Codex CLI 未安装，运行时验证未运行"}
        result = full_setup.run(interactive=True, workspace=True,
                                test_agents=True, input_fn=lambda _: "YES")
        self.assertEqual(result["core_install"], "FILES_VERIFIED")
        self.assertIn(result["workspace"], ("OAUTH_CLIENT_ID_REQUIRED",
                                            "DEPENDENCY_INSTALL_FAILED"))
        self.assertEqual(result["live_agents"], "CODEX_CLI_MISSING")
        self.assertEqual(call.call_count, 1)
        verify.assert_called_once_with(codex_home=None, skills_root=None,
                                       timeout=900)

    @patch("tools.quick_install.run_runtime_verification")
    @patch("tools.full_setup.dependency_status")
    def test_codex_apply_runs_runtime_verification_by_default(self, status, verify):
        """Codex 分支 --apply 后默认调验证，结果原样落盘 report。"""
        status.return_value = self.status
        verify.return_value = {"status": "PASS", "invoked": True,
                               "probes": {"global_rules": {"status": "PASS"},
                                          "skills": {"status": "PASS"},
                                          "agents": {"status": "PASS"}}}
        result = full_setup.run(apply=True)
        self.assertEqual(result["core_install"], "FILES_VERIFIED")
        verify.assert_called_once_with(codex_home=None, skills_root=None,
                                       timeout=900)
        self.assertEqual(result["runtime_verification"], verify.return_value)
        self.assertEqual(result["runtime_status"], "PASS")

    @patch("tools.quick_install.run_runtime_verification")
    @patch("tools.full_setup.dependency_status")
    def test_no_verify_runtime_skips_probe(self, status, verify):
        """--no-verify-runtime（verify_runtime=False）时不调验证。"""
        status.return_value = self.status
        result = full_setup.run(apply=True, verify_runtime=False)
        self.assertEqual(result["core_install"], "FILES_VERIFIED")
        verify.assert_not_called()
        self.assertEqual(result["runtime_verification"]["status"], "NOT_RUN")
        self.assertEqual(result["runtime_status"], "NOT_RUN")

    @patch("tools.quick_install.run_runtime_verification")
    @patch("tools.full_setup.dependency_status")
    @patch("tools.full_setup.universal_chef")
    def test_non_codex_host_runtime_verification_not_run(self, adapter, status, verify):
        """非 Codex host：runtime_verification 为 NOT_RUN，验证零调用。"""
        status.return_value = self.status
        adapter.inspect.return_value = {"host": "workbuddy", "status": "PREVIEW",
                                        "conflicts": []}
        adapter.install.return_value = {"host": "workbuddy",
                                        "status": "FILES_VERIFIED"}
        result = full_setup.run(host="workbuddy", project="/tmp/example",
                                apply=True)
        self.assertEqual(result["core_install"], "FILES_VERIFIED")
        verify.assert_not_called()
        self.assertEqual(result["runtime_verification"]["status"], "NOT_RUN")
        self.assertEqual(result["runtime_status"], "NOT_RUN")

    @patch("tools.full_setup.dependency_status")
    @patch("tools.full_setup.universal_chef")
    def test_workbuddy_routes_to_native_project_adapter(self, adapter, status):
        status.return_value = self.status
        adapter.inspect.return_value = {"host": "workbuddy", "status": "PREVIEW",
                                         "conflicts": []}
        adapter.install.return_value = {"host": "workbuddy",
                                         "status": "FILES_VERIFIED"}
        replies = iter(["YES", "NO"])
        result = full_setup.run(host="workbuddy", project="/tmp/example",
                                interactive=True, workspace=True,
                                test_agents=True, input_fn=lambda _: next(replies))
        self.assertEqual(result["core_install"], "FILES_VERIFIED")
        self.assertEqual(result["workspace"], "CODEX_ONBOARDING_ONLY")
        self.assertEqual(result["live_agents"], "CANCELLED")
        self.assertEqual(self.pre.call_count, 0)
        adapter.install.assert_called_once()

    @patch("tools.full_setup.chef_runtime_dispatch.run",
           return_value={"status": "REVIEW_REQUIRED",
                         "native_subagent": "NOT_VERIFIED"})
    @patch("tools.full_setup.dependency_status")
    @patch("tools.full_setup.universal_chef")
    def test_workbuddy_real_host_probe_requires_second_consent(
            self, adapter, status, runtime):
        status.return_value = self.status
        adapter.inspect.return_value = {"status": "PREVIEW", "conflicts": []}
        adapter.install.return_value = {"status": "FILES_VERIFIED"}
        replies = iter(["YES", "YES"])
        outcome = full_setup.run(host="workbuddy", project="/tmp/example",
                                 interactive=True, test_agents=True,
                                 input_fn=lambda _: next(replies))
        self.assertEqual(outcome["live_agents"], "REVIEW_REQUIRED")
        self.assertEqual(outcome["native_subagents"], "NOT_VERIFIED")
        runtime.assert_called_once()
        self.assertTrue(runtime.call_args.kwargs["allow_quota"])

    @patch("tools.quick_install.run_runtime_verification")
    @patch("tools.full_setup._call", return_value=True)
    @patch("tools.full_setup.dependency_status")
    def test_optional_agent_probe_separate_confirmation(self, status, call, verify):
        status.return_value = {**self.status, "codex_cli": "AVAILABLE",
                               "workspace_keyring": "AVAILABLE"}
        # 同文件其余测试一致：mock 运行时验证。此测试交互安装会走到默认验证，
        # 不 mock 会真实调模型（实测已证实：单跑本文件时拉起真实 codex exec）。
        verify.return_value = {"status": "PASS", "invoked": True,
                               "probes": {"global_rules": {"status": "PASS"},
                                          "skills": {"status": "PASS"},
                                          "agents": {"status": "PASS"}}}
        responses = iter(["YES", "NO"])
        result = full_setup.run(interactive=True, test_agents=True,
                                input_fn=lambda _: next(responses))
        self.assertEqual(result["core_install"], "FILES_VERIFIED")
        self.assertEqual(result["live_agents"], "SEPARATE_CONSENT_REQUIRED")
        self.assertEqual(call.call_count, 1)  # codex login status only
        verify.assert_called_once_with(codex_home=None, skills_root=None,
                                       timeout=900)


if __name__ == "__main__":
    unittest.main()
