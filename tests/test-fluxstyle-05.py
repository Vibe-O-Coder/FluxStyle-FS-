"""FS 0.5: transformações 3D (target.x..scaleZ) e o núcleo inteiro `fluxspace`, conferido bit a bit com o espelho Python."""
import importlib.util
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest

_spec=importlib.util.spec_from_file_location('fluxstyle_04_tests',Path(__file__).with_name('test-fluxstyle-04.py'))
fs04=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(fs04)
fs01=fs04.fs01;ROOT=fs01.ROOT
sys.path.insert(0,str(ROOT/'tools'))
import fluxspace_reference as ref  # noqa: E402

PX=65536
H='fluxstyle 0.5;\n'
NAMES=['x','y','z','rotateX','rotateY','rotateZ','scaleX','scaleY','scaleZ']

class FluxStyle05(fs04.FluxStyle04):
    def test_new_targets_and_shortcuts(self):
        flows=' '.join(f'{i+1} -> target.{n};' for i,n in enumerate(NAMES))
        values=self.at('v1',H+f'flow A {{ {flows} }} bind video to A;')
        self.assertEqual(values,{30+i:(i+1)*PX for i in range(9)})
        styles=' '.join(f'{n}: {i+1};' for i,n in enumerate(NAMES))
        self.assertEqual(self.at('v1',H+f'style video {{ {styles} }}'),{30+i:(i+1)*PX for i in range(9)})
        self.assertEqual(self.at('v1',H+'flow A { 45deg -> target.rotateY; -2.5 -> target.z; } bind video to A;'),{34:45*PX,32:-163840})

    def test_domains(self):
        for name,good,bad in [('x','-30000','30000.5'),('z','30000','-30001'),('rotateX','-3600deg','3601deg'),
                              ('rotateZ','3600','-3600.5'),('scaleX','16','16.1'),('scaleZ','0','-0.5')]:
            self.at('v1',H+f'flow A {{ {good} -> target.{name}; }} bind video to A;')
            self.at('v1',H+f'flow A {{ {bad} -> target.{name}; }} bind video to A;',0,404)

    def test_types(self):
        self.at('v1',H+'flow A { 3px -> target.x; } bind video to A;',201)
        self.at('v1',H+'flow A { true -> target.rotateY; } bind video to A;',201)

    def test_header_gates(self):
        for header in ['fluxstyle 0.3;\n','fluxstyle 0.4;\n','']:
            for name in NAMES:
                self.at('v1',header+f'flow A {{ 1 -> target.{name}; }} bind video to A;',202)
        self.at('v1','fluxstyle 0.7;',102)
        # 0.5 keeps everything from 0.4.
        self.assertEqual(self.at('p1',H+'flow A { 2 -> target.scale; 1 -> target.x; } bind x-card to A;'),{27:2*PX,30:PX})

    def test_no_priority_between_producers(self):
        self.at('v1',H+'flow A { 1 -> target.x; } flow B { 2 -> target.x; } bind video to A; bind [controls] to B;',0,302)

    def test_scene_selectors_parse(self):
        self.at('v1',H+'flow A { 1 -> target.x; } bind scene, model, camera, light, [shape=box], scene > model to A;')
        for selector in ['scene','model','camera','light','[shape]']:
            self.at('v1','fluxstyle 0.4;\n'+f'flow A {{}} bind {selector} to A;',208)


HTDL07='"scene"' in (fs01.harness.ROOTS['htdl']/'std/htdl.assis').read_text()

class SceneSelectors(fs04.FluxStyle04):
    """Seletores dos tipos do HTDL 0.7 num documento com cena (driver fluxstyle05-driver.assis)."""
    DRIVER='fluxstyle05-driver.assis'

    @classmethod
    def setUpClass(cls):
        if not HTDL07:raise unittest.SkipTest('o HTDL deste checkout ainda não tem a 0.7')
        super().setUpClass()

    def x(self,node,selector,expect,header=H):
        values=self.at(node,header+f'flow A {{ 7 -> target.x; }} bind {selector} to A;')
        self.assertEqual(values.get(30),7*PX if expect else None,(node,selector))

    def test_scene_types(self):
        for node,selector,expect in [('cubo','model',True),('grupo','model',True),('s','scene',True),('c','camera',True),('l','light',True),
                                     ('cubo','scene model',True),('cubo','scene > model',False),('cubo','model > model',True),
                                     ('cubo','[shape=box]',True),('chao','[shape=box]',False),('chao','[shape]',True),('grupo','[shape]',False),
                                     ('cubo','.giro',True),('l','model',False),('c','light',False)]:
            self.x(node,selector,expect)
        for header in ['fluxstyle 0.4;\n']:
            for selector in ['scene','model','camera','light','[shape]']:
                self.at('cubo',header+f'flow A {{}} bind {selector} to A;',208)


