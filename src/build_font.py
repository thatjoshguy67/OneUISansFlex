"""Build a private One UI Sans Lab variable font from the local APP VF 1.000.
Run with fonttools, brotli and uharfbuzz installed. No source files are overwritten.
"""
from pathlib import Path
from round_corners import rounded_rows
from design import model, refine, side_indices, OVALS, balance, tangencies
from itertools import product
from math import radians, tan
from functools import lru_cache
from hashlib import sha1
import sys, os
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._f_v_a_r import Axis, NamedInstance
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.otlLib.builder import buildStatTable
from fontTools.varLib.varStore import OnlineVarStoreBuilder
from fontTools.varLib.builder import buildVarDevTable, buildVarIdxMap
from fontTools.ttLib.tables import otTables as ot

source=Path(sys.argv[1]) if len(sys.argv)>1 and sys.argv[1]!='--proof' else Path(os.environ.get('ONE_UI_SANS_SOURCE', Path.home()/'Library/Fonts/Variable One UI Sans.ttf'))
if sha1(source.read_bytes()).hexdigest() != 'ab38d66c6d9227e41a24ef73196ac6e11de4ca9e':
    sys.exit('Expected the original One UI Sans APP VF 1.000 with the matching outline topology.')
font=TTFont(source,recalcTimestamp=False)
names=font['name']
glyf=font['glyf']
metrics=font['hmtx'].metrics
variations=font['gvar'].variations
order=font.getGlyphOrder()
tags=['wght','wdth','GRAD','ital','ROND','opsz']
slope=tan(radians(11))
def region(loc):
    return {tag:(min(0,k),k,max(0,k)) for tag,k in zip(tags,loc) if k}
def grid(*ranges):
    return sorted(product(*ranges),key=lambda l:sum(bool(i) for i in l))
both=(0,-1,1)
locations=grid(both,both,both,(0,1))
origin=locations[0]
width={-1:.80,0:1.,1:1.25}
# Fractions of the source's adjacent weight interval. Taper the correction
# at Hairline and Black to leave room for fine strokes and open counters.
grade={-1:(0,-.11,.255),0:(0,-.275,.17),1:(0,-.19,.07)}
comp={-1:(0,.12,-.10),0:(0,.185,-.255),1:(0,.085,-.29)}
def factors(w,d,g):
    # Negative corrections at Regular use the light master, positive use Black.
    a=grade[w][0 if not g else 1 if g<0 else 2]
    b=comp[w][0 if not d else 1 if d<0 else 2]
    def split(v):
        if w==-1:return -v,0
        if w==1:return 0,v
        return max(-v,0),max(v,0)
    return (*split(a),*split(b))
def split_differences(rows, axes):
    # In-place tensor-product differences yield additive gvar/VarStore tuples.
    for i in range(axes):
        for loc,values in rows.items():
            if loc[i]:
                base=rows[loc[:i]+(0,)+loc[i+1:]]
                rows[loc]=[v-b for v,b in zip(values,base)]
