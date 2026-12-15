"""BAT2: Atomic Wedgie for the bigger battery (Austin, 2026-12-15). TEST.
The battery lies along the long side that is at the bottom when the joystick
is on the left (-x, the RESET side), under the LCD board's overhang, against
the Pico, on the floor. New base and new lid:
- that side of the case moves out BAY_W, below the LCD board only; above it
  the lid slopes back in to the old wall, so the top face is unchanged;
- the base rail on that side is gone (the battery is there). The base wall
  leans in over the battery to a ledge under the LCD board edge instead;
- the floor under the battery is FLOOR_DROP lower, to make room for the ledge;
- a wire channel runs along the inside of the button-end wall to the plug slot;
- the inside is 52.6 long and the battery 52.26, so the button-end wall has a
  pocket CHAN_D deep at the battery's end, base and lid, for the wires to turn.
Everything else is the Wedgie Plus base and the v1.9 lid, cut at x=XS and
pulled apart. Rows BAT2-* in MEASUREMENTS. Run: .venv/bin/python cad/bat2_case.py
"""
import hashlib
import json
import math
from build123d import Pos, Rot, Compound, Plane, extrude, offset, loft, Kind
import wedgie_plus_base as WP
import v1_9 as L9
A=WP.A
L,M,S,P,J,V=WP.L,WP.M,WP.S,WP.P,WP.J,WP.V

ROOT=WP.ROOT
STL=ROOT/'stl/bat2'
BAT_L=52.26   # BAT2-L
BAT_T=7.42    # BAT2-T
BAT_W=13.16   # BAT2-W (the larger of the two readings)
CLEAR=.3      # BAT2-BAY: room around the battery, outward and upward
FLOOR_DROP=.6 # BAT2-FLOOR: floor under the battery 1.0 thick instead of P.FLOOR 1.6
LEAN=55.0     # BAT2-LEDGE: lean of the wall over the battery, degrees from vertical
SHOULDER=45.0 # BAT2-SHOULDER: outside slope of the lid, degrees from vertical
SHOULDER_UP=1.0  # BAT2-SHOULDER: slope meets the old wall this far above the LCD board back
CHAN_D=WP.SLOT_D  # BAT2-CHAN: wire channel as deep as the plug slot (AW3-SLOT)

PICO_X0=M.PICO_CX-P.P2/2          # Pico edge the battery lies against (P2)
BAY_X=PICO_X0-BAT_T-CLEAR         # inside face of the new wall
BAY_W=M.IX0-BAY_X                 # how far that side moves out
XS=PICO_X0-.15                    # cut plane: between the old rail and the Pico
TAN=math.tan(math.radians(LEAN))
Z_BAY=M.Z_FLOOR_TOP-FLOOR_DROP    # battery rests here
Z_BAT_TOP=Z_BAY+BAT_W
Z_LEAN=Z_BAT_TOP+CLEAR-(PICO_X0-BAT_T-BAY_X)/TAN  # lean starts here on the wall face; clears the battery's top corner by CLEAR
Z_SEAT=M.Z_LCD_BACK               # ledge top = old rail top
LEDGE_X=BAY_X+(Z_SEAT-Z_LEAN)*TAN # inner tip of the ledge
TONGUE_OUT=S.X0+S.SKIN+S.GAP-BAY_W  # outside face of the moved tongue
Z_KNEE=Z_SEAT-(M.IX0-TONGUE_OUT)/TAN  # outside of the lean leaves the tongue face here
Z_TONGUE=S.SEAM+S.LAP
GAP_H=S.GAP/math.cos(math.radians(LEAN))  # S.GAP measured square to the lean
Z_CUT=Z_SEAT+S.GAP                # lid above this is the v1.9 lid, untouched
Z_SH_TOP=Z_SEAT+SHOULDER_UP

def stretch(s):
    """Cut at x=XS, move the -x part out by BAY_W, fill between with the cut face."""
    big=60
    left=s & M.box(-big,XS,-big,big+60,-big,big)
    right=s & M.box(XS,big,-big,big+60,-big,big)
    out=right+Pos(-BAY_W,0,0)*left
    for f in right.faces():
        c=f.center()
        if abs(c.X-XS)<1e-6 and abs(abs(f.normal_at(c).X)-1)<1e-6:
            out+=extrude(f,BAY_W+P.EPS,dir=(-1,0,0))
    return out.clean()

def rail_y(b0):
    """y extent of the old -x rail (it stops short of the lid's end walls)."""
    bb=(b0 & M.box(M.IX0+.2,XS-.3,-10,70,Z_SEAT-1,Z_SEAT+1)).bounding_box()
    return bb.min.Y,bb.max.Y

