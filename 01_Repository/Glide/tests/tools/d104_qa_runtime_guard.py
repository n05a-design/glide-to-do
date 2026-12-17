# SPDX-License-Identifier: MPL-2.0
"""QA-only import guard. No Tk root is created here (SIGTERM tests depend on it)."""
import hashlib
import importlib.machinery
import json
import os
import platform
from pathlib import Path
import sys
import sysconfig

CONFIG = Path(__file__).with_name('d104_runtime_identity.json')
_INSTALLED = False

def sha(path):
    with open(path, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def check_file(path, digest):
    if sha(path) != digest:
        raise RuntimeError(f'Runtime hash mismatch: {path}')

def explicit_optimization(argv):
    """Recognize an explicit standalone -O before the program, not its args."""
    args = iter(argv[1:])
    for arg in args:
        if arg in ('-c', '-m', '--', '-') or not arg.startswith('-'):
            break
        if arg.startswith(('-c', '-m')):
            break
        if arg in ('-W', '-X', '--check-hash-based-pycs'):
            next(args, None)
            continue
        if arg == '-O':
            return True
    return False


def check_optimization(level, argv, environ):
    # Optimization is not an ABI change. Existing framework defect controls
    # deliberately use -O. Do not silently authorize environment-driven -O
    # or -OO; every allowed optimized process still passes all identity checks.
    if level == 0:
        return
    if level != 1 or environ.get('PYTHONOPTIMIZE', '') not in ('', '0') or not explicit_optimization(argv):
        raise RuntimeError('QA optimization policy: only explicit -O defect controls allowed')


def check_identity(cfg):
    check_optimization(sys.flags.optimize, sys.orig_argv, os.environ)
    if (sys.platform != 'darwin' or sys.implementation.name != 'cpython' or
            list(sys.version_info[:3]) != cfg['python'] or
            sysconfig.get_config_var('SOABI') != cfg['soabi'] or
            platform.machine() != cfg['machine'] or
            Path(sys.base_prefix).resolve() != Path(cfg['base_prefix']).resolve() or
            Path(sys.prefix).resolve() != Path(cfg['venv']).resolve() or
            Path(sys.executable).absolute() != Path(cfg['executable']).absolute()):
        raise RuntimeError('QA interpreter / ABI / prefix mismatch')
    check_file(cfg['extension'], cfg['extension_sha256'])
    for path, digest in cfg['libraries'].items():
        check_file(path, digest)

def loaded_images():
    import ctypes
    dyld = ctypes.CDLL(None)
    count = dyld._dyld_image_count
    count.restype = ctypes.c_uint32
    name = dyld._dyld_get_image_name
    name.argtypes = [ctypes.c_uint32]
    name.restype = ctypes.c_char_p
    return {str(Path(os.fsdecode(raw)).resolve()) for i in range(count()) if (raw := name(i))}

def verify_loaded(module, cfg, images=None):
    if Path(module.__file__).resolve() != Path(cfg['extension']).resolve():
        raise RuntimeError('Wrong _tkinter module loaded')
    check_identity(cfg)
    # Both dyld paths and injected test inventories must use the same
    # canonical filesystem identity (macOS /tmp -> /private/tmp).
    actual = {str(Path(p).resolve()) for p in (loaded_images() if images is None else images)}
    expected = {str(Path(p).resolve()) for p in cfg['libraries']}
    if not expected <= actual:
        raise RuntimeError(f'Expected native dylibs not loaded: {expected - actual}')
    def is_tk_library(p):
        low = p.lower()
        base = Path(low).name
        return base.startswith(('libtcl', 'libtk')) or '/tk.framework/' in low or '/tcl.framework/' in low
    foreign = {p for p in actual if is_tk_library(p)} - expected
    if foreign:
        raise RuntimeError(f'Unexpected Tcl/Tk images: {foreign}')
    if (module.TCL_VERSION, module.TK_VERSION) != ('9.1', '9.1'):
        raise RuntimeError('Unexpected compiled Tcl/Tk version')
    return sorted(expected)

def record(event, cfg, **data):
    row = json.dumps(dict(event=event, pid=os.getpid(), ppid=os.getppid(), **data), sort_keys=True) + '\n'
    fd = os.open(cfg['log'], os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
    try:
        os.write(fd, row.encode())
    finally:
        os.close(fd)

def fail(exc, cfg):
    try:
        record('FAIL', cfg, error=str(exc))
    finally:
        print(f'D104 QA runtime guard: {exc}', file=sys.stderr, flush=True)
        os._exit(78)  # .pth exceptions must not be swallowed by site.py

class Loader(importlib.machinery.ExtensionFileLoader):
    def __init__(self, path, cfg):
        super().__init__('_tkinter', path)
        self.cfg = cfg
    def create_module(self, spec):
        try:
            check_identity(self.cfg)
            return super().create_module(spec)
        except Exception as exc:
            fail(exc, self.cfg)
    def exec_module(self, module):
        try:
            super().exec_module(module)
            images = verify_loaded(module, self.cfg)
            record('TK_IMPORT', self.cfg, extension=module.__file__, sha256=self.cfg['extension_sha256'], libraries=images)
        except Exception as exc:
            fail(exc, self.cfg)

class Finder:
    def __init__(self, cfg):
        self.cfg = cfg
    def find_spec(self, fullname, path=None, target=None):
        if fullname == '_tkinter':
            import importlib.util
            return importlib.util.spec_from_file_location(fullname, self.cfg['extension'], loader=Loader(self.cfg['extension'], self.cfg))
        return None

def install():
    global _INSTALLED
    if _INSTALLED:
        return
    cfg = {'log': str(CONFIG.with_name('d104_guard_failure.jsonl'))}
    try:
        cfg = json.loads(CONFIG.read_text())
        check_identity(cfg)
        if '_tkinter' in sys.modules:
            raise RuntimeError('_tkinter imported before QA guard')
        sys.meta_path.insert(0, Finder(cfg))
        _INSTALLED = True
        record('START', cfg, executable=sys.executable, prefix=sys.prefix, isolated=sys.flags.isolated, optimize=sys.flags.optimize, explicit_optimization=explicit_optimization(sys.orig_argv), pythonpath=os.environ.get('PYTHONPATH'))
    except Exception as exc:
        fail(exc, cfg)

def pinned_signal_contract():
    """Only the independently selected and verified pinned runtime has this contract."""
    import _tkinter
    cfg = json.loads(CONFIG.read_text())
    verify_loaded(_tkinter, cfg)
    if cfg.get('contract_version') != 1:
        raise RuntimeError('Unqualified QA contract version')
    if cfg['tk_pin'] != '3f45110c0a568b70f2ebd5412f215e87d199bc7d':
        raise RuntimeError('Unqualified Tk source pin')
    return 'preserve-preinstalled-handler'
