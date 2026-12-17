"""Atomic Wedgie 2000 (Austin's name; was "Desk Wedgie"), 2026-12-16. TEST. The battery is the stand.
The normal Wedgie stands on a flat stand, tilted back, like an old monitor
(Austin's sketches, version 4 of the concepts). The YDL 103450 battery lies
flat in the stand. Four printed parts plus a test block:
- lid: the v1.9 lid, unchanged (not built here);
- middle: the Wedgie Plus base with a foot on its bottom edge. The foot has
  two snap fingers and a boss; they push into the stand's top and click under
  it. A wire way runs up through the foot into the case at the button end;
- stand: a box, open underneath, flat on top with a sloped front. Printed
  upside down, so nothing bridges;
- door: slides into the stand's underside from the back and keeps the battery in;
- block: the battery at its largest size, for testing before it arrives.
Frames: "case" is the usual one (x up the face, y along, z out of the screen).
"Stand" is X along the length, Y front to back, Z up from the desk. LOC takes
case to stand. Rows DESK-* and BAT4-* in MEASUREMENTS.
Run: .venv/bin/python cad/desk_wedgie.py
"""
import hashlib
import json
import math
from build123d import Pos, Rot, Plane, Location, Compound, Box
import wedgie_plus_base as WP
import v1_9 as L9
A=WP.A
L,M,S,P,J,V=WP.L,WP.M,WP.S,WP.P,WP.J,WP.V

ROOT=WP.ROOT
STL=ROOT/'stl/atomic-wedgie-2000'  # Austin's name, 2026-12-16
BIG=200

BAT_T,BAT_W,BAT_L=10.0,34.0,52.0  # BAT4-SPEC: pack max thickness, width, length
ROOM=.75        # DESK-ROOM: room round the battery, each side, in plan
ROOM_UP=.9      # DESK-ROOM: room over the battery
TILT=20.0       # DESK-LOOK: case tilted back, degrees
DEPTH=44.6      # DESK-LOOK: stand front to back
FRONT=8.0       # DESK-LOOK: the case's lowest edge sits this far behind the stand's front
SLOPE=4.5       # DESK-LOOK: 45 degree slope on the stand's top front edge, measured down the face
DOOR_T=1.4      # DESK-DOOR: door thickness (= S.SKIN, a wall that prints well)
DOOR_PLAY=.15   # DESK-DOOR: door to battery floor
DOOR_RAKE=1.2   # DESK-DOOR: door edges lean in this much over its thickness (dovetail)
ROOF=2.4        # DESK-JOINT: stand roof thickness
LEDGE=1.2       # DESK-JOINT: roof left above the hook
TIP=.3          # DESK-JOINT: finger tip below the roof underside (ROOM_UP is 0.9)
ENG=.7          # DESK-JOINT: hook depth
FT=1.0          # DESK-JOINT: finger thickness
FROOT=2.0       # DESK-JOINT: finger starts this far up inside the case's bottom wall (wall is 3.0)
FLEX=ENG+.3     # DESK-JOINT: room behind the finger to bend
FGAP=.5         # DESK-JOINT: slit on the hook side of the finger (wide enough not to fuse on the bed)
FIT=.2          # = S.GAP, the sliding fit already proven between lid and base
JFIT=.3         # DESK-JOINT: fit of fingers and boss in the roof; the roof's top is on the bed, where holes print tight
FINGER_Y=(11.5,41.5)  # DESK-JOINT: finger centres along the case, hooks facing outward
BOSS_Y=(15.5,37.5)    # DESK-JOINT: boss between the fingers
BOSS_D=1.6      # DESK-JOINT: boss depth into the roof
BOSS_IN=1.2     # DESK-JOINT: boss stops this far short of the foot's front face
WAY_Y=(1.2,8.2) # DESK-WIRE: wire way along the case (7.0 wide; plug is 4.15, PLUG-1)
WAY_TOP=1.2     # DESK-WIRE: wire way stops this far below the seam (5.5 tall; plug is 4.12 / 3.11)
CHAN_D=WP.SLOT_D  # DESK-WIRE: channel in the button-end wall, as deep as the plug slot (AW3-SLOT, BAT2-CHAN)
FOOT_Y=(0.0,52.0) # DESK-JOINT: foot along the case: the straight part of the bottom edge (corners are R 3.8)
BUMP=.35        # DESK-DOOR: detent bump height

LEN=None                            # stand is as long as the case; set in build(), after WP.base() has shortened the USB end
Z_BAT=DOOR_T+DOOR_PLAY              # battery rests here
Z_CAV=Z_BAT+BAT_T+ROOM_UP           # cavity top
H=Z_CAV+ROOF                        # stand height
CX0,CX1=-BAT_L/2-ROOM,BAT_L/2+ROOM  # cavity along X
CY0=(DEPTH-BAT_W)/2-ROOM;CY1=(DEPTH+BAT_W)/2+ROOM
UP=Plane(origin=(0,0,0),x_dir=(0,0,1),z_dir=(0,-1,0)).location  # case x up, screen to the front, joystick left

