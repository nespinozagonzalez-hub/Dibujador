import sys,time
from sets import *; from reparto import reparto
s=nueva(960,540,8); R=reparto(); q=sys.argv[1]
if q=='sala':
    S=Sala(0); 
    for k,(x,y,g) in enumerate(S.puestos[:10]): Muneco(R[f'c{k%8}'],sentado(g,x,y,cabeza=(.2*(-1)**k,0,0)))
    Muneco(R['profe'],pose(x=-.2,y=2.5,giro=0))
    camara((2.6,2.9,1.9),(-.6,-.8,.75),24)
if q=='sala2':
    S=Sala(0); S.escribe(["Fuerza por la disciplina"],1)
    for k,(x,y,g) in enumerate(S.puestos[:10]): Muneco(R[f'c{k%8}'],sentado(g,x,y))
    Muneco(R['profe'],pose(x=-.2,y=2.5,giro=0,boca='habla')); camara((1.2,-3.2,1.75),(-.2,2.6,1.15),30)
if q=='oscuro':
    cuarto_oscuro(); luz_roja(); 
    for k in range(3): on=bandeja(T(-.35+k*.8,.92,.92))
    Muneco(R['nora'],pose(x=.35,y=.15,giro=2.6,cabeza=(0,.35,0)));camara((-1.5,-1.5,1.75),(.2,.8,1.25),30)
if q=='pasillo' or q=='pasillo2':
    pasillo(q=='pasillo2'); Muneco(R['c3_ola'],camina(pose(y=-2,x=-.4),.1)); Muneco(R['c2_ola'],camina(pose(y=-2.4,x=.5,giro=PI),.3)); camara((.2,-5.4,1.3),(0,0,1.15),30)
if q=='reunion':
    sala_reunion(); telon(T(0,5.2,2.05)); tv=televisor(); [setattr(o,"location",o.location+Vector((0,4,.12))) for o in bpy.data.objects if o.name.split(".")[0] in ("tv","vidrio","pantalla")]; luz("AREA",(0,3.5,1.4),(0,-2,.9),"#BFE4F2",420,.6); 
    camara((0,-5.6,2.2),(0,3,1.2),32)
    ms=[Muneco(R[f'c{k}_ola'],sentado(PI)).o for k in range(8)]
    for o in ms:o.location.z=-20
    st=[((i-5)*.72+.2*(j%2),2.0-j*1.05,0,0,1) for j in range(7) for i in range(11)]; multitud(ms,st)
    mundo("#7FA6B8",.22)
t=time.time(); render(f'/tmp/s_{q}.png'); print(q,round(time.time()-t,1))
