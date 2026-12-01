def func_to_parallelize(q):
    import os ; import sys
    sys.path.append('...') # add the library via environmental variable
    from pyqula import geometry
    from pyqula import heterostructures
    import numpy as np
    from pyqula.transporttk import smatrix

    en = np.linspace(-4.5, 4.5, 51) #np.linspace(4, -2.3, 31) #range of chemical potentials
    nb = 51#21 #number of magnetic fields points

    G = np.zeros((np.size(en), nb)) #mu x Bz

    #n = 1 #size of the supercell
    g = geometry.triangular_ribbon(16) # generate a triangular lattice
    g = g.get_supercell(6) # make a supercell 

    #Parameters:
    J = 1
    W = 0.2
    def spin_spiral(r):
        return [J*np.sin(2*np.pi*(r[0]-g.r[0][0])*q[0]/(np.sqrt(3)) + 2*np.pi*(r[1]-g.r[0][1])*q[0] -
                        2*np.pi*(r[0]-g.r[0][0])*q[1]/(np.sqrt(3)) + 2*np.pi*(r[1]-g.r[0][1])*q[1]),
                J*np.cos(2*np.pi*(r[0]-g.r[0][0])*q[0]/(np.sqrt(3)) + 2*np.pi*(r[1]-g.r[0][1])*q[0] -
                        2*np.pi*(r[0]-g.r[0][0])*q[1]/(np.sqrt(3)) + 2*np.pi*(r[1]-g.r[0][1])*q[1]), 0] 

    for m in range(0, nb):
        #Hamiltonian
        h = g.get_hamiltonian() # generate Hamiltonian
        h.add_peierls(0.023*m) #External magnetic field
        #Conductance
        hr = h.copy() # right lead
        hl = h.copy() # left lead
        h.add_exchange(spin_spiral) #SSM ONLY IN THE CHANNEL
        h.add_onsite(lambda r: W*(np.random.random()-0.5))
        ht = heterostructures.build(hr, hl, central=[h]) # create the scattering region
        delta = 1e-3
        ht.delta = delta # accurate analytic continuation

        smatrix.delta_smatrix = delta # value of analytic continuation

        for i in range(np.size(en)):
            G[i, m] = ht.didv(energy = en[i])
    return G


import os ; import sys
sys.path.append('/scratch/work/nigmatf1/app/pyqula/src') # add the library via environmental variable
from pyqula import parallelslurm
import numpy as np
np.set_printoptions(threshold=np.inf)

qx = np.linspace(0, 0.5, 100)
qy = np.linspace(0, 0.5, 100)
# Create meshgrid
QX, QY = np.meshgrid(qx, qy)

# Stack into a (1600, 2) array of [qx, qy] pairs
qvecs = np.stack([QX.ravel(), QY.ravel()], axis=1)

gs = parallelslurm.pcall(func_to_parallelize, qvecs, time=6) # compute for all the inputs


