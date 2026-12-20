import cadquery as cq,math,json,sys
from pathlib import Path
out=Path(__file__).resolve().parent/'generated'
out.mkdir(exist_ok=True)
V=cq.Vector
# Finished insert pilot diameter, mm
BORE = 3.20
def box(x,y,z,w,d,h,r=0):
 a=cq.Workplane('XY').box(w,d,h,centered=(False,False,False))
 if r:a=a.edges('|Z').fillet(r)
 return a.val().translate((x,y,z))
def cyl(x,y,z,r,h):return cq.Solid.makeCylinder(r,h,V(x,y,z))
def tube(x,y,z,r,h,b):return cyl(x,y,z,r,h).cut(cyl(x,y,z-1,b,h+2))
def group(shapes):return cq.Compound.makeCompound(shapes)
def shell(z,h):
 return box(-8,-7,z,101,70,h,6)
corners=[(x,y) for x in (-4.2,89.2) for y in (-3.2,59.2)]
posts=[(x,y) for x in (3.5,61.5) for y in (3.5,52.5)]
cx,cy=21.5,30
mounts=[(cx+x,cy+y) for x in (-15,15) for y in (-15,15)]
# Pi PCB lower face z=0.03. Split above connector tops.
base=shell(-8,31).cut(box(-5.6,-4.6,-4.6,96.2,65.2,30,4))
lid=shell(23,12).cut(box(-5.6,-4.6,22,96.2,65.2,10.6,4))
for x,y in corners:
 base=base.fuse(cyl(x,y,-5,3.75,28)).cut(cyl(x,y,17.4,BORE/2,6)).cut(cq.Solid.makeCone(BORE/2,BORE/2+.27,.36,V(x,y,22.64)))
 lid=lid.fuse(cyl(x,y,23,3.75,11)).cut(cyl(x,y,22,1.25,15))
for x,y in posts:
 base=base.fuse(cyl(x,y,-5,2.9,5.03)).cut(cyl(x,y,-9,1.4,10)).cut(cyl(x,y,-9,2.62,3.6))
# Open-top access cuts for vertical insertion
for q in [(-10,4,10,12,48,16),(-10,16,-2.8,12,24,8),(-10,40,-1,12,11,9),(83,.35,-2.6,12,55.3,28),(4,-9,-2.1,56,12,27),(-10,18,-3.1,12,20,9)]:
 base=base.cut(box(*q))
for x in range(10,80,6):base=base.cut(box(x,60,2,3,5,15,1))
for x in range(12,76,6):base=base.cut(box(x,16,-9,3,23,6,1.3))
for x,y in mounts:lid=lid.cut(cyl(x,y,31,1.2,6))
# Combined service well, separate flex exit
lid=lid.cut(box(42,0,31,25,23,6,2))
lid=lid.cut(box(41.6,24.0,31,7,20,6,1.6))
for x in range(52,84,5):lid=lid.cut(box(x,28,31,2.5,23,6,1.2))
for x in range(71,84,5):lid=lid.cut(box(x,5,31,2.5,17,6,1.2))
base=base.clean();lid=lid.clean()
coupon=box(0,0,0,49,13,7,2)
for x,d in zip((6.5,18.5,30.5,42.5),(3.0,3.1,3.2,3.3)):
 coupon=coupon.cut(cyl(x,6.5,1.4,d/2,6)).cut(cq.Solid.makeCone(d/2,d/2+.27,.36,V(x,6.5,6.64)))
coupon=coupon.cut(cyl(0,0,-1,4,10))

coupon.exportStl(str(out/'Insert_test.stl'))
for name,a,col in [('Tray',base,''),('Cover',lid,'')]:
 if not a.isValid():print('INVALID',name)
 if name in ('Tray','Cover'):
  print(name,len(a.Solids()),round(a.Volume()))
  assert len(a.Solids())==1 and a.isValid()
  a.exportStep(str(out/(name+'.step')))
  (a.translate((8,7,8)) if name=='Tray' else a.rotate((0,28,0),(1,28,0),180).translate((8,7,35))).exportStl(str(out/(name+'.stl')),tolerance=.035,angularTolerance=.12)
