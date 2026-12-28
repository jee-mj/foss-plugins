"""Linux x86_64 VST3 factory, LV2 descriptors, RDF and installation coexistence."""
import ctypes as c
from pathlib import Path
import sys

from rdflib import Graph, Literal, Namespace, RDF, RDFS, URIRef

LV2 = Namespace('http://lv2plug.in/ns/lv2core#')
UI = Namespace('http://lv2plug.in/ns/extensions/ui#')
DOAP = Namespace('http://usefulinc.com/ns/doap#')


class ClassInfo(c.Structure):
    _fields_ = [('cid', c.c_ubyte * 16), ('cardinality', c.c_int32),
                ('category', c.c_char * 32), ('name', c.c_char * 64)]


def vst(root, name, expected):
    binary = root / f'lib/vst3/{name}.vst3/Contents/x86_64-linux/{name}.so'
    lib = c.CDLL(str(binary))
    lib.ModuleEntry.argtypes = [c.c_void_p]
    lib.ModuleEntry.restype = lib.ModuleExit.restype = c.c_bool
    assert lib.ModuleEntry(lib._handle)
    lib.GetPluginFactory.restype = c.POINTER(c.POINTER(c.c_void_p))
    factory = lib.GetPluginFactory()
    # IPluginFactory: IUnknown, getFactoryInfo, countClasses, getClassInfo.
    def call(slot, *args):
        return c.CFUNCTYPE(c.c_int32, c.c_void_p, *args)(factory[0][slot])
    assert call(4)(factory) == len(expected)
    for index, pair in enumerate(expected):
        info = ClassInfo()
        assert call(5, c.c_int32, c.POINTER(ClassInfo))(factory, index, c.byref(info)) == 0
        assert (bytes(info.cid).hex(), info.name.decode()) == pair
    call(2)(factory)
    assert lib.ModuleExit()


def lv2(root, bundle, uri, name):
    base = root / 'lib/lv2' / bundle
    plugin, ui = URIRef(uri), URIRef(uri + '_ui')
    manifest = Graph().parse(base / 'manifest.ttl', format='turtle')
    ttl = base / 'toneshifteq.ttl'
    graph = Graph().parse(ttl, format='turtle')
    assert set(manifest.subjects(RDF.type, LV2.Plugin)) == {plugin}
    assert (plugin, RDFS.seeAlso, URIRef(ttl.as_uri())) in manifest
    assert (plugin, DOAP.name, Literal(name)) in graph
    assert (plugin, UI.ui, ui) in graph and (ui, RDF.type, UI.X11UI) in graph
    assert dict(graph.namespaces())['tseq'] == URIRef(uri + '#')
    assert any((p, LV2.designation, LV2.latency) in graph for p in graph.objects(plugin, LV2.port))
    for rdf, subject, predicate, filename, entry in [
        (manifest, plugin, LV2.binary, 'toneshifteq.so', 'lv2_descriptor'),
        (graph, ui, UI.binary, 'toneshifteq_ui.so', 'lv2ui_descriptor'),
    ]:
        binary = base / filename
        assert set(rdf.objects(subject, predicate)) == {URIRef(binary.as_uri())}
        descriptor = getattr(c.CDLL(str(binary)), entry)
        descriptor.argtypes = [c.c_uint32]
        descriptor.restype = c.POINTER(c.c_char_p)
        assert descriptor(0)[0] == str(subject).encode() and not descriptor(1)
        if 'toneshifteq2' in uri:
            assert b'urn:brummer:toneshifteq' not in binary.read_bytes()


def files(root):
    assert not (root / 'bin').exists()
    return {p.relative_to(root) for p in root.rglob('*') if p.is_file()}


old, new = map(Path, sys.argv[1:])
assert files(old).isdisjoint(files(new))
vst(old, 'Toneshifteq', [('f56bf8c5f60047cea5a7dd431717129a', 'ToneShift-EQ12M'),
                        ('c1de824999ae436585a775bc91ea8d7e', 'ToneShift-EQ12L')])
vst(new, 'ToneShiftEQ2', [('9b78b7fd3ca04b5e8fda77b6b0406177', 'ToneShift EQ 2.0')])
lv2(old, 'ToneShiftEQ.lv2', 'urn:brummer:toneshifteq', 'ToneShift-EQ12')
lv2(new, 'ToneShiftEQ2.lv2', 'urn:jee-mj:foss-plugins:toneshifteq2', 'ToneShift EQ 2.0')
