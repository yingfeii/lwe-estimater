from .lwe import LWEParameters
from .primal import primal_core_svp , primal_ram , primal_cost_gsa
from .reduction import *
from Crypto.Util.number import *
from .nd import *

def dis_play(cost):
    return str(round(cost * 10) / 10)

def _estimate(LWE_param):
    b_pcs , c_pcs , d_pcs = primal_core_svp(LWE_param , quantum=0)
    b_pram , c_pram ,c_pram1= primal_ram(LWE_param)
    log = 'Hardness\n'
    log += 'Core-SVP model:\n'
    log += 'Security(bit): ' + dis_play(c_pcs) + '\n'
    log += 'BlockSize(beta): ' + str(b_pcs) + '\n'
    log += 'RAM model(Classical):\n'
    log += 'Security(bit): ' + dis_play(c_pram) + '\n'
    log += 'BlockSize(beta): ' + dis_play(b_pram) + '\n'
    log += 'RAM model(Quantum):\n'
    log += 'Security(bit): ' + dis_play(c_pram1) + '\n'
    log += 'BlockSize(beta): ' + dis_play(b_pram) + '\n'

    return log





def judge(s , e , s_type , e_type):
    Xs = get_dis(s , s_type)
    Xe = get_dis(e , e_type)
    if Xs.stddev < Xe.stddev:
        return s+1 , e
    else:
        return s , e+1
    

def log_rec(LWE_param):
    log = 'Recommended parameters: \n'
    log += 'n = ' + str(LWE_param.n)
    log += '; q = ' + str(LWE_param.q)
    log += '; m = ' + str(LWE_param.m_max)
    log += '; Xs = ' + str(LWE_param.Xs)
    log += '; Xe = ' + str(LWE_param.Xe)
    log += '\n'
    log += _estimate(LWE_param)
    return log
    

def recommand(LWE_param , type , s_type , e_type, secure_tar):
    n = LWE_param.n
    q = choose_q(n , 1024)
    if LWE_param.m_max == None:
        m_max = n
    else:
        m_max = LWE_param.m_max
    s_sig = 1
    e_sig = 1
    
    while 1:
        s_sig , e_sig = judge(s_sig , e_sig , s_type , e_type)
        temp_param = LWEParameters(n , q , get_dis(s_sig , s_type) , get_dis(e_sig , e_type))
        b_pram , c_pram ,_ = primal_ram(temp_param , quantum = 0)
        print(s_sig , e_sig , c_pram)
        if c_pram > secure_tar:
            return log_rec(temp_param)

    
