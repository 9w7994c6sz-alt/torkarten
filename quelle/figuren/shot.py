import bpy,numpy as np,pickle,sys,math
from mathutils import Vector
def add(name,v,f,mat):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(x) for x in v],[],[tuple(int(i) for i in x) for x in f]);me.update()
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);me.materials.append(mat);return o
def mat(name,col,metal,rough,coat=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough;b.inputs['Coat Weight'].default_value=coat;return m
def area(loc,to,size,e,col=(1,1,1),sy=None):
    l=bpy.data.lights.new('a','AREA');l.energy=e;l.color=col;l.size=size
    if sy: l.shape='RECTANGLE';l.size_y=sy
    o=bpy.data.objects.new('a',l);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
def setup(w,h,spp,transparent=True):
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=spp;S.cycles.use_denoising=True;S.cycles.device='CPU';S.render.resolution_x=w;S.render.resolution_y=h;S.render.film_transparent=transparent;S.view_settings.view_transform='AgX' if not transparent else 'Standard'
    W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True;return S
if __name__=='__main__':
    k,out,spp,H=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
    S=setup(H,H,spp);S.world.node_tree.nodes['Background'].inputs[0].default_value=(.05,.05,.05,1)
    M=pickle.load(open(k+'.pkl','rb'));m=dict(skin=mat('sk',(.52,.52,.52),1,.42),shirt=mat('sh',(.8,.8,.8),1,.31),shorts=mat('so',(.42,.42,.42),1,.38),sock=mat('sc',(.75,.75,.75),1,.3),boot=mat('bo',(.35,.35,.35),1,.18),hair=mat('ha',(.25,.25,.25),1,.42),hand=mat('hd',(.52,.52,.52),1,.42),ball=mat('ba',(.9,.9,.9),1,.3),pent=mat('pe',(.10,.10,.10),1,.3))
    P=[]
    for a,b in M.items(): add(a,b[0],b[1],m[a]);P.append(b[0])
    P=np.vstack(P);lo,hi=P.min(0),P.max(0);c=(lo+hi)/2;sz=max(hi[0]-lo[0],hi[2]-lo[2])*1.04
    area(c+np.array([-2.2,-1.8,2.2]),c,1.9,150);area(c+np.array([2.6,-.6,.8]),c,.8,135,sy=2.6);area(c+np.array([-2.4,1.4,.2]),c,.7,190,sy=2.6);area(c+np.array([.3,1.2,2.8]),c,1.6,130);area(c+np.array([.5,-3,-1.2]),c,1.8,22)
    cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);bpy.context.collection.objects.link(co);S.camera=co;cam.lens=85;cam.sensor_width=36
    D=sz*85/36*1.0;co.location=c+np.array([0,-D-.3,-.12*sz]);co.rotation_euler=(Vector(c)-co.location).to_track_quat('-Z','Y').to_euler()
    S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';S.render.filepath=out;bpy.ops.render.render(write_still=True)
