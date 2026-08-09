from ash import *
from openmm.app import PDBFile
import sys
import os

# ============================================================
# COMMAND LINE
# ============================================================

if len(sys.argv) != 3:
    print("Usage: python run_qmmm_md.py structure.pdb system.xml")
    sys.exit(1)

pdb = sys.argv[1]
xml = sys.argv[2]

print("=" * 70)
print("QM/MM MD")
print("PDB :", pdb)
print("XML :", xml)
print("Working directory:", os.getcwd())
print("=" * 70)

# ============================================================
# LOAD STRUCTURE
# ============================================================

frag = Fragment(pdbfile=pdb)

# ============================================================
# AUTOMATIC QM REGION
#
# HIS107
# HIS109
# GLU113
# HIS152
# MN397
# GLX398
#
# This avoids hardcoding indices between different systems.
# ============================================================

top = PDBFile(pdb).topology

qm_atoms = []
mn_atoms = []

histidine_names = {"HIS", "HID", "HIE", "HIP"}

for atom in top.atoms():

    resname = atom.residue.name
    resid = int(atom.residue.id)
    idx = atom.index

    # HIS107
    if resid == 107 and resname in histidine_names:
        qm_atoms.append(idx)

    # HIS109
    elif resid == 109 and resname in histidine_names:
        qm_atoms.append(idx)

    # GLU113
    elif resid == 113 and resname == "GLU":
        qm_atoms.append(idx)

    # HIS152
    elif resid == 152 and resname in histidine_names:
        qm_atoms.append(idx)

    # Active-site manganese ONLY
    elif resid == 397 and resname == "MN":
        qm_atoms.append(idx)
        mn_atoms.append(idx)

    # GLX398
    elif resid == 398 and resname == "GLX":
        qm_atoms.append(idx)

qm_atoms = sorted(qm_atoms)

print("\nQM atoms:", len(qm_atoms))
print(qm_atoms)

print("\nActive-site Mn:", mn_atoms)

# ============================================================
# SAFETY CHECKS
# ============================================================

if len(mn_atoms) != 1:
    raise RuntimeError(
        f"Expected exactly ONE Mn in residue 397, found {mn_atoms}"
    )

mn_index = mn_atoms[0]

# Explicitly make sure we are NOT selecting Mn396
for atom in top.atoms():
    if atom.residue.name == "MN" and int(atom.residue.id) == 396:
        if atom.index in qm_atoms:
            raise RuntimeError("ERROR: Mn396 accidentally entered QM region")

print("Mn397 selected correctly:", mn_index)

# ============================================================
# OPENMM
# ============================================================

mm = OpenMMTheory(
    xmlsystemfile=xml,
    pdbfile=pdb,
    periodic=True,
    platform="OpenCL",
    numcores=16
)

# ============================================================
# xTB
# ============================================================

qm = xTBTheory(
    xtbmethod="GFN2-xTB",
    runmode="inputfile",
    numcores=16
)

# ============================================================
# QM/MM
# ============================================================

qmmm = QMMMTheory(
    qm_theory=qm,
    mm_theory=mm,
    fragment=frag,
    qmatoms=qm_atoms,

    embedding="elstat",

    # Whole amino-acid residues -> peptide N-C boundaries
    unusualboundary=True,

    # Prevent Mn coordination contacts from becoming
    # artificial covalent link-atom boundaries.
    excludeboundaryatomlist=[mn_index],

    qm_charge=0,
    qm_mult=6,

    numcores=16
)

print("\nQM/MM object initialized.")
print("Beginning 25 ps QM/MM MD.")

# ============================================================
# QM/MM MD
#
# timestep = 0.0005 ps = 0.5 fs
# 25 ps = 50,000 steps
#
# trajectory every 100 steps:
# 100 * 0.5 fs = 50 fs = 0.05 ps
#
# checkpoint every 500 steps:
# 0.25 ps
# ============================================================

OpenMM_MD(
    fragment=frag,
    theory=qmmm,

    timestep=0.001,
    simulation_time=25.0,

    temperature=300,
    integrator="LangevinMiddleIntegrator",
    coupling_frequency=1,

    traj_frequency=100,
    trajfilename="qmmm_25ps",
    trajectory_file_option="DCD",

    charge=0,
    mult=6,

    restartfile_frequency=500,

    enforcePeriodicBox=True
)

print("\n==============================================")
print("25 ps QM/MM MD COMPLETED")
print("==============================================")
