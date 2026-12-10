from .reduction import Reduction
from .util import *
from math import exp , pi , ceil
def T_BKZ(LWE_param , reduction_model , beta , g):
    n = LWE_param.n
    m = LWE_param.m_max
    sigma = LWE_param.Xs.stddev
    x = LWE_param.Xe.stddev / sigma
    q = LWE_param.q
    d = n + m - g
    bkz_time = reduction_model.pro_bkz_gsa(d , beta)
    delta = compute_delta(beta)
    l = 1.1547 * delta**d *q**((m-g)/d)*x**(n/d) / q
    temp = (4 * pi**2 *l**2 * sigma**2)- log(2**(0.208*beta))
    if temp > 700:
        return None
    times = ceil(exp((4 * pi**2 *l**2 * sigma**2)- log(2**(0.208*beta))))
    print(times)
    return times * bkz_time
def T_enum(LWE_param , g):
    H = LWE_param.Xs.range
    return H**g

def binary_search_g(LWE_param , reduction_model , beta):
    g_min = 0
    g_max = LWE_param.n - 1
    while g_max - g_min > 1:
        g_temp = (g_max + g_min) // 2
        t_bkz = T_BKZ(LWE_param , reduction_model , beta , g_temp)
        if t_bkz == None or t_bkz >= T_enum(LWE_param , g_temp):
            g_min = g_temp
        else:
            g_max = g_temp
    
    return g_max


def dual_cost(LWE_param , model = 'CORE_SVP' , ram_mod = 'AGPS', quantum = 0):
    reduction_model = Reduction(model = model , ram_mod=ram_mod , quantum=quantum)
    n = LWE_param.n
    m = LWE_param.m_max
    beta_min = None
    g_min = None
    T_min = None
    for beta in range(100 , n):
        
        g_beta = binary_search_g(LWE_param , reduction_model , beta)
        g_cost = T_BKZ(LWE_param , reduction_model , beta , g_beta) + T_enum(LWE_param , g_beta)
        g = g_beta - 1
        while g > 0:
            t_bkz = T_BKZ(LWE_param , reduction_model , beta , g)
            t_enum = T_enum(LWE_param , g)
            if t_bkz == None or t_bkz > g_cost:
                break
            if (t_bkz + t_enum) < g_cost:
                g_beta = g
                g_cost = t_bkz + t_enum
            g -= 1
            
        if T_min == None or g_cost < T_min:
            beta_min = beta
            g_min = g_beta
            T_min = g_cost
    return log(T_min,2) , beta_min , g_min