def ledge(y0,y1):
    """Wall above the tongue, leaning in over the battery, flat on top under the LCD board."""
    pts=[(TONGUE_OUT,Z_TONGUE-P.EPS),(BAY_X,Z_TONGUE-P.EPS),(BAY_X,Z_LEAN),(LEDGE_X,Z_SEAT),(M.IX0,Z_SEAT),(TONGUE_OUT,Z_KNEE)]
    return M.wedge_x(pts,y0,y1)

def ledge_room(y0,y1):
    """What the lid must leave free for the ledge: its outside, S.GAP away."""
    x_at=lambda z:M.IX0-GAP_H-(Z_SEAT-z)*TAN
    xo=TONGUE_OUT-S.GAP
    zk=Z_SEAT-(M.IX0-GAP_H-xo)/TAN
    pts=[(xo,Z_TONGUE-P.EPS),(xo,zk),(x_at(Z_CUT),Z_CUT),(XS+1,Z_CUT),(XS+1,Z_TONGUE-P.EPS)]
    return M.wedge_x(pts,y0-S.GAP,y1+S.GAP)

def lid_fill():
    """Lid over the lean: solid from the moved wall in to the ledge's outside face, up to Z_CUT."""
    x_at=lambda z:M.IX0-GAP_H-(Z_SEAT-z)*TAN
    xa=BAY_X-.1  # just inside the moved thick wall, so they join
    za=Z_SEAT-(M.IX0-GAP_H-xa)/TAN
    return M.wedge_x([(xa,za-.5),(xa,Z_CUT),(x_at(Z_CUT)+.5,Z_CUT),(x_at(Z_CUT)+.5,Z_CUT-.1)],M.IY0-.5,M.IY1+.5)

def channel():
    y=M.IY0
    # Floor to tongue top, like the plug slot: stopping at the seam would leave the tongue above it standing on nothing.
    return M.box(BAY_X,M.PICO_CX-A.B.SLOT_W/2+P.EPS,y-CHAN_D,y+P.EPS,M.Z_FLOOR_TOP-FLOOR_DROP,Z_TONGUE+P.TOOL_EXT)

def end_pocket():
    """Room for the battery's wire end in the button-end wall (BAT2-POCKET)."""
    y=M.IY0
    return M.box(BAY_X,PICO_X0+.1,y-CHAN_D,y+.1,Z_BAY,Z_BAT_TOP+CLEAR)

def battery():
    """Everywhere the battery can be: from the pocket's back wall (CLEAR off) to the USB-end wall."""
    y0=M.IY0-CHAN_D+CLEAR;y1=M.IY1-.05
    assert y1-y0>=BAT_L+1.0  # at least 1 mm spare for the wires to turn
    return M.box(PICO_X0-BAT_T,PICO_X0,y0,y1,Z_BAY,Z_BAT_TOP)

def base():
    b0,_=WP.base()
    y0,y1=rail_y(b0)
    b=stretch(b0)
    b-=M.box(BAY_X,XS+P.EPS,M.IY0,M.IY1,M.Z_FLOOR_TOP-P.EPS,Z_SEAT+1)  # old rail, moved, out
    b-=M.box(BAY_X,PICO_X0+.1,M.IY0,M.IY1,Z_BAY,M.Z_FLOOR_TOP+P.EPS)   # lower floor under the battery
    b+=ledge(y0,y1)
    b-=channel()
    b-=end_pocket()
    return b.clean(),b0,(y0,y1)

def outline(shape,z):
    """Outer wire of a shape's slice at z, as a face."""
    sl=shape & M.box(-60,60,-60,120,z,z+.02)
    f=max((f for f in sl.faces() if abs(f.center().Z-z)<1e-6),key=lambda f:f.bounding_box().size.X*f.bounding_box().size.Y)
    from build123d import Face
    return Face(f.outer_wire())

def lid(yr):
    l0=L9.lid()
    y0,y1=yr
    big=60
    low=stretch(l0 & M.box(-big,big,-big,big+60,-big,Z_CUT))
    up=l0 & M.box(-big,big,-big,big+60,Z_CUT,big)
    low+=lid_fill()
    low-=ledge_room(y0,y1)
    low-=end_pocket()
    # Outside: the old outline growing outward 1:tan(SHOULDER) going down from Z_SH_TOP.
    o_old=outline(l0,Z_CUT-1);o_new=outline(low,S.SEAM+.5)
    h=(BAY_W+1)/math.tan(math.radians(SHOULDER))
    top=Pos(0,0,Z_SH_TOP-(Z_CUT-1))*o_old
    bot=Pos(0,0,Z_SH_TOP-h-(Z_CUT-1))*offset(o_old,BAY_W+1,kind=Kind.ARC)
    cone=loft([bot,top])
    slab=M.box(-big,big,-big,big+60,Z_SH_TOP-h,Z_SH_TOP)
    low-=(slab-cone) & M.box(-big,big,-big,big+60,-big,Z_CUT)
    new_col=extrude(Pos(0,0,Z_CUT-P.EPS-(S.SEAM+.5))*o_new,Z_SH_TOP-Z_CUT+P.EPS)
    old_col=extrude(Pos(0,0,-1)*o_old,Z_SH_TOP-Z_CUT+3)
    fill=(new_col & cone)-old_col
    out=up+low
    for s in fill.solids():out+=s
    return out.clean(),l0

