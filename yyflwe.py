from estimator import *
from estimator.lwe_parameters import LWEParameters
from estimator.nd import stddevf, Binary, CenteredBinomial, DiscreteGaussian, SparseTernary, UniformMod, Ternary, TUniform

yyfLWE = LWEParameters(
    n=512,
    q=257,
    Xs=CenteredBinomial(1),
    Xe=CenteredBinomial(1),
    m=128
)
LWE.estimate(yyfLWE)