def _loc():
    lid_top=L9.lid().bounding_box().max.Z
    r=Rot(-TILT,0,0)*UP
    env=r*M.box(S.X0,S.X1,S.Y0,S.Y1,M.Z_BOTTOM,lid_top)
    bb=env.bounding_box()
    return Pos(-(bb.min.X+bb.max.X)/2,FRONT-bb.min.Y,H-bb.min.Z)*r,lid_top

def cb(loc,d0,d1,y0,y1,z0,z1):
    """Box in the case frame, placed in the stand frame. d = distance below the case's bottom edge face."""
    return loc*M.box(S.X0-d1,S.X0-d0,y0,y1,z0,z1)

def slab(z0,z1):return M.box(-BIG,BIG,-BIG,BIG,z0,z1)

def wx(loc,y):
    """Stand X of a case y."""
    return (loc*Pos(S.X0,y,M.Z_BOTTOM)).position.X

def stand_body():
    s=M.rbox(-LEN/2,LEN/2,0,DEPTH,0,H,P.CORNER_R)
    k=SLOPE/math.sqrt(2)
    s-=Pos(0,0,H)*Rot(45,0,0)*M.box(-BIG,BIG,-k,k,-k,k)
    s-=M.box(CX0,CX1,CY0,CY1,-1,Z_CAV)
    return s-door(FIT,cut=True)

def door(grow=0.0,cut=False):
    """Dovetail plate: wide face up (inside), narrow face down. Slides in from the back.
    grow: clearance added all round (for the slot it runs in)."""
    g=grow;x0,x1=CX0-g,CX1+g;r=DOOR_RAKE;t=DOOR_T+(DOOR_PLAY-.05 if cut else 0)
    y_front=CY0-r-g;y_back=DEPTH+(1 if cut else 0)
    pts=[(x0,-.01 if cut else 0),(x1,-.01 if cut else 0),(x1+r,DOOR_T),(x1+r,t),(x0-r,t),(x0-r,DOOR_T)]
    d=M.wedge_x(pts,y_front,y_back)
    # front edge raked the same way, tucks under the front wall
    d-=Pos(0,y_front,0)*Rot(-math.degrees(math.atan2(r,DOOR_T)),0,0)*M.box(-BIG,BIG,-5,0,-5,5) if not cut else Compound(children=[])
    if cut:return d
    # detent bumps on top, under the back wall; finger notch underneath at the back
    for x in (-18,18):d+=M.wedge_x([(x-2,DOOR_T-.01),(x+2,DOOR_T-.01),(x+1,DOOR_T+BUMP),(x-1,DOOR_T+BUMP)],CY1+1.2,CY1+2.4)
    d-=M.box(-6,6,DEPTH-2.0,DEPTH+1,-1,.7)
    return d

def bump_grooves():
    return Compound(children=[M.box(x-2.3,x+2.3,CY1+1.0,CY1+2.6,Z_BAT-.01,Z_BAT+BUMP+.1) for x in (-18,18)])

def back_wall_gap():
    """The back wall stops above the door."""
    return M.box(CX0-DOOR_RAKE-FIT,CX1+DOOR_RAKE+FIT,CY1-.01,DEPTH+1,-1,Z_BAT)

def foot(loc):
    """The case's back half carried down to the stand's top (case z from the back face to the seam)."""
    return cb(loc,-.01,20,FOOT_Y[0],FOOT_Y[1],M.Z_BOTTOM,S.SEAM) & slab(H,BIG)

def boss(loc,grow=0.0):
    g=grow
    return cb(loc,-.01,25,BOSS_Y[0]-g,BOSS_Y[1]+g,M.Z_BOTTOM-g,S.SEAM-BOSS_IN+g) & slab(H-BOSS_D-(g if g else 0),H+.01)

def finger(loc,yf,sgn):
    """Flat spring in the case's print plane, hook on the outside (sgn = +1 hooks toward +y)."""
    yi,yo=yf-sgn*FT/2,yf+sgn*FT/2
    body=cb(loc,-FROOT,30,min(yi,yo),max(yi,yo),M.Z_BOTTOM,S.SEAM) & slab(H-ROOF-TIP,BIG)
    xo=wx(loc,yo);s=-sgn  # case +y is stand -X
    zl,zt=H-LEDGE,H-ROOF-TIP
    prof=[(xo-s*.01,zl),(xo+s*ENG,zl),(xo+s*ENG,zl-.6),(xo-s*.01,zt)]
    hook=M.wedge_x(prof,-BIG,BIG) & cb(loc,0,30,-BIG,BIG,M.Z_BOTTOM,S.SEAM)
    return body+hook

