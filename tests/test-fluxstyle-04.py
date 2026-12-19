"""FS 0.4: HTDL components (`x-name`) and the HTDL 0.3..0.5 types and attributes in selectors."""
import importlib.util
from pathlib import Path
import subprocess
import unittest

_spec=importlib.util.spec_from_file_location('fluxstyle_01_tests',Path(__file__).with_name('test-fluxstyle.py'))
fs01=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(fs01)
PX=65536
H='fluxstyle 0.4;\n'

class FluxStyle04(fs01.FluxStyle):
    """Driver document (HTDL 0.4): main > (x-card#p1.featured = article > (heading, paragraph > x-badge = mark),
    article#plain > heading, video#v1). The first stdin line picks the node: `p1/1/0` = p1, 2nd child, 1st child."""
    DRIVER='fluxstyle04-driver.assis'

    def at(self,node,source,code=0,runtime=0):
        return self.parse((node+'\n'+source).encode(),code,runtime)  # bytes: positions count from the FS source

    def y(self,node,selector,expect,header=H):
        values=self.at(node,header+f'flow A {{ 7px -> target.offsetY; }} bind {selector} to A;')
        self.assertEqual(values.get(15),7*PX if expect else None,(node,selector))

    def test_component_selects_the_use(self):
        for node,selector,expect in [('p1','x-card',True),('p1','article',True),('plain','x-card',False),('plain','article',True),
                                     ('p1','x-card.featured',True),('p1','x-card#p1',True),('p1','main > x-card',True),
                                     ('p1','x-badge',False),('p1','article:not(x-card)',False),('plain','article:not(x-card)',True),
                                     ('p1','x-other',False),('p1','x-card, x-other',True)]:
            self.y(node,selector,expect)

    def test_component_parts_through_combinators(self):
        for node,selector,expect in [('p1/0','x-card heading',True),('p1/0','x-card > heading',True),('plain/0','x-card heading',False),
                                     ('p1/1/0','x-card x-badge',True),('p1/1/0','x-badge',True),('p1/1/0','mark',True),
                                     ('p1/1/0','x-card > x-badge',False),('p1/1/0','x-card > paragraph > x-badge',True),('p1/0','x-badge',False)]:
            self.y(node,selector,expect)

    def test_style_shortcut_and_no_priority(self):
        self.assertEqual(self.at('p1',H+'style x-card { width: 9px; }').get(1),9*PX)
        self.at('p1',H+'flow A { 1px -> target.offsetY; } flow B { 2px -> target.offsetY; } bind article to A; bind x-card to B;',0,302)

    def test_component_name_rules(self):
        for bad in ['x-Card','x-','x--a','x-_a','x-a_b','x-'+'a'*63]:
            self.at('p1',H+f'flow A {{}} bind {bad} to A;',208)
        self.at('p1',H+'flow A {} bind x-1a-b- to A;')
        self.at('p1',H+'flow A {} bind x-'+'a'*62+' to A;')

    def test_header_gates_components_and_new_types(self):
        for header in ['fluxstyle 0.2;\n','fluxstyle 0.3;\n']:
            for selector in ['x-card','video','[controls]','[width]','[pattern]']:
                self.at('p1',header+f'flow A {{}} bind {selector} to A;',208)
        self.assertEqual(self.at('p1','fluxstyle 0.3; flow A { 2 -> target.scale; } bind article to A;'),{27:2*PX})
        self.assertEqual(self.at('p1',H+'flow A { 2 -> target.scale; } bind x-card to A;'),{27:2*PX})
        self.at('p1','fluxstyle 0.7;',102)

    def test_new_types_and_attributes(self):
        for selector,expect in [('video',True),('video[controls]',True),('[controls=true]',True),('video[width=320]',True),
                                ('[height]',False),('[poster]',False),('audio',False),('[pattern]',False),('canvas, video',True)]:
            self.y('v1',selector,expect)
        for selector in ['component','slot','components','[base]']:
            self.at('v1',H+f'flow A {{}} bind {selector} to A;',208)

if __name__=='__main__':
    for name in list(vars(fs01.base.Evolution)):
        if name.startswith('test_'):delattr(fs01.base.Evolution,name)
    for name in list(vars(fs01.FluxStyle)):
        if name.startswith('test_'):delattr(fs01.FluxStyle,name)
    unittest.main(verbosity=2)
