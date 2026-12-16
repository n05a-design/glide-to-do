# SPDX-License-Identifier: MPL-2.0
"""Portable regression checks for the D104 Aqua QA runtime tools.

Uses synthetic manifests and subprocesses; does not qualify native Aqua.
Run with a regular, non-optimized Python interpreter, not the QA venv.
"""
import ast
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from types import SimpleNamespace

TOOLS = Path(__file__).resolve().parent


def load(name):
    spec = importlib.util.spec_from_file_location(name, TOOLS / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


q = load("qa_runtime_macos")
g = load("d104_qa_runtime_guard")


class D104RuntimeToolsTests(unittest.TestCase):
    def test_manifest_and_tamper(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); ext='_tkinter.test.so'; files=[*q.LIBS,'python-extension/'+ext]
            for i,n in enumerate(files):
                f=root/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(bytes([i]))
            manifest=root/'runtime-bau.json'; pins={'tk':'pin','tcl':'pin','python':'pin'}; patches=[{'id':'p'}]
            m=dict(python='3.14.5',platform='darwin',machine='arm64',native_backend='Aqua',quellpins=pins,runtime_patches=patches,runtime=str(root/'runtime'),extension=str(root/'python-extension'/ext),sha256={n:q.sha(root/n) for n in files})
            manifest.write_text(json.dumps(m)); self.assertEqual(q.check_manifest(manifest,pins,patches,ext,'3.14.5'),m)
            with self.assertRaisesRegex(ValueError,'provenance'):q.check_manifest(manifest,{'tk':'other'},patches,ext,'3.14.5')
            with self.assertRaisesRegex(ValueError,'provenance'):q.check_manifest(manifest,pins,[],ext,'3.14.5')
            (root/'runtime/unlisted').write_text('extra')
            with self.assertRaisesRegex(ValueError,'inventory'):q.check_manifest(manifest,pins,patches,ext,'3.14.5')
            (root/'runtime/unlisted').unlink(); (root/files[0]).write_text('wrong')
            with self.assertRaisesRegex(ValueError,'hash'):q.check_manifest(manifest,pins,patches,ext,'3.14.5')

    def test_guard_normalizes_and_rejects_foreign(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); real=root/'real';real.mkdir();alias=root/'alias';alias.symlink_to(real,target_is_directory=True)
            ext=real/'_tkinter.so';ext.write_text('x'); libs=[real/'libtcl9.1.dylib',real/'libtcl9tk9.1.dylib']
            for f in libs:f.write_text('x')
            cfg={'extension':str(ext),'libraries':{str(alias/f.name):g.sha(f) for f in libs}}
            mod=SimpleNamespace(__file__=str(ext),TCL_VERSION='9.1',TK_VERSION='9.1')
            with patch.object(g,'check_identity'):
                self.assertEqual(g.verify_loaded(mod,cfg,{str(f) for f in libs}),sorted(str(f.resolve()) for f in libs))
                with self.assertRaises(RuntimeError):g.verify_loaded(mod,cfg,{str(f) for f in libs}|{str(root/'libtk9.0.dylib')})

    def test_guard_with_aliased_temporary_root(self):
        # macOS tempfile may return /var/folders instead of /private/var/folders.
        # Model that alias on any host; assert against an independent real root.
        with tempfile.TemporaryDirectory() as d:
            real_root=Path(d).resolve()/"private"; real_root.mkdir()
            alias_root=Path(d).resolve()/"var"; alias_root.symlink_to(real_root,target_is_directory=True)
            ext=alias_root/"_tkinter.so"; ext.write_text("x")
            libs=[alias_root/"libtcl9.1.dylib",alias_root/"libtcl9tk9.1.dylib"]
            for f in libs: f.write_text("x")
            cfg={"extension":str(ext),"libraries":{str(f):g.sha(f) for f in libs}}
            mod=SimpleNamespace(__file__=str(ext),TCL_VERSION="9.1",TK_VERSION="9.1")
            expected=sorted(str(real_root/f.name) for f in libs)
            self.assertNotEqual(sorted(str(f) for f in libs),expected)
            with patch.object(g,"check_identity"):
                self.assertEqual(g.verify_loaded(mod,cfg,{str(f) for f in libs}),expected)
                self.assertEqual(g.verify_loaded(mod,cfg,set(expected)),expected)
                foreign=Path(d).resolve()/"foreign"; foreign.mkdir()
                other=foreign/libs[0].name; other.write_bytes(libs[0].read_bytes())
                with self.assertRaisesRegex(RuntimeError,"Unexpected Tcl/Tk images"):
                    g.verify_loaded(mod,cfg,set(expected)|{str(other)})
                with self.assertRaisesRegex(RuntimeError,"Expected native dylibs not loaded"):
                    g.verify_loaded(mod,cfg,{str(other),str(real_root/libs[1].name)})

    def test_tcl_object_probe_and_negative_controls(self):
        # Real Tcl_Obj values, no Tk GUI required. Only the root facade is simulated.
        import tkinter as tk
        import sys
        import io
        from contextlib import redirect_stdout
        with tempfile.TemporaryDirectory() as d:
            base=Path(d).resolve(); runtime=base/'runtime'; runtime.mkdir()
            tcl_dir=runtime/'lib/tcl9.1'; tk_dir=runtime/'lib/tk9.1'
            foreign=base/'foreign'; missing=runtime/'missing'
            for path in (tcl_dir,tk_dir,foreign): path.mkdir(parents=True,exist_ok=True)
            interp=tk.Tcl()
            def typed(path):
                value=interp.call('file','normalize',str(path))
                # Tcl versions may return either a string or a Tcl_Obj.
                if not isinstance(value, str):
                    with self.assertRaises(TypeError):
                        Path(value)
                return value
            class TclObjectLike:
                def __init__(self, value):
                    self.value = value
                def __str__(self):
                    return str(self.value)
            with self.assertRaises(TypeError):
                Path(TclObjectLike(tcl_dir))
            class Root:
                def __init__(self, tcl=tcl_dir, tk_path=tk_dir, version='9.1.0', backend='aqua', tcl_version='9.1.0'):
                    self.destroyed=False; self.tk=self
                    self.values={('package','provide','Tk'):version,('info','patchlevel'):tcl_version,('tk','windowingsystem'):backend,('info','library'):typed(tcl)}
                    self.tk_path=typed(tk_path)
                def call(self,*args): return self.values[args]
                def globalgetvar(self,name):
                    assert name=='tk_library'; return self.tk_path
                def withdraw(self): pass
                def destroy(self): self.destroyed=True
            def run_probe(root):
                with patch.dict(sys.modules,{'tkinter':SimpleNamespace(Tk=lambda:root),'_tkinter':SimpleNamespace(__file__='/fixture/_tkinter.so')}), redirect_stdout(io.StringIO()) as output:
                    exec(compile(q.runtime_probe_code(runtime),'<runtime_probe>','exec'),{})
                return json.loads(output.getvalue())
            good=Root(); receipt=run_probe(good)
            opaque=Root(); opaque.values[("info", "library")]=TclObjectLike(tcl_dir); opaque.tk_path=TclObjectLike(tk_dir)
            self.assertEqual(run_probe(opaque),receipt)
            self.assertTrue(good.destroyed)
            self.assertEqual(receipt['tk_library'],str(tk_dir))
            self.assertEqual(receipt['tcl_library'],str(tcl_dir))
            self.assertEqual((receipt['tk'],receipt['tcl'],receipt['backend']),('9.1.0','9.1.0','aqua'))
            for bad,reason in ((Root(tcl=foreign),'script library'),(Root(tk_path=foreign),'script library'),(Root(tk_path=missing),'script library'),(Root(version='9.0.3'),'patchlevel'),(Root(tcl_version='9.0.3'),'patchlevel'),(Root(backend='x11'),'backend')):
                with self.subTest(reason=reason,values=bad.values):
                    with self.assertRaisesRegex(RuntimeError,reason): run_probe(bad)
                    self.assertTrue(bad.destroyed)

    def test_explicit_optimization_policy(self):
        import os, sys, subprocess
        # Actual interpreter flags and orig_argv, not simulated flag values.
        code = ("import importlib.util,sys,os; "
                "s=importlib.util.spec_from_file_location('guard',"+repr(str(TOOLS/'d104_qa_runtime_guard.py'))+"); "
                "g=importlib.util.module_from_spec(s);s.loader.exec_module(g); "
                "g.check_optimization(sys.flags.optimize,sys.orig_argv,os.environ);print('USER_CODE')")
        clean={k:v for k,v in os.environ.items() if k not in ('PYTHONOPTIMIZE','PYTHONPATH','PYTHONHOME')}
        for flags, env, good in (([],clean,True),(['-O'],clean,True),(['-I','-O'],clean,True),(['-OO'],clean,False),([],dict(clean,PYTHONOPTIMIZE='1'),False),(['-O'],dict(clean,PYTHONOPTIMIZE='1'),False)):
            with self.subTest(flags=flags,good=good):
                proc=subprocess.run([sys.executable,'-B',*flags,'-c',code],env=env,capture_output=True,text=True,timeout=10)
                self.assertEqual(proc.returncode==0,good,proc.stderr)
                self.assertEqual('USER_CODE' in proc.stdout,good)
                if not good: self.assertIn('QA optimization policy:',proc.stderr)
        for argv in (['python','-c','print(1)','-O'],['python','-m','module','-O'],['python','script.py','-O'],['python','-X','-O','script.py'],['python','-W','-O','script.py']):
            with self.subTest(argv=argv):
                self.assertFalse(g.explicit_optimization(argv))
                with self.assertRaisesRegex(RuntimeError,'optimization policy'):g.check_optimization(1,argv,{})

    def test_optimization_does_not_bypass_identity(self):
        import sys, platform, sysconfig
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); ext=root/'_tkinter.so';ext.write_text('correct')
            cfg=dict(python=list(sys.version_info[:3]),soabi=sysconfig.get_config_var('SOABI'),machine=platform.machine(),base_prefix=sys.base_prefix,venv=sys.prefix,executable=sys.executable,extension=str(ext),extension_sha256=g.sha(ext),libraries={})
            flags=SimpleNamespace(optimize=1)
            with patch.object(g.sys,'platform','darwin'),patch.object(g.sys,'flags',flags),patch.object(g.sys,'orig_argv',[sys.executable,'-O','-c','pass']),patch.dict(g.os.environ,{'PYTHONOPTIMIZE':''}):
                g.check_identity(cfg)
                with self.assertRaisesRegex(RuntimeError,'ABI / prefix mismatch'):g.check_identity({**cfg,'soabi':'wrong'})
                ext.write_text('changed')
                with self.assertRaisesRegex(RuntimeError,'hash mismatch'):g.check_identity(cfg)


    def test_sources_parse(self):
        for name in ("qa_runtime_macos.py", "d104_qa_runtime_guard.py"):
            ast.parse((TOOLS / name).read_text(encoding="utf-8"))

    def test_clean_environment(self):
        import os
        fixture = {"PYTHONPATH": "foreign", "PYTHONHOME": "foreign",
                   "PYTHONOPTIMIZE": "1", "TCL_LIBRARY": "foreign",
                   "TK_LIBRARY": "foreign", "TCLLIBPATH": "foreign",
                   "DYLD_INSERT_LIBRARIES": "foreign", "GLIDE_TEST_MODE": "1"}
        with patch.dict(os.environ, fixture, clear=True):
            self.assertEqual(q.clean_env(), {"GLIDE_TEST_MODE": "1"})

    def test_pinned_signal_contract_rejects_wrong_provenance(self):
        import sys
        with tempfile.TemporaryDirectory() as d:
            config = Path(d) / "identity.json"
            valid = {"contract_version": 1,
                     "tk_pin": "3f45110c0a568b70f2ebd5412f215e87d199bc7d"}
            fake_tk = SimpleNamespace()
            with patch.object(g, "CONFIG", config), patch.dict(sys.modules, {"_tkinter": fake_tk}), patch.object(g, "verify_loaded") as verify:
                config.write_text(json.dumps(valid), encoding="utf-8")
                self.assertEqual(g.pinned_signal_contract(), "preserve-preinstalled-handler")
                verify.assert_called_once_with(fake_tk, valid)
                for invalid in ({**valid, "contract_version": 2}, {**valid, "tk_pin": "foreign"}):
                    config.write_text(json.dumps(invalid), encoding="utf-8")
                    with self.assertRaisesRegex(RuntimeError, "Unqualified"):
                        g.pinned_signal_contract()
                with patch.object(g, "verify_loaded", side_effect=RuntimeError("identity mismatch")):
                    config.write_text(json.dumps(valid), encoding="utf-8")
                    with self.assertRaisesRegex(RuntimeError, "identity mismatch"):
                        g.pinned_signal_contract()


if __name__ == "__main__":
    unittest.main(verbosity=2)
