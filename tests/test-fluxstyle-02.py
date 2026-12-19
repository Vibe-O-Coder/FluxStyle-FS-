"""FS 0.2: selectors in bind, token, extends/override, parent.*, new properties, mix, grid, style."""
import importlib.util
from pathlib import Path
import unittest

_spec=importlib.util.spec_from_file_location('fluxstyle_01_tests',Path(__file__).with_name('test-fluxstyle.py'))
fs01=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(fs01)
PX=65536
H='fluxstyle 0.2;\n'

class FluxStyle02(fs01.FluxStyle):
    """The driver document is HTDL 0.2: main.page > section#intro.hero > (heading#first, button#card.card.primary disabled)."""
    DRIVER='fluxstyle02-driver.assis'

    def y(self,selector,expect):
        values=self.parse(H+f'flow A {{ 7px -> target.offsetY; }} bind {selector} to A;')
        self.assertEqual(values.get(15),7*PX if expect else None,selector)

    def test_host_can_list_input_sources(self):
        import subprocess
        r=subprocess.run([str(fs01.base.COMPILER),'test',str(Path(__file__).with_name('fixtures')/'entradas.assis')],capture_output=True,timeout=300)
        self.assertEqual(r.returncode,0,r.stdout.decode(errors='replace')+r.stderr.decode(errors='replace'))

    def test_host_passes_page_script_classes_and_state(self):
        import subprocess
        r=subprocess.run([str(fs01.base.COMPILER),'test',str(Path(__file__).with_name('fixtures')/'script-da-pagina.assis')],capture_output=True,timeout=300)
        self.assertEqual(r.returncode,0,r.stdout.decode(errors='replace')+r.stderr.decode(errors='replace'))

    def test_sixty_flows_fit(self):
        many=''.join(f'flow F{i} {{ {i}px -> target.offsetY; }} ' for i in range(59))
        self.assertEqual(self.parse(H+many+'flow Last { 7px -> target.offsetY; } bind .card to Last;'),{15:7*PX})
        styles=''.join(f'style .s{i} {{ width: {i+1}px; }} ' for i in range(59))
        self.parse(H+styles+'style .card { width: 9px; }',0)
        self.parse(H+many+'flow X {} flow Y {}',401)

    def test_header_gates_every_extension(self):
        for source in ['bind button to A; flow A {}','token a = 1px;','style .card { width: 1px; }',
                       'flow A { 1px -> layout.margin; } bind .card to A;','flow B extends A {} flow A {}',
                       'fluxstyle 0.7;','fluxstyle 0.2']:
            self.parse(source,202 if 'margin' in source else 102)
        self.assertEqual(self.parse('fluxstyle 0.1; flow A { 1px -> target.offsetY; } bind .card to A;'),{15:PX})

    def test_selectors_choose_nodes(self):
        for selector,expect in [('button',True),('button.card.primary',True),('#card',True),('*',True),('heading',False),
                                ('[disabled]',True),('[disabled=true]',True),('[disabled="false"]',False),(':disabled',True),
                                ('section > button',True),('main > button',False),('main button',True),('.page .hero #card',True),
                                ('.page > .hero > .card',True),('body > button',False),('.nope, .card',True),('.nope, heading',False),
                                ('button:not(.primary)',False),('button:not(.secondary)',True),(':last-child',True),(':first-child',False),
                                ('heading button',False),('section:not(#intro) button',False)]:
            self.y(selector,expect)

    def test_selector_diagnostics(self):
        self.parse(H+'flow A {} bind buton to A;',208)
        self.parse(H+'flow A {} bind .card:hover to A;',208)
        self.parse(H+'flow A {} bind [colour] to A;',208)
        self.parse(H+'flow A {} bind :not(:not(.a)) to A;',208)
        self.parse(H+'flow A {} bind .card > to A;',102)
        self.parse(H+'flow A {} bind a b c d e f g h i to A;',208)
        self.parse(H+'flow A {} bind '+' '.join(['*']*9)+' to A;',401)

    def test_selectors_have_no_priority(self):
        self.parse(H+'flow A { 1px -> target.offsetY; } flow B { 2px -> target.offsetY; } bind button to A; bind #card to B;',0,302)
        self.assertEqual(self.parse(H+'flow A { 1px -> target.offsetY; } bind button, #card, .card to A;'),{15:PX})

    def test_tokens(self):
        self.assertEqual(self.parse(H+'token gap = 8px; token double = gap * 2; flow A { double -> layout.padding; } bind .card to A;'),{3:16*PX})
        self.assertEqual(self.parse(H+'token gap = 8px; flow A { let gap = 1px; gap -> layout.padding; } bind .card to A;'),{3:PX})
        self.parse(H+'token a = b; token b = a; flow A { a -> layout.padding; } bind .card to A;',301)
        self.parse(H+'token a = 1px; token a = 2px;',206)

    def test_extends_and_override(self):
        base='flow Card { let lift = -8px; 320px -> layout.width; #252936 -> paint.background; lift -> target.offsetY; } bind .card to Card; '
        self.assertEqual(self.parse(H+base+'flow Featured extends Card { override #ff9900 -> paint.background; 2px -> paint.radius; } bind #card to Featured;'),
                         {1:320*PX,7:0xff9900ff,9:2*PX,15:-8*PX})
        self.assertEqual(self.parse(H+base+'flow Featured extends Card { override lift * 2 -> target.offsetY; } bind #card to Featured;'),
                         {1:320*PX,7:0x252936ff,15:-16*PX})
        self.parse(H+base+'flow Featured extends Card { #ff9900 -> paint.background; }',302)
        self.parse(H+base+'flow Featured extends Card { override 1px -> paint.radius; }',307)
        self.parse(H+base+'flow Featured extends Card { let lift = 1px; }',206)
        self.parse(H+'flow A extends B {} flow B extends A {}',301)
        self.parse(H+'flow A extends Missing {}',205)
        # Two variants of one base on the same node share the base producers but not their own.
        self.assertEqual(self.parse(H+base+'flow V1 extends Card { 1px -> paint.radius; } flow V2 extends Card { 1px -> layout.padding; } bind .primary to V1; bind button to V2;'),
                         {1:320*PX,3:PX,7:0x252936ff,9:PX,15:-8*PX})
        self.parse(H+base+'flow V1 extends Card { override 1px -> layout.width; } flow V2 extends Card { override 2px -> layout.width; } bind .primary to V1; bind button to V2;',0,302)

    def test_explicit_inheritance_from_parent(self):
        self.parse(H+'flow A { input ink: color = parent.paint.text; ink -> paint.text; } bind .card to A;',0,303)
        self.parse(H+'flow A { input ink: length = parent.paint.text; }',201)
        self.parse(H+'flow A { input ink: color = parent.paint.nothing; }',202)
        self.parse(H+'flow A { input a: color = parent.layout.align; }',201)

    def test_new_properties_and_domains(self):
        self.assertEqual(self.parse(H+'''flow A { 10px -> layout.minWidth; 90px -> layout.maxWidth; 1px -> layout.minHeight; 9px -> layout.maxHeight;
            4px -> layout.margin; 1 -> layout.grow; 2px -> paint.borderWidth; #123 -> paint.borderColor; 1.5 -> text.lineHeight;
            spaceBetween -> layout.justify; true -> layout.wrap; grid(columns: 3, gap: 8px) -> layout.children; } bind .card to A;'''),
            {16:10*PX,17:90*PX,18:PX,19:9*PX,20:4*PX,21:PX,22:2*PX,23:0x112233ff,24:PX*3//2,25:4,26:1,4:3*2**36+8*PX*4+3})
        for out in ['-1px -> layout.margin','-1 -> layout.grow','0 -> text.lineHeight','spaceBetween -> layout.align',
                    'stretch -> layout.justify','spaceAround -> text.align','grid(columns: 0) -> layout.children',
                    'grid(columns: 1.5) -> layout.children','grid(columns: 65) -> layout.children']:
            self.parse(H+f'flow A {{ {out}; }} bind .card to A;',0,404)
        self.assertEqual(self.parse(H+'flow A { grid(columns: 2) -> layout.children; } bind .card to A;'),{4:2*2**36+3})
        self.parse(H+'flow A { grid(columns: 2px) -> layout.children; } bind .card to A;',201)

    def test_mix(self):
        self.assertEqual(self.parse(H+'flow A { mix(0px, 10px, 50%) -> layout.width; mix(#000, #fff, 50%) -> paint.text; mix(#7454d8, #252936, 0) -> paint.background; } bind .card to A;'),
                         {1:5*PX,8:0x808080ff,7:0x7454d8ff})
        self.parse(H+'flow A { mix(0px, 10px, 2) -> layout.width; } bind .card to A;',0,404)
        self.parse(H+'flow A { mix(0px, #fff, 1) -> layout.width; }',201)
        self.parse('flow A { mix(0px, 1px, 1) -> layout.width; }',205)

    def test_style_shortcut_is_a_flow(self):
        self.assertEqual(self.parse(H+'style section > .card, nav { width: 10px; color: #fff; paint.radius: 2px; fontSize: 18px; let s = 3px; margin: s; }'),
                         {1:10*PX,8:0xffffffff,9:2*PX,11:18*PX,20:3*PX})
        self.parse(H+'style .card { colour: #fff; }',202)
        self.parse(H+'style .card { width: 1px; width: 2px; }',302)
        self.parse(H+'style .card { width: 1px; } style button { width: 2px; }',0,302)
        self.parse(H+'flow A { 1px -> layout.width; } bind .card to A; style button { width: 2px; }',0,302)
        self.assertEqual(self.parse(H+'style .card { input on: bool = self.disabled; offsetY: choose(on, 4px, 0px); }'),{15:4*PX})

    def test_fs03_transform_targets(self):
        H3='fluxstyle 0.3;\n'
        self.assertEqual(self.parse(H3+'flow A { 1.5 -> target.scale; -4deg -> target.rotate; 0.25 -> target.opacity; 2px -> target.offsetY; } bind .card to A;'),
                         {27:PX*3//2,28:-4*PX,29:PX//4,15:2*PX})
        self.assertEqual(self.parse(H3+'style .card { scale: 2; rotate: 90deg; target.opacity: 1; }'),{27:2*PX,28:90*PX,29:PX})
        self.assertEqual(self.parse(H3+'token tilt = 3deg; flow A { tilt * 2 -> target.rotate; } bind .card to A;'),{28:6*PX})
        # The new targets and the deg suffix need the 0.3 header.
        self.parse(H+'flow A { 1 -> target.scale; }',202)
        self.parse(H+'flow A { 1deg -> target.rotate; }',201)
        self.parse(H+'style .card { scale: 1; }',202)
        # Domains: scale 0..16, rotate -3600deg..3600deg, opacity 0..1; all are numbers.
        for source in ['17 -> target.scale','-1 -> target.scale','3601deg -> target.rotate','1.5 -> target.opacity','-0.5 -> target.opacity']:
            self.parse(H3+'flow A { '+source+'; } bind .card to A;',0,404)
        self.parse(H3+'flow A { 2px -> target.scale; }',201)
        # The FS 0.3 example (paired with SansSCript 0.2); `state(...)` comes from the page at run time.
        self.parse((fs01.ROOT/'exemplos/0.3/cartao.fxs').read_text(encoding='utf-8'),0,204)

    def test_example_resource_parses(self):
        source=(fs01.ROOT/'exemplos/0.2/cartao.fxs').read_text(encoding='utf-8')
        self.parse(source,0,303)  # parent.availableWidth comes from the host's layout pass.

if __name__=='__main__':
    for name in list(vars(fs01.FluxStyle)):
        if name.startswith('test_'):delattr(fs01.FluxStyle,name)
    for name in list(vars(fs01.base.Evolution)):
        if name.startswith('test_'):delattr(fs01.base.Evolution,name)
    unittest.main(verbosity=2)