def finger_slits(loc,yf,sgn):
    """Free the finger inside the foot and the case's bottom wall."""
    yi,yo=yf-sgn*FT/2,yf+sgn*FT/2
    a=sorted((yi,yi-sgn*FLEX));b=sorted((yo,yo+sgn*FGAP))
    return cb(loc,-FROOT,30,a[0],a[1],M.Z_BOTTOM-1,S.SEAM)+cb(loc,-FROOT,30,b[0],b[1],M.Z_BOTTOM-1,S.SEAM)

def finger_hole(loc,yf,sgn):
    """What the stand's roof must leave free for one finger: a slot it passes through bent, and the pocket the hook springs into."""
    yi,yo=yf-sgn*FT/2,yf+sgn*FT/2
    a=sorted((yi-sgn*FLEX,yo+sgn*JFIT))
    through=cb(loc,0,30,a[0],a[1],M.Z_BOTTOM-JFIT,S.SEAM+JFIT)
    xo=wx(loc,yo);s=-sgn
    pocket=M.wedge_x([(xo-s*.01,H-LEDGE),(xo+s*(ENG+.3),H-LEDGE),(xo+s*(ENG+.3),-1),(xo-s*.01,-1)],-BIG,BIG) & cb(loc,0,30,-BIG,BIG,M.Z_BOTTOM-JFIT,S.SEAM+JFIT)
    # lead-in on the roof's top edge, hook side
    lead=M.wedge_x([(xo-s*.01,H+.01),(xo+s*(ENG+.1),H+.01),(xo-s*.01,H-ENG-.1)],-BIG,BIG) & cb(loc,0,30,-BIG,BIG,M.Z_BOTTOM-JFIT,S.SEAM+JFIT)
    return (through+pocket+lead) & slab(Z_CAV-.01,H+.02)

def wire_way(loc):
    """Up from the battery cavity, through the roof, the foot, the case's bottom wall and its rail."""
    return cb(loc,-(M.IX0-S.X0)-2.9,40,WAY_Y[0],WAY_Y[1],M.Z_FLOOR_TOP,S.SEAM-WAY_TOP) & slab(Z_CAV-.01,BIG)

def rail_cut():
    """The base's long rail on the bottom side, from the button end to the end of the wire way: the plug turns here."""
    return M.box(M.IX0-P.EPS,M.IX0+2.9,M.IY0,WAY_Y[1],M.Z_FLOOR_TOP,M.Z_LCD_BACK+1)

def channel():
    y=M.IY0  # as BAT2-CHAN: floor to tongue top, CHAN_D into the button-end wall, from the bottom side to the plug slot
    return M.box(M.IX0,M.PICO_CX-A.B.SLOT_W/2+P.EPS,y-CHAN_D,y+P.EPS,M.Z_FLOOR_TOP,S.SEAM+S.LAP+P.TOOL_EXT)

def build():
    global LEN
    b0,_=WP.base()
    LEN=S.Y1-S.Y0
    loc,lid_top=_loc()
    l0=L9.lid()
    fingers=[finger(loc,y,s) for y,s in zip(FINGER_Y,(-1,1))]
    mid=loc*(b0-rail_cut()-channel())
    mid+=foot(loc)
    for y,s in zip(FINGER_Y,(-1,1)):mid-=finger_slits(loc,y,s)
    for f in fingers:mid+=f
    mid+=boss(loc)
    mid-=wire_way(loc)
    st=stand_body()-back_wall_gap()-bump_grooves()-boss(loc,JFIT)-wire_way(loc)
    for y,s in zip(FINGER_Y,(-1,1)):st-=finger_hole(loc,y,s)
    d=door()
    bat=Pos(0,DEPTH/2,Z_BAT+BAT_T/2)*Box(BAT_L,BAT_W,BAT_T)
    return dict(loc=loc,b0=b0,l0=l0,mid=mid.clean(),stand=st.clean(),door=d.clean(),bat=bat,fingers=fingers,lid=loc*l0,hw=loc*(M.hat()+M.pico()))

