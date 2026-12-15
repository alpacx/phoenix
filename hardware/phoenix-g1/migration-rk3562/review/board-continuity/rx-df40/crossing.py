"""Recompute both shadows at the unchanged interruption of the In4 plane."""
from check_c1643_banco import *
from pmu_rear_metrology import shadow
I4,I3,B=pcb.In4_Cu,pcb.In3_Cu,pcb.B_Cu

def crossing(a,b,old,new,plan):
    ops=read(W/'actions.json')
    series=read(W/'series.json')
    def replacements(k):
        if k not in series:return [k]
        return [str(uuid5(NAMESPACE_URL,'phoenix/rk3562/'+plan['stage']+'/'+str(j)+'/'+str(h)))
                for j in series[k] for h in range(len(ops[j][-1])-1)]
    def obj(table,key):
        row,=[t for i,t in table.items() if i.startswith(key)]
        return row
    def cut(u,v):
        x=pcb.SHAPE_POLY_SET(u)
        x.BooleanSubtract(v)
        return x
    def common(u,v):
        x=pcb.SHAPE_POLY_SET(u)
        x.BooleanIntersection(v)
        return x
    A=reference(a,I4)
    B0=reference(b,I4)
    rail=uid(obj(old,'4015aed2'))
    for t in (old[rail],new[rail]):
        assert t.GetLayer()==I4 and t.GetNetname()=='+3V3_SYS' and t.GetWidth()==800000
        assert tuple(t.GetStart())==(52500000,26250000) and tuple(t.GetEnd())==(52500000,11500000)
    def part(table,ids,plane,net):
        x=pcb.SHAPE_POLY_SET()
        for i in ids:
            t=table[i]
            assert t.GetNetname()==net
            assert (t.GetLayer(),t.GetWidth())==((I3,1000000) if net=='+5V_MAIN' else (B,300000))
            x.BooleanAdd(shadow(t,t.GetLayer()))
        return cut(x,plane)
    def bounds(poly):
        box=poly.BBox()
        return [box.GetX(),box.GetY(),box.GetX()+box.GetWidth(),box.GetY()+box.GetHeight()]
    def area(poly):
        return poly.Area()/1e6
    # Ground-free strip around the 800 um rail. The original shadow
    # also reached the CLK via to the west. No new shape may do so.
    strip=pcb.SHAPE_POLY_SET()
    new[rail].TransformShapeToPolygon(strip,I4,200500,25,pcb.ERROR_OUTSIDE)
    def prove(keys,net):
        previous=[uid(obj(old,i)) for i in keys]
        current=[i for k in previous for i in replacements(k)]
        pre=part(old,previous,A,net)
        post=part(new,current,B0,net)
        removed,added=cut(pre,post),cut(post,pre)
        for obj_mask in (pre,post):
            left,top,right,bottom=bounds(obj_mask)
            assert 11500000<top<bottom<26250000
            if obj_mask is post:
                assert 51899500<=left<right<=53100500
                assert cut(post,strip).Area()==cut(added,strip).Area()==0
            assert not common(obj_mask,A).Area() and not common(obj_mask,B0).Area()
        if net=='VDD_LOGIC':
            assert not removed.Area() and not added.Area() and post.Area()==pre.Area()
        else:
            assert 0<post.Area()<pre.Area() and removed.Area()>added.Area()
        singles={k:area(part(new,[k],B0,net)) for k in current}
        assert max(singles.values())<=area(pre)
        return dict(net=net,rail=rail,previous=previous,current=current,before_um2=area(pre),after_um2=area(post),
                    before_box_nm=bounds(pre),after_box_nm=bounds(post),removed_um2=area(removed),added_um2=area(added),
                    added_over_previous_ground_um2=area(common(post,A)),over_new_ground_um2=area(common(pre,B0)),
                    outside_strip_um2=[area(cut(obj,strip)) for obj in (pre,post)],
                    improved_um2=area(pre)-area(post),individual_um2=singles)
    power=['90aac35b','9b8bf891','d490ac82','7ab6e916','d5f7fa8c']
    table=[prove([k],'+5V_MAIN') for k in power]+[prove(['486245fb'],'VDD_LOGIC')]
    union=prove(power,'+5V_MAIN')
    assert union['improved_um2']>110000
    return dict(sha256=sha(ROOT/plan['stage']/NAME),union=union,series=table)