def set_names():
    for key,value in {1:'One UI Sans Lab',2:'Regular',3:'1.105;LAB;OneUISansLab-Regular',
        4:'One UI Sans Lab Regular',5:'Version 1.105; Local experiment',6:'OneUISansLab-Regular',
        16:'One UI Sans Lab',17:'Regular',25:'OneUISansLab',
        10:'Unofficial local variation study. Original One UI Sans APP VF by Dalton Maag for Samsung. Added axes and italic outlines are experimental.'}.items():
        names.setName(value,key,3,1,0x409)
    fv=font['fvar']
    for tag,label,lo,default,hi in [('wdth','Width',80,100,125),('GRAD','Grade',-75,0,75),('ital','Italic',0,0,1),('ROND','Roundness',0,0,100),('opsz','Optical size',8,18,144)]:
        a=Axis(); a.axisTag=tag; a.axisNameID=names.addName(label,platforms=((3,1,0x409),))
        a.minValue=lo; a.defaultValue=default; a.maxValue=hi; fv.axes.append(a)
        font['avar'].segments[tag]={-1.:-1.,0.:0.,1.:1.}
    font['avar'].segments['opsz'].update({(x-18)/126:y for x,y in [(32,.35),(60,.66),(96,.87)]})
    weights=['Hairline','Thin','Light','Regular','Medium','SemiBold','Bold','ExtraBold','Black']
    fv.instances=[]
    for d,prefix in [(100,''),(80,'Condensed '),(125,'Expanded ')]:
        for i in (0,1):
            for w,style in enumerate(weights,1):
                if d!=100 and w not in (4,7):continue
                inst=NamedInstance()
                label=(prefix+('' if w==4 and (prefix or i) else style)+(' Italic' if i else '')).strip().replace('  ',' ')
                inst.subfamilyNameID=names.addName(label,platforms=((3,1,0x409),))
                inst.coordinates=dict(wght=w*100,wdth=d,GRAD=0,ital=i,ROND=0,opsz=18); fv.instances.append(inst)
    for w,label in [(400,'Rounded'),(700,'Rounded Bold')]:
        inst=NamedInstance()
        inst.subfamilyNameID=names.addName(label,platforms=((3,1,0x409),))
        inst.coordinates=dict(wght=w,wdth=100,GRAD=0,ital=0,ROND=100,opsz=18)
        fv.instances.append(inst)
    for size,label in [(8,'Caption'),(72,'Display')]:
        inst=NamedInstance()
        inst.subfamilyNameID=names.addName(label,platforms=((3,1,0x409),))
        inst.coordinates=dict(wght=400,wdth=100,GRAD=0,ital=0,ROND=0,opsz=size)
        fv.instances.append(inst)
    def val(x,label,normal=False,link=None):
        item=dict(value=x,name=label,flags=2 if normal else 0)
        if link is not None:item['linkedValue']=link
        return item
    buildStatTable(font,[
        dict(tag='wght',name='Weight',ordering=1,values=[val(w*100,s,w==4,700 if w==4 else None) for w,s in enumerate(weights,1)]),
        dict(tag='wdth',name='Width',ordering=0,values=[val(80,'Condensed'),val(100,'Normal',True),val(125,'Expanded')]),
        dict(tag='GRAD',name='Grade',ordering=2,values=[val(-75,'Low Grade'),val(0,'Normal',True),val(75,'High Grade')]),
        dict(tag='ital',name='Italic',ordering=3,values=[val(0,'Roman',True,1),val(1,'Italic')]),
        dict(tag='ROND',name='Roundness',ordering=4,values=[val(0,'Normal',True),val(100,'Rounded')]),
        dict(tag='opsz',name='Optical size',ordering=5,values=[val(8,'Caption'),val(18,'Text',True),val(72,'Display')])],windowsNames=True,macNames=False)
    font['head'].fontRevision=1.105

# The source has just the two endpoint tuples, both with a stationary origin.
adv={}
for n in order:
    vs=variations[n]
    if vs:assert [t.axes for t in vs]==[region((-1,)),region((1,))]
    adv[n]=(metrics[n][0],*(t.coordinates[-3][0] for t in vs)) if vs else (metrics[n][0],0,0)
def advance(n,w):
    a=adv[n]
    return a[0]+(a[1] if w==-1 else a[2] if w else 0)

stretch,padding,chars=model(font,adv,advance)
def cell(n,w,d,opt=0):
    return round(advance(n,w)*stretch(n,w,d))+padding(n,w,opt)

def layout():
    # Keep horizontal metrics in sync with phantom points, even for engines
    # using HVAR without instantiating the outline. Grade never moves advances.
    hloc=grid(both,both,(0,),(0,),(0,),both)
    def store(locs):
        b=OnlineVarStoreBuilder(tags); b.setSupports([region(l) for l in locs[1:]])
        return b
    hb=store(hloc)
    idx=[]
    for n in order:
        rows={l:[cell(n,l[0],l[1],l[5])] for l in hloc}
        split_differences(rows,6)
        idx.append(hb.storeDeltas([rows[l][0] for l in hloc[1:]]))
    h=font['HVAR'].table
    h.VarStore=hb.finish();h.AdvWidthMap=buildVarIdxMap(idx,order)
    # Rebuild the positioning store. Preserve the existing kerning adjustments
    # at each weight, scale them with width, and shear anchors along with marks.
    old=font['GDEF'].table.VarStore
    gloc=grid(both,both,(0,),(0,1),(0,),both)
    gb=store(gloc)
    def samples(base,device):
        out={0:base,-1:base,1:base}
        if device is not None:
            assert device.DeltaFormat==0x8000
            data=old.VarData[device.StartSize]
            for ri,delta in zip(data.VarRegionIndex,data.Item[device.EndSize]):
                out[(-1,1)[ri]]=base+delta
        return out
    @lru_cache(None)
    def dev(deltas):
        return buildVarDevTable(gb.storeDeltas(deltas)) if any(deltas) else None
    def device(rows):
        split_differences(rows,6)
        return dev(tuple(rows[l][0] for l in gloc[1:]))
    owners={}
    for lookup in font['GPOS'].table.LookupList.Lookup:
        for st in lookup.SubTable:
            t=st.ExtSubTable if lookup.LookupType==9 else st
            if hasattr(t,'BaseArray'):
                for n,rec in zip(t.BaseCoverage.glyphs,t.BaseArray.BaseRecord):
                    for anchor in rec.BaseAnchor:
                        if anchor:owners[id(anchor)]=n
    seen=set()
    @lru_cache(None)
    def kern(left,normal,right):
        x={-1:left,0:normal,1:right}
        return device({l:[round(x[l[0]]*width[l[1]]*(.86 if l[5]<0 else 1. if not l[5] else 1.04))] for l in gloc})
    def visit(o):
        if isinstance(o,(int,float,str,bytes,type(None))) or id(o) in seen:return
        seen.add(id(o))
        if isinstance(o,ot.ValueRecord):
            if not o.XAdvance and not o.XAdvDevice:return
            x=samples(o.XAdvance,o.XAdvDevice)
            o.XAdvDevice=kern(x[-1],x[0],x[1])
        elif isinstance(o,ot.Anchor):
            x=samples(o.XCoordinate,getattr(o,'XDeviceTable',None))
            y=samples(o.YCoordinate,getattr(o,'YDeviceTable',None))
            o.Format=3
            base=owners.get(id(o))
            def anchor(loc):
                w,d,_,i,_,op=loc
                scale=stretch(base,w,d) if base else width[d]
                side=padding(base,w,op)/2 if base else 0
                return round(x[w]*scale+side)+i*round(slope*y[w])
            o.XDeviceTable=device({loc:[anchor(loc)] for loc in gloc})
            o.YDeviceTable=device({loc:[y[loc[0]]] for loc in gloc})
        else:
            for v in (o if isinstance(o,(list,tuple)) else o.values() if isinstance(o,dict) else vars(o).values()):visit(v)
    visit(font['GPOS'].table)
    font['GDEF'].table.VarStore=gb.finish()