class FluxSpace(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.shared=tempfile.TemporaryDirectory(prefix='assis-fluxspace-');cls.drivers=[]
        for mode,flags in [('optimized',[]),('reference',['--no-opt'])]:
            binary=Path(cls.shared.name)/(mode+'.exe')
            r=subprocess.run([str(fs01.base.COMPILER),'build',str(ROOT/'tests/fixtures/fluxspace-driver.assis'),'--safe','--debug','-o',str(binary),*flags],capture_output=True,timeout=120)
            if r.returncode:raise AssertionError(r.stderr.decode(errors='replace'))
            cls.drivers.append(binary)

    @classmethod
    def tearDownClass(cls):cls.shared.cleanup()

    def run_cases(self,lines):
        data=('\n'.join(lines)+'\n').encode();outputs=[]
        for binary in self.drivers:
            r=subprocess.run([str(binary)],input=data,capture_output=True,timeout=60)
            self.assertEqual((r.returncode,r.stderr),(0,b''));outputs.append(r.stdout.decode().splitlines())
        self.assertEqual(outputs[0],outputs[1]);return [list(map(int,l.split())) for l in outputs[0]]

    def test_table_matches_generator(self):
        self.assertEqual((ROOT/'std/fluxspace_tabela.assis').read_text(),ref.generate())

    def test_sine_cosine(self):
        rnd=random.Random(5)
        angles=[0,1,-1,ref.QUARTER,-ref.QUARTER,2*ref.QUARTER,3*ref.QUARTER,ref.TURN,-ref.TURN,30*PX,45*PX,3600*PX,-3600*PX]
        angles+=[rnd.randint(-3600*PX,3600*PX) for _ in range(800)]
        got=self.run_cases([f's {a}' for a in angles]+[f'c {a}' for a in angles])
        want=[[ref.sin_deg(a)] for a in angles]+[[ref.cos_deg(a)] for a in angles]
        self.assertEqual(got,want)
        import math
        for a in angles:  # erro menor que 1 ULP de Q16 (16384 em Q30)
            self.assertLess(abs(ref.sin_deg(a)-math.sin(math.radians(a/PX))*ref.Q30),16384,a)

    def random_matrix(self,rnd):
        return ref.build(rnd.randint(-30000*PX,30000*PX),rnd.randint(-30000*PX,30000*PX),rnd.randint(-30000*PX,30000*PX),
                         rnd.randint(-3600*PX,3600*PX),rnd.randint(-3600*PX,3600*PX),rnd.randint(-3600*PX,3600*PX),
                         rnd.randint(0,16*PX),rnd.randint(0,16*PX),rnd.randint(0,16*PX))

    def test_build_compose_apply(self):
        rnd=random.Random(7);lines=[];want=[]
        args=[[0,0,0,0,0,0,PX,PX,PX],[PX,2*PX,3*PX,90*PX,0,0,PX,PX,PX],[0,0,0,0,90*PX,0,2*PX,PX,PX],
              [5*PX,-5*PX,0,30*PX,45*PX,60*PX,PX//2,3*PX,16*PX],[30000*PX,-30000*PX,30000*PX,3600*PX,-3600*PX,1,16*PX,16*PX,16*PX]]
        for _ in range(300):
            args.append([rnd.randint(-30000*PX,30000*PX) for _ in range(3)]+[rnd.randint(-3600*PX,3600*PX) for _ in range(3)]+[rnd.randint(0,16*PX) for _ in range(3)])
        for a in args:
            lines.append('b '+' '.join(map(str,a)));want.append(ref.build(*a))
        for _ in range(300):
            p,c=self.random_matrix(rnd),self.random_matrix(rnd)
            lines.append('m '+' '.join(map(str,p+c)));want.append(ref.compose(p,c))
        for _ in range(300):
            m=self.random_matrix(rnd);pt=[rnd.randint(-40000*PX,40000*PX) for _ in range(3)]
            lines.append('a '+' '.join(map(str,m+pt)));want.append(ref.apply(m,pt))
        self.assertEqual(self.run_cases(lines),want)

    def test_known_values(self):
        # Giro de 90° em Y leva +x para -z; em Z leva +x para +y; em X leva +y para +z.
        for args,point,expect in [([0,0,0,0,90*PX,0,PX,PX,PX],[PX,0,0],[0,0,-PX]),([0,0,0,0,0,90*PX,PX,PX,PX],[PX,0,0],[0,PX,0]),
                                  ([0,0,0,90*PX,0,0,PX,PX,PX],[0,PX,0],[0,0,PX]),([PX,2*PX,3*PX,0,0,0,2*PX,2*PX,2*PX],[PX,PX,PX],[3*PX,4*PX,5*PX])]:
            self.assertEqual(ref.apply(ref.build(*args),point),expect)
        self.assertEqual(ref.compose(ref.build(PX,0,0,0,0,0,PX,PX,PX),ref.build(0,PX,0,0,0,0,PX,PX,PX))[9:],[PX,PX,0])

    def test_project(self):
        rnd=random.Random(11);lines=[];want=[]
        cases=[[0,0,-PX,500*PX,320*PX,180*PX,PX//10],[PX,PX,-2*PX,500*PX,320*PX,180*PX,PX//10],[0,0,PX,500*PX,0,0,PX],[0,0,-PX,PX,0,0,0]]
        for _ in range(300):
            cases.append([rnd.randint(-30000*PX,30000*PX),rnd.randint(-30000*PX,30000*PX),rnd.randint(-30000*PX,PX),
                          rnd.randint(1,2**31),rnd.randint(0,4000*PX),rnd.randint(0,4000*PX),rnd.randint(1,PX)])
        for c in cases:
            lines.append('p '+' '.join(map(str,c)));want.append(list(ref.project(c[:3],*c[3:])))
        got=self.run_cases(lines)
        for g,w in zip(got,want):
            self.assertEqual(g if g[0] else [0,0,0,g[3]],w if w[0] else [0,0,0,w[3]])
        self.assertEqual(want[1][:3],[1,320*PX+250*PX,180*PX-250*PX])


if __name__=='__main__':
    for cls in [fs01.base.Evolution,fs01.FluxStyle,fs04.FluxStyle04]:
        for name in list(vars(cls)):
            if name.startswith('test_'):delattr(cls,name)
    unittest.main(verbosity=2)
