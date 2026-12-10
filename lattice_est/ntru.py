from .reduction import *
from .util import *


def ntru_lattice(n ,q ,d = None):
    if d == None:
        d = n
    gso = [q]*n + [1]*d
    log_gso = [log(i , 2) for i in gso]
    return log_gso
def primal_cost_proba(n , q ,sigma, d ,beta_start):
    '''
    estimate with the method in [AC:DDGR20]
    param LWE_param: LWE_param to attack
    param d: the number of LWE Instance_Num  used in the attack
    return beta
    '''
    log_gso = ntru_lattice(n , q , d - n)
    expect_beta = 0
    remain_prob = 1
    beta = beta_start
    while 1:
        log_gso= Reduction.bkz_simulator(log_gso , beta , max_loops=1)
        target_len = log_gso[-beta]
        p = chi_squared(beta , 2**(2*target_len) , sigma)
        expect_beta += p * remain_prob * beta
        remain_prob *= 1 - p
        beta += 1
        if remain_prob < 0.001:
            break

    return expect_beta
def compute_m(beta , n ,q , sigma):
    # Find the smallest d ∈ [n,m] s.t. a*d^2 + b*d + c >= 0
    delta = compute_delta(beta)
    m_max = n
    n = n
    
    q = q
    a = -log(delta)
    b = log(delta) * 2*(beta - n) + log(q) - log(sqrt(beta) *sigma)
    c = log(sigma) +(2*beta -n)*n*log(delta) - n * log(sqrt(beta) * sigma)

    if c > 0:
        return 0
    # solve for ad^2 + bd + c == 0
    disc = b * b - 4 * a * c  # the discriminant
    if disc < 0:
        return None

    # compute the two solutions
    d1 = (-b + sqrt(disc)) / (2 * a)
    d2 = (-b - sqrt(disc)) / (2 * a)

    assert a < 0
    res = ceil(d1)
    if res > d2 or res > m_max:
        return None
    if res < 0:
        return None
    assert a * res**2 + b * res + c >= 0
    
    # otherwise, n must be larger than d2 (since an^2+bn+c<0) so no solution
    return res

def ntru_cost_gsa(n , q , sigma , reduction_model = Reduction()):
    beta_min = 45
    beta_max = 2*n
    tempm = None
    while beta_max - beta_min > 1:
        beta_tmp = (beta_min + beta_max) // 2

        m = compute_m(beta_tmp , n , q , sigma)
        if m == None:
            beta_min = beta_tmp
        else:
            beta_max = beta_tmp
            tempm = m
    beta = beta_max
    d = tempm + n + 1
    cost = reduction_model.pro_bkz_gsa(d , beta)
    return beta , cost , d

def ntru_core_svp(n , q , sigma ,quantum = 0):
    '''
    estimate primal attack's cost.
    '''
    
    reduction_model = Reduction(model = 'CORE_SVP' ,quantum=quantum)
    return ntru_cost_gsa(n , q , sigma , reduction_model=reduction_model)

def ntru_ram(n , q,sigma  ,ram_mod = 'AGPS'):
    reduction_model = Reduction(model = 'RAM' , ram_mod =ram_mod , quantum=0)
    beta1 , _ , d_ave = ntru_cost_gsa(n ,q ,sigma , reduction_model)
    print('gsa:beta:',beta1 ,'d:', d_ave)
    d_range = 30
    beta_r = 50
    d_max = n + n + 1
    beta_res = None
    cost_res = None
    d_res = None

    for d in range(d_ave - d_range , min(d_ave+ d_range , d_max)):
        beta = primal_cost_proba(n,q,sigma , d ,max(45, beta1 - beta_r))
        cost = reduction_model.pro_bkz_gsa(d , beta)
        if cost_res == None:
            d_res = d
            cost_res = cost
            beta_res = beta
        elif cost < cost_res:
            cost_res = cost
            beta_res = beta
            d_res = d
    
    quantum_cost = Reduction(model = 'RAM' , ram_mod =ram_mod , quantum=1).pro_bkz_gsa(d_res , beta_res)
    return beta_res , cost_res , quantum_cost ,d - n