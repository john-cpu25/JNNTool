# -*- coding: utf-8 -*-
"""
Dung mo hinh ket cau Revit tu file model.json (trich xuat tu cad_test_1.dwg).

Chay duoc trong:
  * Dynamo (Revit 2022-2027): node "Python Script" (CPython3 hoac IronPython2).
      IN[0] = duong dan file model.json (node File Path). Bo trong -> dung JSON_PATH ben duoi.
  * pyRevit / RevitPythonShell: chay truc tiep, sua JSON_PATH ben duoi.

Tao: Level, Grid, Cot (Structural Column), Dam (Structural Framing), San (Floor).
Can co san trong project (hoac script tu load tu thu vien Revit):
  - Family cot be tong chu nhat co tham so b, h   (vd M_Concrete-Rectangular-Column)
  - Family dam be tong chu nhat co tham so b, h   (vd M_Concrete-Rectangular Beam)
"""
import clr, json, os, sys

clr.AddReference('RevitAPI')
from Autodesk.Revit.DB import *
from Autodesk.Revit.DB.Structure import StructuralType
from System.Collections.Generic import List

JSON_PATH = r'C:\JNN\cad_test_1_revit\model.json'   # sua neu chay bang pyRevit

# ---------------------------------------------------------------- moi truong
DYNAMO = False
try:
    clr.AddReference('RevitServices')
    from RevitServices.Persistence import DocumentManager
    from RevitServices.Transactions import TransactionManager
    doc = DocumentManager.Instance.CurrentDBDocument
    DYNAMO = True
    try:
        if IN[0]:
            JSON_PATH = str(IN[0])
    except Exception:
        pass
except Exception:
    doc = __revit__.ActiveUIDocument.Document  # pyRevit / RPS

MM = 1.0 / 304.8
log = []

def P(x, y, z=0.0):
    return XYZ(x * MM, y * MM, z * MM)

with open(JSON_PATH, 'rb') as f:
    data = json.loads(f.read().decode('utf-8'))

# ---------------------------------------------------------------- transaction
class Tx(object):
    def __init__(self, name):
        self.name = name
    def __enter__(self):
        if DYNAMO:
            TransactionManager.Instance.EnsureInTransaction(doc)
        else:
            self.t = Transaction(doc, self.name)
            opt = self.t.GetFailureHandlingOptions()
            opt.SetClearAfterRollback(True)
            self.t.Start()
        return self
    def __exit__(self, et, ev, tb):
        if DYNAMO:
            TransactionManager.Instance.TransactionTaskDone()
        else:
            if et is None:
                self.t.Commit()
            else:
                self.t.RollBack()
        return False

def collect(cls):
    return list(FilteredElementCollector(doc).OfClass(cls).ToElements())

def set_param(el, bip, val):
    p = el.get_Parameter(bip)
    if p is not None and not p.IsReadOnly:
        p.Set(val)

def set_mark(el, mark):
    if mark:
        set_param(el, BuiltInParameter.ALL_MODEL_MARK, mark)

# ---------------------------------------------------------------- family / type
LIB_CANDIDATES = {
    BuiltInCategory.OST_StructuralColumns: [
        r'Structural Columns\Concrete\M_Concrete-Rectangular-Column.rfa',
        r'Structural Columns\Concrete\Concrete-Rectangular-Column.rfa'],
    BuiltInCategory.OST_StructuralFraming: [
        r'Structural Framing\Concrete\M_Concrete-Rectangular Beam.rfa',
        r'Structural Framing\Concrete\Concrete-Rectangular Beam.rfa'],
}

def find_bh_symbols(bic):
    res = []
    for s in FilteredElementCollector(doc).OfCategory(bic).OfClass(FamilySymbol):
        if s.LookupParameter('b') is not None and s.LookupParameter('h') is not None:
            res.append(s)
    return res

def try_load_family(bic):
    ver = doc.Application.VersionNumber
    roots = [r'C:\ProgramData\Autodesk\RVT %s\Libraries\%s' % (ver, lang)
             for lang in ('English', 'English-Imperial', 'English_I', 'US Metric', 'Vietnamese')]
    for root in roots:
        for rel in LIB_CANDIDATES[bic]:
            path = os.path.join(root, rel)
            if os.path.exists(path):
                try:
                    if doc.LoadFamily(path):
                        log.append('Da load family: ' + path)
                        return True
                except Exception:
                    pass
    return False

_type_cache = {}
def get_type(bic, b, h, prefix):
    key = (bic, b, h)
    if key in _type_cache:
        return _type_cache[key]
    syms = find_bh_symbols(bic)
    if not syms:
        try_load_family(bic)
        syms = find_bh_symbols(bic)
    if not syms:
        raise Exception('Khong tim thay family %s co tham so b,h. Hay load family be tong chu nhat roi chay lai.' % prefix)
    name = '%s%dx%d' % (prefix, b, h)
    sym = None
    for s in syms:
        if Element.Name.GetValue(s) == name:
            sym = s
            break
    if sym is None:
        sym = syms[0].Duplicate(name)
        sym.LookupParameter('b').Set(b * MM)
        sym.LookupParameter('h').Set(h * MM)
    if not sym.IsActive:
        sym.Activate()
    _type_cache[key] = sym
    return sym