# Preserve the join edges of box drawing and block elements.
square={n for cp,n in font.getBestCmap().items() if 0x2500<=cp<=0x259f}
def outlines(n):
    glyph=glyf[n]
    co,ctrl=glyf._getCoordinatesAndControls(n,metrics)
    vs=variations[n]
    for t in vs:t.calcInferredDeltas(co,ctrl.endPts)
    null=[(0,0)]*len(co)
    light,black=(t.coordinates for t in vs) if vs else (null,null)
    composite=glyph.isComposite()
    dots=[]
    if n in ('period','exclam','question','bullet','uni0307','uni0308'):
        start=0
        for end in ctrl.endPts:
            if end+1-start==12:dots.append((start,end+1))
            start=end+1
    data=[]
    for j,((x,y),(lx,ly),(bx,by)) in enumerate(zip(co[:-4],light,black)):
        child=adv[glyph.components[j].glyphName] if composite else (0,0,0)
        # Centre the ink shift in the original cell. Composite origins need
        # the inverse of that same offset for the child they reference.
        data.append((x,y,lx,ly,bx,by,lx-(adv[n][1]-child[1])/2,bx-(adv[n][2]-child[2])/2))
    rows={}
    lower=chars.get(n,'').islower() or n in ('dotlessi','uni0237')
    ligature=n in ('uniFB00','uniFB01','uniFB02','uniFB03','uniFB04')
    handles=[] if n in ('f','l','dotlessi') or dots or n in OVALS or n in set('nhmuUbdpqgecCGSsa') else tangencies(glyph)
    def master(loc,opt=0):
        w,d,g,i=loc
        a,b,c,e=factors(w,d,g)
        scale=stretch(n,w,d)
        pad=padding(n,w,opt)
        # Interpolate a smaller fraction of the weight model for narrow
        # letters. Protect the counters of the bold condensed masters.
        fraction=(scale-1)/(width[d]-1) if d else 1.
        c*=fraction;e*=fraction
        dense=n in ('a','e','s','m','g','B','eight','six','nine','three')
        if d<0 and w==1:
            e=-.058 if dense else -.012
            if g>0:b*=.56
        if d<0 and w==0 and dense:e*=.73
        # Small text gets a taller x-height, wider apertures and a slight
        # ink boost. At display sizes relieve the horizontal strokes.
        ink=({-1:.17,0:.052,1:-.026}[w] if opt<0 else
             {-1:-.035,0:-.105,1:-.076}[w] if opt>0 else 0.)
        dl,db=(-ink,0) if w<0 or (not w and ink<0) else (0,ink)
        extra_x=.28 if opt>0 else .88
        pts=[]
        for j,(x,y,lx,ly,bx,by,cl,cb) in enumerate(data):
            x0=x+(lx if w<0 else bx if w>0 else 0)
            y0=y+(ly if w<0 else by if w>0 else 0)
            xp=(x0+(a+c+dl*extra_x)*cl+(b+e+db*extra_x)*cb)*scale
            yp=y0+(a+dl)*ly+(b+db)*by
            if composite:
                child=glyph.components[j].glyphName
                xp+=.5*(advance(child,w)*(scale-stretch(child,w,d))+pad-padding(child,w,opt))
                if ligature and (d or opt):
                    # Each component begins after the preceding cells.
                    if advance(child,w):
                        xp=sum(cell(cc.glyphName,w,d,opt) for cc in glyph.components[:j])
                    else:
                        prev=glyph.components[j-1].glyphName
                        xp=pts[-1][0]+cell(prev,w,d,opt)/2
            else:
                xp+=pad*.5
                if opt:
                    rise=27 if opt<0 else -17
                    if lower:
                        yp+=rise*max(0,min(1,yp/510,(748-yp)/208))
                    elif not adv[n][0] and y>530:
                        yp+=rise*.85
            pts.append((xp,yp))
        if not composite:
            pts=refine(n,pts,w,d,i,opt)
            if i and handles:balance(pts,handles,d)
        # Keep dots circular and perpendicular to the baseline.
        fixed={}
        for lo,hi in dots:
            piece=pts[lo:hi]
            xs,ys=zip(*piece)
            cx=(max(xs)+min(xs))/2;cy=(max(ys)+min(ys))/2
            ratio=(max(ys)-min(ys))/(max(xs)-min(xs))
            for j in range(lo,hi):
                x,y=pts[j]
                if d or g or opt:pts[j]=(cx+(x-cx)*ratio,y)
                fixed[j]=cy
        base=0 if composite else 265
        out=[]
        for j,(x,y) in enumerate(pts):
            out.extend([round(x)+i*round(slope*(fixed.get(j,y)-base)),round(y)])
        out.extend([0,0,cell(n,w,d,opt),0,0,0,0,0])
        return out
    for loc in locations:rows[loc]=master(loc)
    extra=side_indices(n)
    if extra:
        glyph.flags=bytearray(f for j,flag in enumerate(glyph.flags) for f in [flag]*(1+(j in extra)))
        glyph.endPtsOfContours=[end+sum(k<=end for k in extra) for end in glyph.endPtsOfContours]
        glyph.coordinates=GlyphCoordinates(zip(rows[origin][:-8:2],rows[origin][1:-8:2]))
    # Optical sizes share the same endpoints and topology. Keep their
    # changes independent of grade, with corrections by weight and width.
    optical={}
    for w,d,g,i in grid(both,both,(0,),(0,1)):
        loc=(w,d,g,i)
        for op in (-1,1):
            optical[loc+(0,op)]=[v-b for v,b in zip(master(loc,op),rows[loc])]

    rounded=None
    if not composite and n not in square and glyph.numberOfContours>0:
        rounded=rounded_rows(n,glyph,rows,origin,slope)
    if rounded:
        plan=rounded[1]
        rounded=rounded[0]
        for loc,vals in optical.items():
            optical[loc]=[v for j,pair in enumerate(zip(vals[:-8:2],vals[1:-8:2])) for point in [pair]*(4 if j in plan else 1) for v in point]+vals[-8:]
    split_differences(optical,4)
    split_differences(rows,4)
    variations[n]=[TupleVariation(region(l),list(zip(vals[::2],vals[1::2]))) for l,vals in rows.items() if l!=origin and any(vals)]
    for l,vals in optical.items():
        if any(vals):variations[n].append(TupleVariation(region(l),list(zip(vals[::2],vals[1::2]))))
    if rounded:
        split_differences(rounded,4)
        for l,vals in rounded.items():
            if any(vals):
                coords=list(zip(vals[::2],vals[1::2]))+[(0,0)]*4
                variations[n].append(TupleVariation(region(l+(1,)),coords))

if __name__=='__main__':
    print('Building layout and metrics',flush=True)
    set_names()
    layout()
    from rounded_kerning import add_kerning
    add_kerning(font)
    # Original grid-fitting instructions assume upright topology, stroke
    # widths and control values. Leave rasterization to the host engine.
    glyf.removeHinting()
    for tag in ('cvar','cvt ','prep','fpgm','hdmx','LTSH','VDMX'):
        if tag in font:del font[tag]
    font['gasp'].gaspRange={65535:15}
    proof='--proof' in sys.argv
    if proof:
        from fontTools import subset
        opt=subset.Options()
        opt.layout_features=['*']
        sub=subset.Subsetter(options=opt)
        sub.populate(unicodes=range(32,256))
        sub.subset(font)
        variations=font["gvar"].variations
        glyf=font["glyf"]
        order=font.getGlyphOrder()
    for j,n in enumerate(order):
        outlines(n)
        if j%750==0:print('Outlines',j,flush=True)
    print('Writing TTF',flush=True)
    if proof:
        font.save('work/pilot.ttf');sys.exit(0)
    font.save('OneUISansLab-VF.ttf')
