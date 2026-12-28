import unittest
import setup_manager

class TestSetupManager(unittest.TestCase):
    def test_manifest_and_plan(self):
        m = setup_manager.build_tool_manifest()
        self.assertEqual(m['schema_version'], 'forge-tool-1.0')
        self.assertEqual(m['tool_id'], 'setup_manager')
        rows = setup_manager.inspect_installed_vs_requested(setup_manager.REPO_ROOT.parent)
        self.assertTrue(len(rows) >= 5)

if __name__ == '__main__':
    unittest.main()
