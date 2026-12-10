from functools import *
from .martin_est.lwe_dual import dual_hybrid
from .martin_est.conf import (red_cost_model as red_cost_model_default,
                   red_shape_model as red_shape_model_default)
from .martin_est.schemes import Kyber512
from .martin_est.reduction import RC , ADPS16 , Kyber
from .martin_est import lwe_parameters
from .martin_est.nd import *
def convert_distri(dis):
    distype = dis.type
    if distype == "DiscreteGaussian":
        return NoiseDistribution.DiscreteGaussian(dis.stddev)
    elif distype == 'CenteredBinomial':
        return NoiseDistribution.CenteredBinomial(int(dis.eta))
    elif distype == 'UniformMod':
        return NoiseDistribution.UniformMod(dis.bound)
    elif distype == "Ternary":
        return NoiseDistribution.SparseTernary(dis.n , dis.hw)
def convert_LWE(LWE_param):
    return lwe_parameters.LWEParameters(
        n = LWE_param.n,
        q = LWE_param.q,
        Xs = convert_distri(LWE_param.Xs),
        Xe = convert_distri(LWE_param.Xe),
        m = LWE_param.m_max
    )

def dual_coresvp(LWE_param):
    param = convert_LWE(LWE_param)
    res = dual_hybrid(param,red_cost_model=ADPS16())
    return res["rop"]/log(2) , res["beta"], res["zeta"]

def dual_ram(LWE_param , quantum = "classical"):
    param = convert_LWE(LWE_param)
    res = dual_hybrid(param,red_cost_model=Kyber(nn = quantum))
    return res["rop"]/log(2) , res["beta"], res["zeta"]
