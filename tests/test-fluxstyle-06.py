"""FS 0.6: aparência das cenas 3D (material.*, light.*, camera.*, scene.background)."""
import importlib.util
from pathlib import Path
import unittest

_spec=importlib.util.spec_from_file_location('fluxstyle_05_tests',Path(__file__).with_name('test-fluxstyle-05.py'))
fs05=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(fs05)
PX=65536
H='fluxstyle 0.6;\n'
NUMBERS={'material.roughness':(41,'0','1','1.1'),'light.intensity':(43,'0','16','16.5'),'light.range':(44,'0','30000','-1'),
         'light.angle':(45,'1deg','179deg','0.5'),'camera.fov':(46,'10deg','170','171'),'camera.near':(47,'0.01','30000','0'),
         'camera.far':(48,'1','30000','30001')}
COLORS={'material.color':39,'material.emissive':40,'light.color':42,'scene.background':50}

class FluxStyle06(fs05.FluxStyle05):
    def test_colors(self):
        for name,id in COLORS.items():
            self.assertEqual(self.at('v1',H+f'flow A {{ #336699 -> {name}; }} bind video to A;'),{id:0x336699ff},name)
            self.assertEqual(self.at('v1',H+f'style video {{ {name}: #ffffff88; }}'),{id:0xffffff88},name)
            self.at('v1',H+f'flow A {{ 1 -> {name}; }} bind video to A;',201)

    def test_numbers_and_domains(self):
        for name,(id,low,high,bad) in NUMBERS.items():
            self.assertEqual(set(self.at('v1',H+f'flow A {{ {low} -> {name}; }} bind video to A;')),{id},name)
            self.assertEqual(set(self.at('v1',H+f'style video {{ {name}: {high}; }}')),{id},name)
            self.at('v1',H+f'flow A {{ {bad} -> {name}; }} bind video to A;',0,404)
            self.at('v1',H+f'flow A {{ #fff -> {name}; }} bind video to A;',201)
        self.assertEqual(self.at('v1',H+'flow A { 60deg -> camera.fov; 0.25 -> material.roughness; } bind video to A;'),{46:60*PX,41:PX//4})

    def test_active_camera_is_bool(self):
        self.assertEqual(self.at('v1',H+'flow A { false -> camera.active; } bind video to A;'),{49:0})
        self.assertEqual(self.at('v1',H+'style video { camera.active: true; }'),{49:1})
        self.at('v1',H+'flow A { 1 -> camera.active; } bind video to A;',201)

    def test_header_gates(self):
        for header in ['fluxstyle 0.5;\n','fluxstyle 0.4;\n','']:
            for name in [*NUMBERS,*COLORS,'camera.active']:
                self.at('v1',header+f'flow A {{ 1 -> {name}; }} bind video to A;',202)
        for name in ['material.shine','light.kind','camera.zoom','scene.color']:
            self.at('v1',H+f'flow A {{ 1 -> {name}; }} bind video to A;',202)
        self.at('v1','fluxstyle 0.7;',102)
        # 0.6 keeps everything from 0.5.
        self.assertEqual(self.at('v1',H+'style video { x: 2; scaleY: 3; }'),{30:2*PX,37:3*PX})

    def test_no_priority_between_producers(self):
        self.at('v1',H+'flow A { #fff -> material.color; } flow B { #000 -> material.color; } bind video to A; bind [controls] to B;',0,302)


@unittest.skipUnless(fs05.HTDL07,'o HTDL deste checkout ainda não tem a 0.7')
class SceneAppearance(fs05.SceneSelectors):
    def test_scene_appearance(self):
        source=H+('style scene { scene.background: #102030; } style light { light.color: #ffeecc; light.intensity: 2; } '
                  'style camera { camera.fov: 70deg; camera.active: true; } style model[shape=box] { material.color: #c33; material.roughness: 0.3; }')
        self.assertEqual(self.at('s',source),{50:0x102030ff})
        self.assertEqual(self.at('l',source),{42:0xffeeccff,43:2*PX})
        self.assertEqual(self.at('c',source),{46:70*PX,49:1})
        self.assertEqual(self.at('cubo',source),{39:0xcc3333ff,41:19661})
        self.assertEqual(self.at('chao',source),{})


if __name__=='__main__':
    for cls in [fs05.fs01.base.Evolution,fs05.fs01.FluxStyle,fs05.fs04.FluxStyle04,fs05.FluxStyle05,fs05.SceneSelectors]:
        for name in list(vars(cls)):
            if name.startswith('test_'):delattr(cls,name)
    unittest.main(verbosity=2)
