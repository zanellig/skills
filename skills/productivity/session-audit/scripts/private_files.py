"""Keeps the audit's folders and files readable only by the user who runs it (on Windows, also SYSTEM and Administrators)."""
import contextlib, os, re, subprocess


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
def replacing(path):
    """Write a new file that takes path's place at the end. The old file, with any access granted on it, stays whole until then."""
    new = f'{path}.new'
    if os.path.lexists(new):
        os.remove(new)
    try:
        with open(new, 'x', encoding='utf-8', opener=lambda p, flags: os.open(p, flags, 0o600)) as f:
            yield f
        os.replace(new, path)
    except BaseException:
        if os.path.lexists(new):
            os.remove(new)
        raise
