# SPDX-License-Identifier: MPL-2.0
"""Prepare a dedicated Aqua QA interpreter from a verified runtime build.

Official mode accepts only the pinned CPython 3.14 contract. Experimental
3.15.3 is opt-in and does not change the runtime builder or release contract.
Neither the base interpreter nor a package-build venv is modified.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import sysconfig
import time

HERE = Path(__file__).resolve().parent
APP = HERE.parents[1]
EXP_PIN = '3c3c05ec04b647b404a16fc93ec6ab8bd2e1e2d3'
LIBS = ('runtime/lib/libtcl9.1.dylib', 'runtime/lib/libtcl9tk9.1.dylib')

def sha(path):
    with open(path, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def clean_env():
    return {k:v for k,v in os.environ.items() if k not in ('PYTHONPATH','PYTHONHOME','PYTHONOPTIMIZE','TCL_LIBRARY','TK_LIBRARY','TCLLIBPATH') and not k.startswith('DYLD_')}

def check_manifest(manifest, expected_pins, patches, extension_name, version):
    m = json.loads(manifest.read_text(encoding='utf-8'))
    root = manifest.parent.resolve()
    if (m['python'],m['platform'],m['machine'],m['native_backend']) != (version,'darwin','arm64','Aqua'):
        raise ValueError('Runtime platform / Python / backend mismatch')
    if m['quellpins'] != expected_pins or m['runtime_patches'] != patches:
        raise ValueError('Runtime source or patch provenance mismatch')
    if Path(m['runtime']).resolve() != root/'runtime' or Path(m['extension']).resolve() != root/'python-extension'/extension_name:
        raise ValueError('Runtime manifest is not bound to its original build paths')
    inventory = m['sha256']
    actual = {p.relative_to(root).as_posix() for folder in ('runtime','python-extension') for p in (root/folder).rglob('*') if p.is_file()}
    if set(inventory) != actual or not set((*LIBS,'python-extension/'+extension_name)) <= actual:
        raise ValueError('Runtime file inventory mismatch')
    for rel,digest in inventory.items():
        path = (root/rel).resolve()
        if not path.is_relative_to(root) or sha(path) != digest:
            raise ValueError('Runtime hash or path mismatch: '+rel)
    return m

def run(py, args, env, log, expected=0):
    started=time.monotonic()
    with log.open('wb') as stream:
        rc=subprocess.run([str(py),'-B',*args],env=env,stdout=stream,stderr=subprocess.STDOUT,timeout=90).returncode
    if rc!=expected:
        raise RuntimeError(f'{log.name}: {rc}, expected {expected}')
    return {'exitcode':rc,'seconds':round(time.monotonic()-started,4)}

def runtime_probe_code(runtime_root):
    """Convert Tcl values at the Python boundary, before path and JSON checks."""
    return """import tkinter as t, _tkinter, json
from pathlib import Path
r = t.Tk()
try:
    r.withdraw()
    d = dict(tk=str(r.tk.call('package', 'provide', 'Tk')),
             tcl=str(r.tk.call('info', 'patchlevel')),
             backend=str(r.tk.call('tk', 'windowingsystem')),
             tcl_library=str(Path(str(r.tk.call('info', 'library'))).resolve()),
             tk_library=str(Path(str(r.tk.globalgetvar('tk_library'))).resolve()),
             extension=str(_tkinter.__file__))
finally:
    r.destroy()
print(json.dumps(d), flush=True)
if (d['tk'], d['tcl'], d['backend']) != ('9.1.0', '9.1.0', 'aqua'):
    raise RuntimeError('Unexpected Tcl/Tk patchlevel or backend: ' + repr(d))
expected_root = Path(""" + repr(str(Path(runtime_root).resolve())) + """)
for key in ('tcl_library', 'tk_library'):
    path = Path(d[key])
    if not path.is_dir() or not path.is_relative_to(expected_root):
        raise RuntimeError('Unexpected Tcl/Tk script library: ' + key + '=' + str(path))
