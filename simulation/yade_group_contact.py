"""Synthetic YADE four-sphere contact ablation at a static square aperture.
Not a vibrating-screen calibration. All dimensions and properties are synthetic.
Only the collider's avoidSelfInteractionMask changes between paired runs.
"""
from yade import utils
from yade.wrapper import *
from pathlib import Path
import csv,json,math,os
mode=os.environ['CONTACT_MODE']
factor=float(os.environ['DT_FACTOR'])
assert mode in ('on','off') and factor in (0.1,0.05)
out=Path('group_results');out.mkdir(exist_ok=True)
HALF=0.4e-3;SPAN=2e-3;THICK=0.2e-3;HORIZON=0.08
G=9.81;RHO=2500.;YOUNG=2e6;PLANE=-0.0012
O.reset()
mat=O.materials.append(FrictMat(young=YOUNG,poisson=0.25,frictionAngle=0.0,density=RHO))
l=(SPAN-HALF)/2;a=(SPAN+HALF)/2
for sign in [-1,1]:
    for c,e in [((sign*a,0,0),(l,SPAN,THICK/2)),((0,sign*a,0),(HALF,l,THICK/2))]:
        bid=O.bodies.append(utils.box(center=c,extents=e,fixed=True,material=mat))
        O.bodies[bid].groupMask=3
spec=[(0.9,0.0025),(0.4,0.00325),(0.65,0.003875),(1.2,0.0049)]
pids=[];rad={};m0={};first={};max_over={};max_xy={};start={}
for d,z in spec:
    r=d*0.0005
    pid=O.bodies.append(utils.sphere(center=(0,0,z),radius=r,material=mat))
    O.bodies[pid].groupMask=1
    pids.append(pid);rad[pid]=r;m0[pid]=float(O.bodies[pid].state.mass)
    first[pid]=None;max_over[pid]=0.;max_xy[pid]=0.;start[pid]=z
for i in range(len(pids)-1):
    assert start[pids[i+1]]-start[pids[i]]>rad[pids[i+1]]+rad[pids[i]]
O.engines=[ForceResetter(),
    InsertionSortCollider([Bo1_Sphere_Aabb(),Bo1_Box_Aabb()],avoidSelfInteractionMask=(1 if mode=='off' else 0)),
    InteractionLoop([Ig2_Sphere_Sphere_ScGeom(),Ig2_Box_Sphere_ScGeom()],
    [Ip2_FrictMat_FrictMat_FrictPhys()],[Law2_ScGeom_FrictPhys_CundallStrack()]),
    NewtonIntegrator(gravity=(0,0,-G),damping=0.2)]
O.dt=float(utils.PWaveTimeStep())*factor
assert math.isfinite(O.dt) and O.dt>0
nsteps=int(math.ceil(HORIZON/O.dt));done=0;pair_samples=0;plate_samples=0
while done<nsteps:
    n=min(200,nsteps-done);O.run(n,True);done+=n
    for pid in pids:
        p=O.bodies[pid].state.pos;v=O.bodies[pid].state.vel
        assert all(math.isfinite(float(x)) for x in tuple(p)+tuple(v))
        max_xy[pid]=max(max_xy[pid],abs(float(p[0])),abs(float(p[1])))
        if p[2]<PLANE and first[pid] is None:first[pid]=float(O.time)
    for it in O.interactions:
        if not it.isReal:continue
        one=it.id1 in rad;two=it.id2 in rad
        if one and two:pair_samples+=1
        elif one or two:plate_samples+=1
        for pid in (it.id1,it.id2):
            if pid in rad:max_over[pid]=max(max_over[pid],float(it.geom.penetrationDepth)/rad[pid])
rows=[]
for pid,(d,z) in zip(pids,spec):
    pos=O.bodies[pid].state.pos
    rows.append(dict(particle_id=pid,diameter_mm=d,initial_z_m=z,mass_kg=m0[pid],final_z_m=float(pos[2]),passed_sampled=first[pid] is not None,first_pass_sample_s=first[pid],final_below_plane=bool(pos[2]<PLANE),sampled_max_overlap_over_radius=max_over[pid],sampled_max_lateral_displacement_m=max_xy[pid],mass_unchanged=abs(float(O.bodies[pid].state.mass)-m0[pid])<1e-17))
checks=dict(four_particles=len(rows)==4,finite_duration=abs(float(O.time)-HORIZON)<=1.01*O.dt,
    no_sampled_edge_escape=all(max_xy[i]+rad[i]<SPAN for i in pids),
    overlap_below_5pct=max(max_over.values())<0.05,
    mass_accounting=all(r['mass_unchanged'] for r in rows),
    no_sampled_oversize_pass=all(not r['passed_sampled'] for r in rows if r['diameter_mm']>0.8),
    pair_contact_gate=(pair_samples>0 if mode=='on' else pair_samples==0),
    plate_contact_gate=plate_samples>0,
    ghost_geometry_gate=(mode=='on' or all(r['passed_sampled']==(r['diameter_mm']<0.8) for r in rows)))
qa=dict(scope='synthetic stacked-sphere static aperture mechanism check only',mode=mode,timestep_factor=factor,dt_s=float(O.dt),horizon_s=HORIZON,sample_every_steps=200,pair_contact_samples=pair_samples,plate_contact_samples=plate_samples,checks=checks,all_checks_pass=all(checks.values()),sampled_warning='Passage, displacement and overlap observed at 200-step intervals; not full-trajectory guarantees. No measured chemistry, no physical calibration.')
with (out/'particle_outcomes.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
(out/'qa.json').write_text(json.dumps(qa,indent=2)+'\n')
print(json.dumps(qa,indent=2),flush=True)
assert qa['all_checks_pass'],qa