def main():
    STL.mkdir(parents=True,exist_ok=True)
    # No W.shorten() here: WP.base() does it. The first print ran it twice (BAT2-FIX-LEN).
    b,b0,yr=base()
    l,l0=lid(yr)
    bat=battery();hw=M.hat()+M.pico()
    def vol(s):return sum(v.volume for v in s.solids())
    lb,lb0=l.bounding_box(),l0.bounding_box()
    # thinnest lid over the lean: from the ledge room to the outside face
    sh=math.radians(SHOULDER);xo=TONGUE_OUT-S.GAP
    def skin_at(z):
        x_in=min(M.IX0-GAP_H-(Z_SEAT-z)*TAN,M.IX0) if z>Z_SEAT-(M.IX0-GAP_H-xo)/TAN else xo
        x_out=max(S.X0-BAY_W,S.X0-(Z_SH_TOP-z)*math.tan(sh))
        return (x_in-x_out)*(math.cos(sh) if x_out>S.X0-BAY_W else 1)  # distance to the outside face: sloped above the shoulder's foot, upright below
    lid_skin=min(skin_at(Z_TONGUE+i*(Z_CUT-Z_TONGUE)/200) for i in range(201))
    above=M.box(-60,60,-60,120,Z_SH_TOP+.01,60)
    checks=dict(base_valid_single_solid=b.is_valid and len(b.solids())==1,
        lid_valid_single_solid=l.is_valid and len(l.solids())==1,
        battery_clear_of_base=J.overlap(b,bat)<1e-5,
        battery_clear_of_lid=J.overlap(l,bat)<1e-5,
        battery_clear_of_boards=J.overlap(hw,bat)<1e-5,
        boards_clear_of_base=J.overlap(b,hw)<1e-5,
        boards_clear_of_lid=J.overlap(l,hw)<=J.overlap(l0,hw)+1e-5,  # v1.9 itself overlaps the model board 0.2 at the USB end (V1.3-SHORTEN); length is checked below
        lid_base_touch_no_more_than_before=J.overlap(b,l)<=J.overlap(b0,l0)+1e-4,
        ledge_under_board_1mm=LEDGE_X>=1.0,
        ledge_starts_above_tongue=Z_LEAN>Z_TONGUE,
        lid_wall_whole_over_battery=all(len((l & M.box(-60,XS,y-.01,y+.01,S.SEAM,60)).solids())==1 for y in (5,13,26,40,48)),
        lid_skin_over_lean_1mm=lid_skin>=1.0,
        lid_same_above_shoulder=abs(vol(l & above)-vol(l0 & above))<1e-3,
        lid_same_height_and_length=abs(lb.max.Z-lb0.max.Z)<1e-6 and abs(lb.size.Y-lb0.size.Y)<1e-6,
        inside_length_as_v1_3=abs((M.IY1-M.IY0)-(P.L1+2*P.CLEAR-L.W.SHORTEN))<1e-6,  # BAT2-FIX-LEN
        only_wider_on_battery_side=abs(lb.max.X-lb0.max.X)<1e-6 and abs((lb0.min.X-lb.min.X)-BAY_W)<1e-3,
        reset_cap_clear=J.overlap(b,A.cap())<1e-5,
        battery_spare_length=round(M.IY1-.05-(M.IY0-CHAN_D+CLEAR)-BAT_L,2)>=1.0,
        wall_left_behind_channel=round(M.IY0-CHAN_D-S.Y0,2)>=1.2)
    J.export(V.origin(b),STL/'bat2-base.stl')
    J.export(V.origin(Rot(180,0,0)*l),STL/'bat2-lid.stl')
    report=dict(checks=checks,passed=all(checks.values()),
        wider_mm=round(BAY_W,2),case_mm=[round(v,2) for v in (lb.size.X,lb.size.Y,lb.max.Z-b.bounding_box().min.Z)],
        ledge_under_board=round(LEDGE_X,2),lean_z=[round(Z_LEAN,2),round(Z_SEAT,2)],
        shoulder_z=[round(Z_SH_TOP-BAY_W/math.tan(math.radians(SHOULDER)),2),round(Z_SH_TOP,2)],
        lid_skin_over_lean=round(lid_skin,2),
        battery_top_to_board=round(Z_SEAT-Z_BAT_TOP,2),
        sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(STL.glob('*.stl'))})
    print(json.dumps(report,indent=2))
    if not report['passed']:raise SystemExit('Validation failed')

if __name__=='__main__':main()