"""

def prepare(manifest, target, exploratory=False):
    if sys.flags.optimize != 0:
        raise ValueError('QA preparation must run without optimization')
    if sys.platform!='darwin' or platform.machine()!='arm64' or sys.implementation.name!='cpython':
        raise ValueError('Native CPython macOS arm64 required')
    if sysconfig.get_config_var('Py_DEBUG') or sysconfig.get_config_var('Py_GIL_DISABLED'):
        raise ValueError('Regular release ABI required')
    sys.path.insert(0,str(APP/'packaging/runtime'))
    from runtime_contract import PINS,PYTHON_PINS,python_pin
    version=platform.python_version()
    if exploratory:
        if version!='3.15.3': raise ValueError('Exploratory mode requires 3.15.3')
        pin=EXP_PIN
    else:
        if version not in PYTHON_PINS: raise ValueError('Official CPython version not qualified')
        pin=python_pin(version,(Path(sysconfig.get_path('include'))/'patchlevel.h').read_text(encoding='utf-8'))
    defs=json.loads((APP/'packaging/runtime/patches.json').read_text(encoding='utf-8'))
    if defs['tk_pin']!=PINS['tk']: raise ValueError('Patch pin mismatch')
    patches=[p for p in defs['patches'] if p['platform'] in ('darwin','all')]
    for p in patches:
        if sha(APP/'packaging/runtime'/p['patch']) != p['patch_sha256']: raise ValueError('Repository patch hash mismatch')
    manifest=manifest.resolve(); root=manifest.parent
    extension_name='_tkinter'+sysconfig.get_config_var('EXT_SUFFIX')
    pins={**PINS,'python':pin}
    m=check_manifest(manifest,pins,patches,extension_name,version)
    target=target.resolve()
    if target.exists() or target.is_relative_to(APP.parents[1]) or target.is_relative_to(root) or any('onedrive' in p.lower() for p in target.parts):
        raise ValueError('New external local QA directory required')
    target.mkdir(parents=True); evidence=target/'evidence'; evidence.mkdir(); venv=target/'venv'
    env=clean_env()
    subprocess.run([sys.executable,'-I','-B','-m','venv','--without-pip',str(venv)],env=env,check=True)
    py=venv/'bin/python'
    info=json.loads(subprocess.check_output([py,'-I','-B','-c','import json,sys,sysconfig;print(json.dumps(dict(site=sysconfig.get_path("purelib"),prefix=sys.prefix,base_prefix=sys.base_prefix,soabi=sysconfig.get_config_var("SOABI"))))'],env=env,text=True))
    site=Path(info['site']).resolve()
    if not site.is_relative_to(venv) or Path(info['prefix']).resolve()!=venv: raise ValueError('Wrong venv site directory')
    ext=site/extension_name; shutil.copy2(m['extension'],ext)
    cfg=dict(contract_version=1,scope='EXPLORATORY_315' if exploratory else 'OFFICIAL_CPYTHON_314',python=list(sys.version_info[:3]),soabi=info['soabi'],machine='arm64',base_prefix=info['base_prefix'],venv=str(venv),executable=str(py),extension=str(ext),extension_sha256=m['sha256']['python-extension/'+extension_name],libraries={str((root/p).resolve()):m['sha256'][p] for p in LIBS},tk_pin=PINS['tk'],manifest_sha256=sha(manifest),log=str(evidence/'runtime-processes.jsonl'))
    config=site/'d104_runtime_identity.json'; config.write_text(json.dumps(cfg,indent=2),encoding='utf-8')
    shutil.copy2(HERE/'d104_qa_runtime_guard.py',site/'d104_qa_runtime_guard.py')
    guard=site/'d104_qa_runtime_guard.py'
    (site/'00_d104_runtime_guard.pth').write_text('import sys; sys.path.insert(0, '+repr(str(site))+'); exec('+repr('try:\n import d104_qa_runtime_guard; d104_qa_runtime_guard.install()\nexcept BaseException as e:\n import os; print("D104 guard bootstrap failed:", e, file=sys.stderr, flush=True); os._exit(78)')+'); sys.path.remove('+repr(str(site))+')\n',encoding='utf-8')
    shutil.copy2(config,evidence/'runtime-identity.json'); shutil.copy2(manifest,evidence/'runtime-bau.json')
    shadow=target/'shadow'; shadow.mkdir(); (shadow/'_tkinter.py').write_text('raise RuntimeError("Wrong runtime")\n'); (shadow/'sitecustomize.py').write_text('pass\n')
    probe=runtime_probe_code(root/'runtime')
    steps={}
    for name,flags,e in [('normal',[],env),('shadow',[],dict(env,PYTHONPATH=str(shadow))),('isolated',['-I'],dict(env,PYTHONPATH=str(shadow))),('optimized',['-O'],env)]:
        steps[name]=run(py,[*flags,'-c',probe],e,evidence/(name+'.log'))
    for name, flags, probe_env in [('double-optimize',['-OO'],env), ('implicit-optimize',[],dict(env,PYTHONOPTIMIZE='1'))]:
        steps[name]=run(py,[*flags,'-c','print("UNEXPECTED_USER_CODE")'],probe_env,evidence/(name+'.log'),78)
        raw=(evidence/(name+'.log')).read_text()
        if 'UNEXPECTED_USER_CODE' in raw or 'QA optimization policy:' not in raw:
            raise ValueError('Unexpected optimization negative control: '+name)
    try:
        config.write_text(json.dumps({**cfg,'extension_sha256':'0'*64}),encoding='utf-8')
        steps['tamper']=run(py,['-I','-c','print("UNEXPECTED_USER_CODE")'],env,evidence/'tamper.log',78)
        if 'UNEXPECTED_USER_CODE' in (evidence/'tamper.log').read_text(): raise ValueError('Tamper probe reached user code')
    finally: config.write_text(json.dumps(cfg,indent=2),encoding='utf-8')
    check_manifest(manifest,pins,patches,extension_name,version)
    receipt=dict(scope=cfg['scope'],python=str(py),steps=steps,guard_sha256=sha(guard),manifest_sha256=sha(manifest),limits='Site-enabled venv only; -S and foreign interpreters not qualified; no full gate')
    (evidence/'prepare.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
    print('QA_RUNTIME_PREPARED',py,flush=True)

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--runtime-bau',type=Path,required=True); p.add_argument('--ziel',type=Path,required=True); p.add_argument('--explorativ-315',action='store_true'); a=p.parse_args(); prepare(a.runtime_bau,a.ziel,a.explorativ_315)

if __name__=='__main__': main()
