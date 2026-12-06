"""Independent YADE verification: static 0.8 mm square aperture, one sphere at a time.
Run as yade -n -x -j 1 yade_aperture.py, from the desired output directory.
No claim of agreement with cylindrical-wire multi-particle model. No empirical calibration.
"""
from yade import utils
from yade.wrapper import *
import csv, json, math, sys
from pathlib import Path
out = Path.cwd() / 'yade_results'
out.mkdir(exist_ok=True)
PITCH = 1e-3; HOLE = 0.8e-3; HALF = HOLE/2; SPAN=2e-3; THICK=0.2e-3
G = 9.81; RHO = 2500.; YOUNG=2e6; HORIZON=0.12
rows=[]
for dmm in [0.4,0.65,0.9,1.2]:
    for factor in [0.1,0.05]:
        O.reset()
        mat=O.materials.append(FrictMat(young=YOUNG,poisson=0.25,frictionAngle=0.0,density=RHO))
        # Four boxes represent a flat square aperture in a surrounding slab. Boxes
        # touch at boundaries; the solid contact surface is not a cylindrical-wire mesh.
        l=(SPAN-HALF)/2; a=(SPAN+HALF)/2
        for s in [-1,1]:
            O.bodies.append(utils.box(center=(s*a,0,0),extents=(l,SPAN,THICK/2),fixed=True,material=mat))
            O.bodies.append(utils.box(center=(0,s*a,0),extents=(HALF,l,THICK/2),fixed=True,material=mat))
        pid=O.bodies.append(utils.sphere(center=(0,0,0.003),radius=dmm*0.0005,material=mat))
        O.engines=[ForceResetter(),InsertionSortCollider([Bo1_Sphere_Aabb(),Bo1_Box_Aabb()]),
            InteractionLoop([Ig2_Sphere_Sphere_ScGeom(),Ig2_Box_Sphere_ScGeom()],
              [Ip2_FrictMat_FrictMat_FrictPhys()],[Law2_ScGeom_FrictPhys_CundallStrack()]),
            NewtonIntegrator(gravity=(0,0,-G),damping=0.2)]
        dt=float(utils.PWaveTimeStep())*factor; O.dt=dt
        if not math.isfinite(dt) or dt<=0: raise RuntimeError('Invalid YADE timestep')
        nsteps=int(math.ceil(HORIZON/dt)); done=0; first=None; max_over=0.; max_xy=0.
        initial_mass=float(O.bodies[pid].state.mass)
        while done<nsteps:
            n=min(20,nsteps-done); O.run(n,True); done+=n
            p=O.bodies[pid].state.pos
            max_xy=max(max_xy,math.hypot(float(p[0]),float(p[1])))
            if not all(math.isfinite(float(x)) for x in p):raise RuntimeError('nonfinite position')
            for it in O.interactions:
                if it.isReal and pid in (it.id1,it.id2):
                    max_over=max(max_over,float(it.geom.penetrationDepth)/(dmm*0.0005))
            if p[2] < -0.0012:
                first=float(O.time);break
        expected=dmm<HOLE*1000; observed=first is not None
        # Centered case only: if lateral drift permits escape around the finite slab,
        # it invalidates this geometry test. Overlap is sampled, not a full bound.
        ok=(expected==observed and max_xy<SPAN-0.0007 and max_over<0.05
             and abs(float(O.bodies[pid].state.mass)-initial_mass)<1e-17)
        rows.append(dict(diameter_mm=dmm,timestep_factor=factor,dt_s=dt,
                         expected_pass=expected,observed_pass=observed,first_pass_s=first,
                         final_z_m=float(O.bodies[pid].state.pos[2]),sampled_max_relative_overlap=max_over,
                         sampled_max_lateral_drift_m=max_xy,pass_check=ok))
        print(rows[-1],flush=True)
with (out/'aperture_results.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
qa=dict(scope='independent YADE static square aperture implementation verification only',
        completed_cases=len(rows),passed=sum(x['pass_check'] for x in rows),
        all_checks_pass=(len(rows)==8 and all(x['pass_check'] for x in rows)),
        geometry='four rectangular boxes around single square aperture; not identical to local cylindrical wires',
        overlap_note='sampled at 20-step intervals; no full-trajectory guarantee',parameters=dict(aperture_m=HOLE,young_pa=YOUNG,density_kg_m3=RHO,gravity_m_s2=G,horizon_s=HORIZON))
(out/'qa.json').write_text(json.dumps(qa,indent=2)+'\n')
print('YADE_QA',qa,flush=True)
if not qa['all_checks_pass']:sys.exit(2)
