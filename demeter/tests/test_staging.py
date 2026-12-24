import importlib.util
import os
from pathlib import Path
import stat
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('test_demeter_staging', ROOT / 'skills/actions/compile-article/scripts/staging.py')
staging = importlib.util.module_from_spec(spec)
spec.loader.exec_module(staging)


class StagingTests(unittest.TestCase):
    def test_windows_branch_supports_nested_writes_and_cleans_success_and_failure(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(staging, '_WINDOWS', True):
            parent = Path(directory).resolve()
            with staging.staging_directory(prefix='.build-', dir=parent) as temporary:
                self.assertEqual(temporary.parent, parent)
                (temporary / 'nested').mkdir()
                (temporary / 'nested/page.html').write_text('Output', encoding='utf-8')
                created = temporary
            self.assertFalse(created.exists())
            with self.assertRaisesRegex(RuntimeError, 'Build failed'):
                with staging.staging_directory(prefix='.build-', dir=parent) as temporary:
                    created = temporary
                    (temporary / 'partial.txt').write_text('Partial', encoding='utf-8')
                    raise RuntimeError('Build failed')
            self.assertFalse(created.exists())

    def test_exclusive_creation_retries_collisions_without_touching_other_files(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(staging, '_WINDOWS', True):
            parent = Path(directory).resolve()
            occupied = parent / '.build-collision'
            occupied.mkdir()
            (occupied / 'keep.txt').write_text('Keep', encoding='utf-8')
            with patch.object(staging.secrets, 'token_hex', side_effect=['collision', 'new']):
                with staging.staging_directory(prefix='.build-', dir=parent) as temporary:
                    self.assertEqual(temporary, parent / '.build-new')
            self.assertEqual((occupied / 'keep.txt').read_text(encoding='utf-8'), 'Keep')
            self.assertFalse((parent / '.build-new').exists())

    @unittest.skipIf(os.name == 'nt', 'POSIX permission bits require POSIX')
    def test_posix_staging_remains_private(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(staging, '_WINDOWS', False):
            with staging.staging_directory(prefix='.build-', dir=directory) as temporary:
                self.assertEqual(stat.S_IMODE(temporary.stat().st_mode), 0o700)
                created = temporary
            self.assertFalse(created.exists())

    @unittest.skipUnless(os.name == 'nt', 'Windows read-only attributes require Windows')
    def test_cleanup_preserves_tempfile_readonly_file_handling(self):
        with tempfile.TemporaryDirectory() as directory:
            with staging.staging_directory(prefix='.build-', dir=directory) as temporary:
                asset = temporary / 'readonly.css'
                asset.write_text('body {}', encoding='utf-8')
                asset.chmod(stat.S_IREAD)
                created = temporary
            self.assertFalse(created.exists())

    def test_prefix_cannot_escape_the_chosen_parent(self):
        with tempfile.TemporaryDirectory() as directory:
            for prefix in ('../outside', '..\\outside', 'C:outside'):
                with self.subTest(prefix=prefix), self.assertRaises(ValueError):
                    with staging.staging_directory(prefix=prefix, dir=directory):
                        self.fail('Invalid prefix was accepted')
