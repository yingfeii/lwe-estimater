from .reduction import *
from .util import *
from math import exp , erf , inf

def sis_core_svp(n , m, q , v , norm_type):
    reduction_model = Reduction("CORE_SVP")
    logvol = n * log(q) / m
    if norm_type == "2_norm":
        d = min(int(round((2*n*log(q,2))/log(v,2))), m)
        logvol = n * log(q) / d
        for beta in range(40 , d):
            delta = (1 / (2 * (beta - 1))) * log(beta / (2 * pi * e) * (pi * beta) ** (1 / beta))
            if (d-1)*delta+ logvol < log(v):
                print('beta' , beta)
                return beta , reduction_model.pro_bkz_gsa(d , beta)
    elif norm_type == "inf_norm":
        print(n , m,q, v)
        mincost = inf
        minbeta = 0
        for beta in range(45 , m):
            delta = (1 / (2 * (beta - 1))) * log(beta / (2 * pi * e) * (pi * beta) ** (1 / beta))
            svplen = exp(m*delta+ logvol)
            sigma = svplen / m**0.5
            p_middle = erf(v / (sigma * sqrt(2.)))
            log2_eps = m * log(p_middle, 2)
            log2_R = max(0, - log2_eps - beta*log(sqrt(4./3))/log(2))
            cost = log2_R + reduction_model.pro_bkz_gsa(m , beta)
            if cost < mincost:
                mincost = cost
                minbeta = beta
        return minbeta , mincost
def sis_lattice(n,m,q):
    gso = [q]*n + [1]*(m-n)
    log_gso = [log(i , 2) for i in gso]
    return log_gso

def sis_ram(n,m,q,v,norm_type):
    log_gso = sis_lattice(n,m,q)
    beta0 = sis_core_svp(n,m,q,v,norm_type)[0]
    mincost = (inf,inf)
    minbeta = 0
    for beta in range(beta0+30, beta0-30 , -1):
        
        l = Reduction.bkz_simulator(log_gso , beta)
        targetlen = 2**l[0]
        print(targetlen , v , targetlen < v)
        if norm_type == "2_norm":
            if targetlen > v:
                classical_cost = Reduction(model = 'RAM' ,quantum=0).pro_bkz_gsa(m , beta+1)
                quantum_cost = Reduction(model = 'RAM' ,quantum=1).pro_bkz_gsa(m , beta+1)
                return beta , classical_cost , quantum_cost
        elif norm_type == "inf_norm":
            if abs(targetlen - q) < 1:
                continue
            # to do: use zgsa
            sigma = targetlen / m
            p_middle = erf(v / (sigma * sqrt(2.)))
            log2_eps = m * log(p_middle, 2)
            log2_R = max(0, - log2_eps - beta*log(sqrt(4./3))/log(2))
            classical_cost = log2_R + Reduction(model = 'RAM' ,quantum=0).pro_bkz_gsa(m , beta)
            quantum_cost = log2_R + Reduction(model = 'RAM' ,quantum=1).pro_bkz_gsa(m , beta)
            if classical_cost < mincost[0]:
                mincost = (classical_cost , quantum_cost)
                minbeta = beta
    return minbeta , mincost[0] , mincost[1]

