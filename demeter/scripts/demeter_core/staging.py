"""Same-filesystem staging with inheritable Windows directory permissions."""

from contextlib import contextmanager
import os
from pathlib import Path
import secrets
import shutil
import stat
import tempfile


_WINDOWS = os.name == 'nt'


@contextmanager
def staging_directory(*, prefix, dir):
    """Yield a temporary directory in ``dir`` and remove it on context exit.

    Python 3.13's Windows mkdir(mode=0o700), used by tempfile, creates a protected
    ACL that can exclude a restricted build token. An exclusively created random
    directory with the parent's inherited ACL works for that token. POSIX keeps
    tempfile's private 0o700 directory. Neither branch changes existing ACLs.
    """
    if not isinstance(prefix, str) or any(character in prefix for character in '/\\:'):
        raise ValueError('Staging prefix must be a filename prefix, not a path.')
    parent = Path(dir).resolve()
    if not _WINDOWS:
        with tempfile.TemporaryDirectory(prefix=prefix, dir=parent) as temporary:
            yield Path(temporary)
        return
    for _ in range(100):
        temporary = parent / (prefix + secrets.token_hex(16))
        try:
            # Omit mode=0o700: use the target parent's normal inherited Windows ACL.
            os.mkdir(temporary)
        except FileExistsError:
            continue
        break
    else:
        raise FileExistsError('Could not create a unique staging directory.')
    try:
        yield temporary
    finally:
        # Refuse an unexpected replacement that resolves outside the named parent.
        if temporary.resolve().parent != parent:
            raise ValueError('Refusing to remove a staging path outside its parent.')
        def remove_readonly(function, path, exception):
            if not issubclass(exception[0], PermissionError):
                raise exception[1]
            if not Path(path).resolve().is_relative_to(temporary.resolve()):
                raise ValueError('Refusing to modify a path outside the staging directory.')
            # copy2 can preserve the Windows read-only attribute. Clear that
            # attribute for cleanup without changing the directory's DACL.
            os.chmod(path, stat.S_IWRITE)
            function(path)
        shutil.rmtree(temporary, onerror=remove_readonly)
