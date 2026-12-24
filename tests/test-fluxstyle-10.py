"""FS 1.0: o cabeçalho `fluxstyle 1.0;` congela tudo o que o 0.6 aceita (docs/FS-1.0.md)."""
import importlib.util
from pathlib import Path
import unittest

_spec=importlib.util.spec_from_file_location('fluxstyle_06_tests',Path(__file__).with_name('test-fluxstyle-06.py'))
fs06=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(fs06)
PX=65536
H='fluxstyle 1.0;\n'


class FluxStyle10(fs06.FluxStyle06):
    """Toda a suíte do 0.6 roda de novo com o cabeçalho 1.0."""
    def setUp(self):
        super().setUp()
        fs06.H=H

    def tearDown(self):
        fs06.H='fluxstyle 0.6;\n'
        super().tearDown()

    def test_one_point_zero_header(self):
        # Tudo das versões anteriores continua com o mesmo resultado.
        self.assertEqual(self.at('v1',H+'style video { x: 2; scaleY: 3; material.color: #336699; }'),{30:2*PX,37:3*PX,39:0x336699ff})
        self.assertEqual(self.at('v1',H+'flow A { 0.5 -> target.opacity; } bind video to A;'),{29:PX//2})
        # Só 1.0 e as versões publicadas existem.
        for bad in ['fluxstyle 1.1;','fluxstyle 2.0;','fluxstyle 0.7;','fluxstyle 0.9;']:
            self.at('v1',bad,102)
        for name in ['material.shine','light.kind','camera.zoom']:
            self.at('v1',H+f'flow A {{ 1 -> {name}; }} bind video to A;',202)


@unittest.skipUnless(fs06.fs05.HTDL07,'o HTDL deste checkout ainda não tem a 0.7')
class SceneAppearance10(fs06.SceneAppearance):
    def setUp(self):
        super().setUp()
        fs06.H=H

    def tearDown(self):
        fs06.H='fluxstyle 0.6;\n'
        super().tearDown()


if __name__=='__main__':
    for cls in [fs06.fs05.fs01.base.Evolution,fs06.fs05.fs01.FluxStyle,fs06.fs05.fs04.FluxStyle04,fs06.fs05.FluxStyle05,fs06.fs05.SceneSelectors]:
        for name in list(vars(cls)):
            if name.startswith('test_'):delattr(cls,name)
    unittest.main(verbosity=2)
