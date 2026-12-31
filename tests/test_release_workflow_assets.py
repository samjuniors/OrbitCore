"""Release workflow must publish all tested user-facing host archives.

This checks static configuration only. It does not tag, publish, or approve a release.
"""
import os
from pathlib import Path
import re
import shutil
import subprocess
import textwrap
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ReleaseAssetManifestTests(unittest.TestCase):
    def test_candidate_artifact_upload_contains_four_verified_checksum_pairs(self):
        workflow = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        checks, upload = workflow.split("Upload non-published candidate installers for host acceptance", 1)
        checks = checks.split("Verify checksums for unpublished candidate artifacts", 1)[1]
        self.assertIn('sha256sum "$bundle" > "$bundle.sha256"', checks)
        self.assertIn('sha256sum --check "$bundle.sha256"', checks)
        self.assertIn("sha256sum --check ./*.zip.sha256", checks)
        assets = {line.strip() for line in upload.splitlines()}
        version = "${{ env.ORBIT_CANDIDATE_VERSION }}"
        for path in (
            f"ORBIT-Claude-Desktop-v{version}.mcpb",
            f"dist/ORBIT-Universal-Setup-v{version}.zip",
            f"dist/Orbit-Antigravity-Plugin-v{version}.zip",
            f"dist/Orbit-Core-Plugin-Suite-v{version}.zip",
        ):
            with self.subTest(asset=path):
                self.assertIn(path, assets)
                self.assertIn(path + ".sha256", assets)

    def test_built_plugin_suite_is_in_release_upload_inventory(self):
        workflow = (ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
        build_step = workflow.split("Build and verify reproducible release artifacts", 1)[1]
        self.assertIn('Orbit-Core-Plugin-Suite-v${ORBIT_RELEASE_VERSION}.zip.sha256', build_step)
        self.assertIn('sha256sum --check "Orbit-Core-Plugin-Suite-v${ORBIT_RELEASE_VERSION}.zip.sha256"', build_step)
        self.assertIn('gh release create "$ORBIT_RELEASE_TAG"', workflow)
        release_command = workflow.split('gh release create "$ORBIT_RELEASE_TAG"', 1)[1].split('--repo "$GITHUB_REPOSITORY"', 1)[0]
        for path in (
            'ORBIT-Universal-Setup-v${ORBIT_RELEASE_VERSION}.zip',
            'Orbit-Antigravity-Plugin-v${ORBIT_RELEASE_VERSION}.zip',
            'Orbit-Core-Plugin-Suite-v${ORBIT_RELEASE_VERSION}.zip',
            'ORBIT-Claude-Desktop-v${ORBIT_RELEASE_VERSION}.mcpb',
        ):
            with self.subTest(asset=path):
                self.assertIn(path, release_command)
                self.assertIn(path + '.sha256', release_command)

    def test_stable_channel_requires_explicit_manual_release_selection(self):
        workflow = (ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
        self.assertIn("release_type:", workflow)
        self.assertIn("type: choice", workflow)
        self.assertIn("default: prerelease", workflow)
        self.assertIn("          - stable", workflow)
        self.assertIn("RELEASE_TYPE: ${{ inputs.release_type || 'prerelease' }}", workflow)
        self.assertIn('if [[ "$GITHUB_EVENT_NAME" != \'workflow_dispatch\' || "$GITHUB_REF" != \'refs/heads/main\' ]]', workflow)
        self.assertIn('if [[ "$ORBIT_RELEASE_TYPE" == \'prerelease\' ]]; then flags+=(--prerelease); fi', workflow)
        self.assertNotIn("ORBIT_RELEASE_VERSION%%.*", workflow)
        self.assertIn('gh release view "$ORBIT_RELEASE_TAG"', workflow)
        self.assertIn("Existing tag", workflow)

    def test_existing_release_must_match_channel_and_assets_before_success(self):
        workflow = (ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
        self.assertIn("--json isDraft --jq '.isDraft'", workflow)
        self.assertIn("--json isPrerelease --jq '.isPrerelease'", workflow)
        self.assertIn("expected_prerelease=true", workflow)
        self.assertIn("if [[ \"$ORBIT_RELEASE_TYPE\" == 'stable' ]]; then expected_prerelease=false; fi", workflow)
        self.assertIn("incompatible draft/channel state; refusing success", workflow)
        self.assertIn('gh release view "$ORBIT_RELEASE_TAG" --repo "$GITHUB_REPOSITORY" --json assets > "$existing_assets"', workflow)
        self.assertIn('verified="$(python scripts/verify_release_draft_assets.py --version "$ORBIT_RELEASE_VERSION" --assets-json "$existing_assets")"', workflow)
        self.assertIn("Existing published release assets do not match the reviewed source; refusing success", workflow)
        self.assertNotIn("missing expected asset $asset", workflow)

    def test_release_and_recovery_rebuild_candidate_from_canonical_source_explicitly(self):
        release = (ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
        recovery = (ROOT / ".github/workflows/recover-release.yml").read_text(encoding="utf-8")
        preparer = (ROOT / "scripts/prepare_release_candidate.py").read_text(encoding="utf-8")
        self.assertIn("python scripts/prepare_release_candidate.py --rebuild-content-drift", release)
        self.assertIn("python scripts/prepare_release_candidate.py --rebuild-content-drift", recovery)
        self.assertIn("rebuild_content_drift=False", preparer)
        self.assertIn("content_drift and rebuild_content_drift", preparer)

    def test_publication_requires_explicit_manual_dispatch_from_main(self):
        workflow = (ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
        self.assertIn("on:\n  workflow_dispatch:", workflow)
        self.assertNotIn("  push:\n    tags:", workflow)
        self.assertIn("format('v{0}', github.event.inputs.version)", workflow)
        self.assertIn("Run manual releases from the main branch only", workflow)
        self.assertIn("github.event_name == 'workflow_dispatch' && github.ref == 'refs/heads/main'", workflow)
        self.assertNotIn("github.event_name == 'push'", workflow)
        self.assertIn('if [[ "$GITHUB_EVENT_NAME" != \'workflow_dispatch\' || "$GITHUB_REF" != \'refs/heads/main\' ]]', workflow)

    def test_only_the_maintainer_account_can_publish_or_rerun(self):
        account = "github.actor_id == '136071252' && github.triggering_actor == github.actor"
        workflow = (ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
        recovery = (ROOT / ".github/workflows/recover-release.yml").read_text(encoding="utf-8")
        self.assertIn("permissions: {}", workflow)
        self.assertIn("  authorize:", workflow)
        self.assertIn("    permissions: {}", workflow)
        self.assertIn("ACTOR: ${{ github.actor }}", workflow)
        self.assertIn("ACTOR_ID: ${{ github.actor_id }}", workflow)
        self.assertIn("TRIGGERING_ACTOR: ${{ github.triggering_actor }}", workflow)
        # An organization can own the repository, so its owner is not a person.
        self.assertNotIn("repository_owner", workflow)
        self.assertIn("    needs: authorize", workflow)
        self.assertRegex(workflow, r"\n    if: needs\.authorize\.result == 'success' && [^\n]*" + re.escape(account) + r"\n")
        self.assertRegex(recovery, r"\n    if: github\.ref == 'refs/heads/main' && " + re.escape(account) + r"\n")
        self.assertIn("    permissions:\n      contents: write", workflow)
        self.assertNotIn("permissions:\n  contents: write", workflow)

    @unittest.skipUnless(os.name == "posix" and shutil.which("bash"), "needs bash, as the release runner has")
    def test_authorization_script_accepts_one_account_only(self):
        workflow = (ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
        block = re.search(r"Require owner dispatch and rerun\n.*?\n        run: \|\n((?:          [^\n]*\n)+)", workflow, re.S)
        account = re.search(r"RELEASE_ACCOUNT_ID: '(\d+)'", workflow).group(1)
        good = {"EVENT_NAME": "workflow_dispatch", "REF": "refs/heads/main", "ACTOR": "maintainer",
                "ACTOR_ID": account, "TRIGGERING_ACTOR": "maintainer", "RELEASE_ACCOUNT_ID": account}
        cases = [({}, 0),
                 ({"ACTOR_ID": "1"}, 1),  # someone else, also when they took over the name
                 ({"ACTOR_ID": ""}, 1),
                 ({"TRIGGERING_ACTOR": "member"}, 1),
                 ({"TRIGGERING_ACTOR": ""}, 1),
                 ({"ACTOR": "", "TRIGGERING_ACTOR": ""}, 1),
                 ({"REF": "refs/heads/other"}, 1),
                 ({"EVENT_NAME": "push"}, 1)]
        for change, expected in cases:
            with self.subTest(change=change):
                done = subprocess.run(["bash", "-c", textwrap.dedent(block.group(1))],
                                      env={"PATH": os.environ["PATH"], **good, **change}, capture_output=True)
                self.assertEqual(done.returncode, expected, done.stderr)

    def test_publishing_requires_extracted_candidate_smoke_before_tag(self):
        workflow = (ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
        build = workflow.index("Build and verify reproducible release artifacts")
        smoke = workflow.index("Smoke-test extracted release ZIP and disposable installed MCP")
        tag = workflow.index("Confirm tag is immutable or create it")
        self.assertLess(build, smoke)
        checksum = workflow.index("Add checksum for desktop extension")
        self.assertLess(smoke, tag)
        self.assertLess(checksum, tag)
        self.assertIn("run: python scripts/smoke_release_zip.py", workflow)
        self.assertIn('sha256sum "ORBIT-Claude-Desktop-v${ORBIT_RELEASE_VERSION}.mcpb"', workflow)

    def test_release_workflow_generates_build_provenance_attestations(self):
        workflow = (ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
        self.assertIn("id-token: write", workflow)
        self.assertIn("attestations: write", workflow)
        self.assertIn("uses: actions/attest-build-provenance@v2", workflow)
        attest = workflow.split("uses: actions/attest-build-provenance@v2", 1)[1].split("- name: Confirm tag", 1)[0]
        for path in (
            "dist/ORBIT-Universal-Setup-v${{ env.ORBIT_RELEASE_VERSION }}.zip",
            "dist/Orbit-Antigravity-Plugin-v${{ env.ORBIT_RELEASE_VERSION }}.zip",
            "dist/Orbit-Core-Plugin-Suite-v${{ env.ORBIT_RELEASE_VERSION }}.zip",
            "ORBIT-Claude-Desktop-v${{ env.ORBIT_RELEASE_VERSION }}.mcpb",
        ):
            with self.subTest(attested_asset=path):
                self.assertIn(path, attest)



if __name__ == "__main__":
    unittest.main()
