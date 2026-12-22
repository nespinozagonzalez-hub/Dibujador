import sys,time
from nucleo import *; from muneco import *; from reparto import reparto
s=nueva(1280,720,int(sys.argv[1]) if len(sys.argv)>1 else 16)
R=reparto(); mundo("#9FB4C8",.45)
suelto(caja(12,8,.1,.02),arcilla("#8E8A82",propia=False),M=T(0,1,-.05)); suelto(caja(12,.1,5,.02),arcilla("#7E8790",propia=False,escala=.25),M=T(0,2.2,2.4))
t=time.time()
for i,(n,P) in enumerate([("nora",pose(giro=.2,boca_v=1)),("alumna",pose(boca="seria",cejas=(.3,.5))),("profe",pose(giro=-.15,mano_d=(.2,-.25,1.05),tipo_d="apunta",dir_d=(.2,-.3,1))),("c0",pose(boca="habla")),("c3_ola",saludo(pose(boca="seria"))),("guardia_ola",pose(boca="seria",cejas=(-.2,.4)))]):
    P["x"]=(i-2.5)*.62; Muneco(R[n],P)
print('modelar',time.time()-t)
luz("AREA",(-2.5,-3,3.4),(0,0,.9),"#FFE2B8",260,1.6); luz("AREA",(3,-2,1.8),(0,0,1),"#BFD6FF",60,2); luz("AREA",(1,2,3.2),(0,0,1.2),"#FFD9A0",90,1)
camara((0,-4.6,1.25),(0,0,.82),42,foco=4.6,f=4)
t=time.time(); render("/tmp/p1.png"); print('render',time.time()-t)
camara((-1.55,-1.7,1.42),(-1.25,0,1.33),50); render("/tmp/p2.png")
