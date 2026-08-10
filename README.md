# OxDC-QMM- (Via NCSA HPC)
Oxalate Decarboxylase QM/MM Molecular Dynamics

Four 25 ps QM/MM trajectories were performed under:

pH 5.4, 0.15 M NaCl
pH 5.4, 0.30 M NaCl
pH 7.4, 0.15 M NaCl
pH 7.4, 0.30 M NaCl

QM region:
HIS107, HIS109, GLU113, HIS152, Mn2+, glyoxylate
73 QM atoms

QM method:
GFN2-xTB

MM:
OpenMM

Embedding:
Electrostatic (via ASH)

QM/MM timestep:
1 fs

Length:
25,000 steps = 25 ps per condition

Total:
100,000 QM/MM MD steps
100 ps aggregate QM/MM sampling

Each MD step included a GFN2-xTB gradient evaluation.
