################
# Created/Changed using: Crush:GPT 6.1 Sol
# TODO: HUMAN VERIFICATION PENDING :FIXME
################
import asyncio
import hashlib
import tempfile
import unittest
from contextlib import chdir
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import pacman


class TestPacman(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.output = self.root / "tool.tar.gz"
        self.payload = b"downloaded archive"
        self.pkgs = {
            "owner/repo": {
                "version": "v1",
                "pattern": "*linux*",
                "output": str(self.output),
                "sha256": hashlib.sha256(self.payload).hexdigest(),
            }
        }

    def test_valid_checksum_preserves_bytes_and_permissions(self) -> None:
        self.output.write_bytes(self.payload)
        mode = self.output.stat().st_mode
        pacman.checksum_verifier(self.pkgs)
        self.assertEqual(self.output.read_bytes(), self.payload)
        self.assertEqual(self.output.stat().st_mode, mode)
        self.assertEqual(list(self.root.iterdir()), [self.output])

    def test_mismatch_deletes_only_download(self) -> None:
        self.output.write_bytes(b"invalid")
        other = self.root / "keep"
        other.write_bytes(b"untouched")
        pacman.checksum_verifier(self.pkgs)
        self.assertFalse(self.output.exists())
        self.assertEqual(other.read_bytes(), b"untouched")

    def test_async_api_download_and_cli(self) -> None:
        config = self.root / "pacman.toml"
        config.write_text(
            '["owner/repo"]\n'
            + "\n".join(
                f'{key} = "{value}"'
                for key, value in self.pkgs["owner/repo"].items()
            ),
            encoding="utf-8",
        )
        assets = [
            SimpleNamespace(name="mac", browser_download_url="unused"),
            SimpleNamespace(name="linux", browser_download_url="mock://asset"),
        ]

        def retrieve(url: str, filename: str) -> None:
            self.assertEqual(url, "mock://asset")
            Path(filename).write_bytes(self.payload)

        with (
            mock.patch.object(pacman, "GhApi") as api,
            mock.patch.object(
                pacman, "urlretrieve", side_effect=retrieve
            ) as get,
            chdir(self.root),
        ):
            api.return_value.repos = mock.Mock()
            api.return_value.repos.get_release_by_tag = mock.AsyncMock(
                return_value=SimpleNamespace(id=42)
            )
            api.return_value.repos.list_release_assets = mock.AsyncMock(
                return_value=assets
            )
            with self.assertRaises(SystemExit) as exit_status:
                pacman.app([])
            self.assertEqual(exit_status.exception.code, 0)
            api.assert_called_once_with(owner="owner", repo="repo")
            api.return_value.repos.get_release_by_tag.assert_awaited_once_with(
                "v1"
            )
            api.return_value.repos.list_release_assets.assert_awaited_once_with(
                42, per_page=100
            )
            get.assert_called_once_with("mock://asset", str(self.output))
        self.assertEqual(self.output.read_bytes(), self.payload)

    def test_download_failure_skips_verification(self) -> None:
        with (
            mock.patch.object(
                pacman, "download_packages", side_effect=RuntimeError("failed")
            ),
            mock.patch.object(pacman, "checksum_verifier") as verify,
            mock.patch.object(pacman.tomllib, "load", return_value=self.pkgs),
            mock.patch.object(Path, "open", mock.mock_open()),
            self.assertRaises(RuntimeError),
        ):
            pacman.main()
        verify.assert_not_called()

    def test_empty_packages(self) -> None:
        with mock.patch.object(pacman, "GhApi") as api:
            asyncio.run(pacman.download_packages({}))
        api.assert_not_called()


if __name__ == "__main__":
    unittest.main()