_floor_cache = {}
def get_floor_type(th):
    if th in _floor_cache:
        return _floor_cache[th]
    name = 'JNN_San BTCT %dmm' % th
    fts = collect(FloorType)
    ft = None
    for t in fts:
        if Element.Name.GetValue(t) == name:
            ft = t
    if ft is None:
        base = [t for t in fts if not t.IsFoundationSlab]
        ft = base[0].Duplicate(name)
        cs = CompoundStructure.CreateSingleLayerCompoundStructure(
            MaterialFunctionAssignment.Structure, th * MM, ElementId.InvalidElementId)
        ft.SetCompoundStructure(cs)
    _floor_cache[th] = ft
    return ft

# ---------------------------------------------------------------- 1. Levels
levels = {}
with Tx('JNN - Levels & Grids'):
    exist = dict((l.Name, l) for l in collect(Level))
    vft_plan = None
    for v in collect(ViewFamilyType):
        if v.ViewFamily == ViewFamily.StructuralPlan:
            vft_plan = v
            break
    for L in data['levels']:
        lv = exist.get(L['name'])
        if lv is None:
            lv = Level.Create(doc, L['elev'] * MM)
            lv.Name = L['name']
            if vft_plan is not None:
                try:
                    vp = ViewPlan.Create(doc, vft_plan.Id, lv.Id)
                    vp.Name = 'KC - ' + L['name']
                except Exception:
                    pass
        else:
            lv.Elevation = L['elev'] * MM
        levels[L['name']] = lv

    # ------------------------------------------------------------ 2. Grids
    gnames = set(g.Name for g in collect(Grid))
    for g in data['grids']:
        if g['name'] in gnames:
            continue
        gr = Grid.Create(doc, Line.CreateBound(P(g['x1'], g['y1']), P(g['x2'], g['y2'])))
        try:
            gr.Name = g['name']
        except Exception:
            pass
log.append('Levels: %d, Grids: %d' % (len(data['levels']), len(data['grids'])))

# ---------------------------------------------------------------- 3. Columns
n = 0
with Tx('JNN - Columns'):
    for c in data['columns']:
        try:
            sym = get_type(BuiltInCategory.OST_StructuralColumns, c['b'], c['h'], 'JNN_C ')
            bl = levels[c['base']]
            tl = levels[c['top']]
            inst = doc.Create.NewFamilyInstance(P(c['x'], c['y'], bl.Elevation / MM), sym, bl,
                                                StructuralType.Column)
            set_param(inst, BuiltInParameter.FAMILY_BASE_LEVEL_PARAM, bl.Id)
            set_param(inst, BuiltInParameter.FAMILY_BASE_LEVEL_OFFSET_PARAM, 0.0)
            set_param(inst, BuiltInParameter.FAMILY_TOP_LEVEL_PARAM, tl.Id)
            set_param(inst, BuiltInParameter.FAMILY_TOP_LEVEL_OFFSET_PARAM, 0.0)
            set_mark(inst, c['mark'])
            n += 1
        except Exception as ex:
            log.append('Cot %s (%s,%s): %s' % (c['mark'], c['x'], c['y'], ex))
log.append('Cot da tao: %d / %d' % (n, len(data['columns'])))

# ---------------------------------------------------------------- 4. Beams
n = 0
with Tx('JNN - Beams'):
    for b in data['beams']:
        try:
            sym = get_type(BuiltInCategory.OST_StructuralFraming, b['b'], b['h'], 'JNN_D ')
            lv = levels[b['level']]
            z = lv.Elevation / MM
            ln = Line.CreateBound(P(b['x1'], b['y1'], z), P(b['x2'], b['y2'], z))
            inst = doc.Create.NewFamilyInstance(ln, sym, lv, StructuralType.Beam)
            set_mark(inst, b['mark'])
            if b.get('guess'):
                set_param(inst, BuiltInParameter.ALL_MODEL_INSTANCE_COMMENTS,
                          'JNN: kich thuoc doan tu be rong net CAD - can kiem tra')
            n += 1
        except Exception as ex:
            log.append('Dam %s: %s' % (b['mark'], ex))
log.append('Dam da tao: %d / %d' % (n, len(data['beams'])))

# ---------------------------------------------------------------- 5. Slabs
n = 0
with Tx('JNN - Slabs'):
    for s in data['slabs']:
        try:
            ft = get_floor_type(s['thickness'])
            lv = levels[s['level']]
            loops = List[CurveLoop]()
            for pts in s['loops']:
                cl = CurveLoop()
                for i in range(len(pts)):
                    a = pts[i]
                    bpt = pts[(i + 1) % len(pts)]
                    cl.Append(Line.CreateBound(P(a[0], a[1]), P(bpt[0], bpt[1])))
                loops.Add(cl)
            fl = Floor.Create(doc, loops, ft.Id, lv.Id)  # Revit 2022+
            set_param(fl, BuiltInParameter.FLOOR_HEIGHTABOVELEVEL_PARAM, s['offset'] * MM)
            set_param(fl, BuiltInParameter.FLOOR_PARAM_IS_STRUCTURAL, 1)
            set_param(fl, BuiltInParameter.ALL_MODEL_INSTANCE_COMMENTS, s['name'])
            n += 1
        except Exception as ex:
            log.append('San %s: %s' % (s['name'], ex))
log.append('San da tao: %d / %d' % (n, len(data['slabs'])))

OUT = '\n'.join(log)
if not DYNAMO:
    print(OUT)