def main():
    STL.mkdir(parents=True,exist_ok=True)
    r=build();loc=r['loc'];mid,st,d,bat,lid=r['mid'],r['stand'],r['door'],r['bat'],r['lid']
    inv=loc.inverse()
    def vol(s):return sum(v.volume for v in s.solids())
    up=(0,math.sin(math.radians(TILT)),math.cos(math.radians(TILT)))
    lift=lambda s,k:Pos(up[0]*k,up[1]*k,up[2]*k)*s
    # battery at its largest, anywhere it can slide to
    bat_all=M.box(CX0+.05,CX1-.05,CY0+.05,CY1-.05,Z_BAT,Z_BAT+BAT_T)
    mid_local=inv*mid
    above_seam=M.box(-BIG,BIG,-BIG,BIG,S.SEAM+.01,BIG)
    usb=loc*M.box(M.PICO_CX-M.USB_HALF_W,M.PICO_CX+M.USB_HALF_W,S.Y1-4,S.Y1+20,M.USB_Z0,M.USB_Z1)
    plug=(4.15,4.12,3.11)  # PLUG-1
    way=wire_way(loc)
    hooks_hold=all(J.overlap(lift(f,.3),st)>1e-3 for f in r['fingers'])
    checks=dict(
        middle_valid_single_solid=mid.is_valid and len(mid.solids())==1,
        stand_valid_single_solid=st.is_valid and len(st.solids())==1,
        door_valid_single_solid=d.is_valid and len(d.solids())==1,
        middle_clear_of_stand=J.overlap(mid,st)<1e-4,
        lid_clear_of_stand=J.overlap(lid,st)<1e-4,
        door_clear_of_stand=J.overlap(d,st)<1e-4,
        battery_fits_with_room=J.overlap(bat_all,st)<1e-5 and J.overlap(bat_all,d)<1e-5 and J.overlap(bat_all,mid)<1e-5,
        battery_room_each_side=min(-CX0-BAT_L/2,CY1-DEPTH/2-BAT_W/2)>=ROOM-1e-9,
        boards_clear_of_middle=J.overlap(mid,r['hw'])<1e-5,
        middle_same_as_wedgie_plus_above_seam=abs(vol(mid_local & above_seam)-vol(r['b0'] & above_seam)+vol((rail_cut()+channel()) & r['b0'] & above_seam))<1e-3,
        lid_base_contact_as_before=J.overlap(mid,lid)<=J.overlap(loc*r['b0'],lid)+1e-4,
        hooks_hold_when_pulled_up=hooks_hold,
        middle_lifts_out_when_fingers_bent=J.overlap(lift(mid-Compound(children=r['fingers']),3.0),st)<1e-4,
        door_slides_out_the_back=all(J.overlap(Pos(0,k,0)*(d-M.box(-BIG,BIG,-BIG,BIG,DOOR_T,BIG)),st)<1e-4 for k in (5,15,30,44)),
        door_cannot_drop=J.overlap(Pos(0,0,-.5)*d,st)>1.0,
        usb_port_clear=J.overlap(usb,st)<1e-6,
        reset_boot_above_stand=min((loc*Pos(x,y,M.Z_BOTTOM)).position.Z for x,y in (A.RESET,A.BOOT))>H+5,
        wire_way_open=J.overlap(way,st)<1e-5 and J.overlap(way,mid)<1e-5,
        wire_way_fits_plug=(WAY_Y[1]-WAY_Y[0])>=plug[0]+2 and (S.SEAM-WAY_TOP-M.Z_FLOOR_TOP)>=plug[1]+1,
        wire_way_reaches_battery=J.overlap(way,M.box(CX0,CX1,CY0,CY1,Z_CAV-.02,Z_CAV+.5))>1.0,
        finger_tip_clear_of_battery=min(f.bounding_box().min.Z for f in r['fingers'])>=Z_BAT+BAT_T+.3,
        stand_roof_flat_for_printing=abs(st.bounding_box().max.Z-H)<1e-6,
        stand_as_long_as_case=abs(st.bounding_box().size.X-lid.bounding_box().size.X)<1e-6,
        case_over_the_stand=FRONT>0 and (loc*Pos(S.X0,0,M.Z_BOTTOM)).position.Y<DEPTH-5)
    J.export(V.origin(mid_local),STL/'aw2000-middle.stl')
    J.export(V.origin(Rot(180,0,0)*st),STL/'aw2000-stand.stl')
    J.export(V.origin(Rot(180,0,0)*d),STL/'aw2000-door.stl')
    J.export(V.origin(Box(BAT_L,BAT_W,BAT_T)),STL/'aw2000-battery-block.stl')
    allb=(st+lid).bounding_box()
    report=dict(checks=checks,passed=all(checks.values()),
        overall_mm=[round(v,2) for v in (allb.size.X,allb.size.Y,allb.size.Z)],stand_mm=[round(LEN,2),DEPTH,round(H,2)],
        cavity_mm=[round(CX1-CX0,2),round(CY1-CY0,2),round(Z_CAV-Z_BAT,2)],
        sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(STL.glob('*.stl'))})
    print(json.dumps(report,indent=2))
    if not report['passed']:raise SystemExit('Validation failed')

if __name__=='__main__':main()
