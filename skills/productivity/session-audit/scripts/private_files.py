"""Keeps the audit's files private and whole: readable only by the user who runs it (on Windows, also SYSTEM and
Administrators), and never a silent mix of two runs."""
import contextlib, os, re, subprocess, sys

INCOMPLETE = 'INCOMPLETE.txt'


def restrict(path):
    """Replace all access to an existing file or dir in one step: when it fails, the access it had before still stands."""
    is_dir = os.path.isdir(path)
    if os.name != 'nt':
        os.chmod(path, 0o700 if is_dir else 0o600)
        return
    # chmod sets no access rights on Windows, and icacls needs several steps, one of which restores the parent's grants.
    import ctypes
    from ctypes import wintypes
    whoami = os.path.join(os.environ['SystemRoot'], 'System32', 'whoami.exe')
    me = re.search(r'S-1-[\d-]+', subprocess.run([whoami, '/user'], check=True, capture_output=True, text=True).stdout).group()
    # Protected (P): inherits nothing. FA is full access; OICI passes it on to what is created inside.
    sddl = 'D:P' + ''.join(f"(A;{'OICI' if is_dir else ''};FA;;;{who})" for who in ('SY', 'BA', me))
    native = os.path.abspath(path)
    if not native.startswith('\\\\?\\'):  # the form that has no 260-character limit
        native = '\\\\?\\UNC' + native[1:] if native.startswith('\\\\') else '\\\\?\\' + native
    api = ctypes.WinDLL('advapi32', use_last_error=True)
    descriptor, acl, flag = ctypes.c_void_p(), ctypes.c_void_p(), wintypes.BOOL()
    if not api.ConvertStringSecurityDescriptorToSecurityDescriptorW(sddl, 1, ctypes.byref(descriptor), None):
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        if not api.GetSecurityDescriptorDacl(descriptor, ctypes.byref(flag), ctypes.byref(acl), ctypes.byref(flag)):
            raise ctypes.WinError(ctypes.get_last_error())
        file_object, protected_dacl = 1, wintypes.DWORD(0x80000004)
        error = api.SetNamedSecurityInfoW(ctypes.c_wchar_p(native), file_object, protected_dacl, None, None, acl, None)
        if error:
            raise ctypes.WinError(error)
    finally:
        ctypes.WinDLL('kernel32').LocalFree(descriptor)


def private_dir(path, old_files=()):
    """Create the dir, or take over an existing one along with the named files an earlier run may have left in it."""
    os.makedirs(path, exist_ok=True)
    restrict(path)
    for f in (os.path.join(path, name) for name in old_files):
        if os.path.isfile(f) and not os.path.islink(f):
            restrict(f)


@contextlib.contextmanager
def replacing(*paths):
    """Write new files that take the places of paths, all in one dir, at the end. Until then the old files stay whole.

    Several files cannot change places in one step, so a note marks the dir while they do. A run that dies there
    leaves the note behind, and require_whole refuses the dir until a later run completes.
    """
    note = os.path.join(os.path.dirname(paths[0]), INCOMPLETE)
    new = [f'{p}.new' for p in paths]

    def owner_only(path, flags):
        return os.open(path, flags, 0o600)

    def discard():
        for n in filter(os.path.lexists, new):
            os.remove(n)

    discard()
    try:
        with contextlib.ExitStack() as files:
            yield [files.enter_context(open(n, 'x', encoding='utf-8', opener=owner_only)) for n in new]
        if len(paths) > 1:
            with open(note, 'w', encoding='utf-8', opener=owner_only) as f:
                f.write('extract.py stopped before it finished. Run it again.\n')
        for n, p in zip(new, paths):
            os.replace(n, p)
        if len(paths) > 1:
            os.remove(note)
    except BaseException:
        discard()
        raise


def require_whole(path):
    """Stop when the files in the dir may come from two different runs."""
    if os.path.lexists(os.path.join(path, INCOMPLETE)):
        sys.exit(f'The audit in {path} is incomplete: extract.py stopped while it was replacing the old files. Run extract.py again.')
