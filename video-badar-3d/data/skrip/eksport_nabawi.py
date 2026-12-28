"""Eksport model masjid asal 622 M (projek video-masjid-nabawi-3d), pokok kurma dan pondok al-'Arish kepada npz.
python eksport_nabawi.py <folder blender projek Nabawi> <keluar.npz>"""
import sys, math
sys.path.insert(0, sys.argv[1])
import bpy, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
import geo, bahan
bahan.build()
import zaman, moden
from geo import MB, put, nm, Matrix
from zaman import T, RZ, RX, S3
from bahan import M
O={}
def kutip(nama, obs):
    V,L,S,MI,SM,mats=[],[],[],[],[],[]
    nv=nl=0
    for ob in obs:
        me=ob.data; n=len(me.vertices); a=np.empty(n*3,np.float32); me.vertices.foreach_get('co',a); a=a.reshape(-1,3)
        W=np.array(ob.matrix_world); a=a@W[:3,:3].T+W[:3,3]
        l=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',l)
        s=np.empty(len(me.polygons),np.int32); me.polygons.foreach_get('loop_start',s)
        mi=np.empty(len(me.polygons),np.int32); me.polygons.foreach_get('material_index',mi)
        sm=np.empty(len(me.polygons),bool); me.polygons.foreach_get('use_smooth',sm)
        idx=[]
        for m in me.materials:
            if m.name not in mats: mats.append(m.name)
            idx.append(mats.index(m.name))
        V.append(a); L.append(l+nv); S.append(s+nl); MI.append(np.array(idx)[mi]); SM.append(sm); nv+=n; nl+=len(l)
    O[nama+'_v'],O[nama+'_l'],O[nama+'_s'],O[nama+'_m'],O[nama+'_sm'],O[nama+'_mat']=np.vstack(V),np.concatenate(L),np.concatenate(S),np.concatenate(MI),np.concatenate(SM),np.array(mats)
    print(nama,'bucu',nv,'muka',sum(map(len,S)),mats)
zaman.masjid622(); geo.apply_time(14.95)
kutip('masjid',[o for o in bpy.context.scene.objects if o.matrix_world.translation.z>-200])
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
geo.PIECES.clear()
for i,(h,m) in enumerate(((8.5,'kurma'),(6.8,'kurma2'),(10.4,'kurma'),(5.2,'kurma2'))):
    ob=put(moden.kurma(i+1,h,m)); kutip(f'kurma{i}',[ob])
sm=[put(moden.semak(i)) for i in range(4)]
for i,o in enumerate(sm): kutip(f'semak{i}',[o])
bt=[put(moden.batuan(i)) for i in range(4)]
for i,o in enumerate(bt): kutip(f'batuan{i}',[o])
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
geo.PIECES.clear()
# pondok al-'Arish: tiang batang kurma, bumbung dan dinding pelepah (tafsiran)
zaman.serambi([-2.2,0.0,2.2],[-1.6,1.6],2.35,0,.01)
q=np.random.default_rng(5)
for k,(ox,oy,dg,L) in enumerate(((-3.3,2.6,0,6.6),(-3.2,-2.4,90,5.0),(3.2,2.6,-90,5.0))):      # tiga dinding pelepah; muka selatan terbuka
    F=geo.FR(ox,oy,dg)
    n=int(L/.34)
    for i in range(n):
        f=zaman.pelepah_mesh(2.55*q.uniform(.92,1.08),700+k*40+i)
        ob=put(f.mesh(nm('dinding'),[M['pelepah']]),F@T((.17+i*L/n,q.uniform(-.05,.05),.02))@RX(0)@Matrix.Rotation(math.radians(-90+q.uniform(-5,5)),4,'Y')@Matrix.Rotation(math.radians(90+q.uniform(-14,14)),4,'X'))
    for z in (.7,1.6):
        put(MB().beam((0,.06,z),(L,.06,z),.045,6).mesh(nm('palang'),[M['batang']]),F)
geo.apply_time(50)
kutip('arish',list(bpy.context.scene.objects))
np.savez(sys.argv[2],**O)
