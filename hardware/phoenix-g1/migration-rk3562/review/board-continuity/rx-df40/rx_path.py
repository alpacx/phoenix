"""Reconstruct the only path between the two UART_RX pads using the reloaded copper."""
from check_c1643_banco import *
layers=[pcb.F_Cu,pcb.In1_Cu,pcb.In2_Cu,pcb.In3_Cu,pcb.In4_Cu,pcb.B_Cu]
signal='EXP_UART_RX'

def ordered(b):
    def terminal(s):
        ref,num=s.split('.')
        pad=b.FindFootprintByReference(ref).FindPadByNumber(num)
        assert pad.GetNetname()==signal and pad.IsOnLayer(layers[0])
        return (0,tuple(pad.GetPosition()))
    start,stop=map(terminal,('U1.Y25','J3.26'))
    assert start==(0,(48500000,23000000)) and stop==(0,(68500000,3855000))
    def endpoints(t):
        if isinstance(t,pcb.PCB_VIA):
            assert t.GetWidth(layers[0])==450000 and t.GetDrillValue()==200000
            assert t.GetViaType()==pcb.VIATYPE_THROUGH
            assert t.Padstack().UnconnectedLayerMode()==pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL
            return [(j,tuple(t.GetPosition())) for j,l in enumerate(layers) if t.FlashLayer(l)]
        assert t.GetWidth() in [76500,100000,127000,200000]
        return [(layers.index(t.GetLayer()),tuple(p)) for p in (t.GetStart(),t.GetEnd())]
    items={uid(t):t for t in b.GetTracks() if t.GetNetname()==signal}
    edges={i:endpoints(t) for i,t in items.items()}
    assert len(edges)==48 and all(len(e)==2 for e in edges.values())
    degrees=Counter(p for e in edges.values() for p in e)
    assert degrees=={p:1 if p in (start,stop) else 2 for p in degrees}
    out=[]
    via_layers=[]
    current=start
    while edges:
        k,=[i for i,e in edges.items() if current in e]
        s,e=edges.pop(k)
        if s!=current:s,e=e,s
        if s[0]!=e[0]:
            assert s[1]==e[1]
            via_layers.append([s[0],e[0]])
            row=dict(uuid=k,at_nm=s[1],via=[s[0],e[0]])
        else:
            width=items[k].GetWidth()/1000
            length=math.dist(s[1],e[1])/1000
            assert length>0
            row=dict(uuid=k,layer=s[0],start_nm=s[1],end_nm=e[1],width_um=width,length_um=length)
        out.append(row)
        current=e
    assert current==stop and via_layers==[[0,2],[2,3],[3,2],[2,3],[3,0]]
    return out
