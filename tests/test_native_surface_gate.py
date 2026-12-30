import unittest

from tools.native_surface_gate import find_violations


class NativeSurfaceGateTests(unittest.TestCase):
    def test_rejects_browser_application_files(self) -> None:
        violations = find_violations([
            "site/index.html",
            "ui/theme.css",
            "desktop/app.js",
            "mini-apps/panel.jsx",
        ])
        self.assertEqual(len(violations), 4)

    def test_rejects_node_frontend_manifests(self) -> None:
        self.assertEqual(
            find_violations(["package.json", "package-lock.json"]),
            [
                "browser runtime package manifest: package.json",
                "browser runtime package manifest: package-lock.json",
            ],
        )

    def test_allows_native_sources_and_javascript_developer_tools(self) -> None:
        self.assertEqual(
            find_violations([
                "apps/desktop/src/main.rs",
                "apps/desktop/ui/app.slint",
                "oplage_app.py",
                "tools/validate_project.mjs",
                "tests/native_ui.test.mjs",
                "control-center/catalog.json",
            ]),
            [],
        )


if __name__ == "__main__":
    unittest.main()
