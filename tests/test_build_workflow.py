"""Check that the GitHub workflow only builds and publishes pages and never runs tests."""

from pathlib import Path
import re
import unittest


WORKFLOWS = Path(__file__).resolve().parents[1] / '.github/workflows'
TEST_COMMANDS = ('unittest', 'pytest', 'node --test', 'node --check', 'tests/', 'playwright', 'npm ')


def workflow_texts():
    """Read every workflow of the repository.

    Returns:
        A list of ``(file name, YAML text)`` pairs.
    """
    return [(path.name, path.read_text(encoding='utf-8')) for path in sorted(WORKFLOWS.glob('*.y*ml'))]


class BuildWorkflowTests(unittest.TestCase):
    """Remote runs build and publish only; tests stay on the maintainer's computer."""

    def test_no_workflow_runs_tests_or_lint(self):
        for name, text in workflow_texts():
            for command in TEST_COMMANDS:
                with self.subTest(workflow=name, command=command):
                    self.assertNotIn(command, text)

    def test_runs_only_for_main_or_by_hand(self):
        for name, text in workflow_texts():
            with self.subTest(workflow=name):
                self.assertNotIn('pull_request', text)
                self.assertNotIn('work/', text)
                self.assertRegex(text, r'branches: \[main\]')

    def test_jobs_are_bounded_and_superseded_runs_cancelled(self):
        for name, text in workflow_texts():
            with self.subTest(workflow=name):
                self.assertEqual(len(re.findall(r'^\s+timeout-minutes: \d+$', text, re.M)),
                                 len(re.findall(r'^\s+runs-on:', text, re.M)))
                self.assertIn('cancel-in-progress: true', text)


if __name__ == '__main__':
    unittest.main()
