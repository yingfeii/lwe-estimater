from math import log , lgamma , sqrt , pi , e
from Crypto.Util.number import GCD , isPrime
from scipy.stats import chi2
from .nd import *
def logGH(d):
    '''
    return log_2(Gaussian_Heristic(L_d)/Vol(L))
    '''
    return (lgamma(d / 2.0 + 1) * (1.0 / d) - log(sqrt(pi))) / log(2.0)

def compute_clist(rk , upperbound = 5000):
    '''
    compute list c in the class Reduction
    '''
    return [rk[-i] - sum(rk[-i:]) / i for i in range(1, 46)] + [logGH(beta) for beta in range(46, upperbound)]
def float_lcm(a , b):
    '''
    find a number x 
    '''
    a = round(a * 10)
    b = round(b * 10)
    res = (a * b // GCD(a , b)) / 10
    return res
def compute_delta(beta):
    return (beta / (2 * pi * e) * (pi * beta) ** (1 / beta)) ** (1 / (2 * (beta - 1)))
def chi_squared(beta , r , sigma):
    '''
    compute the probability that the length of the vector for 
    each component following the gaussian distribution is less
    than r
    param sigma: standard deviation
    return the probability
    '''
    r /= sigma**2
    return chi2.cdf(r , df = beta)

def choose_q(n , low = None):
    i = 1
    if low == None:
        low = 0
    while 1:
        if i*2*n +1 < low:
            i+=1
            continue
        if isPrime(i*2*n+1):
            return i*2*n+1
        i+=1

def get_dis(sig , type , n = None):
    if type == 'CenteredBinomial':
        return CenteredBinomial(sig)
    elif type == 'Uniform':
        return UniformMod(sig)
    elif type == 'DiscreteGaussian':
        return NoiseDistribution(sig)
    elif type == 'Ternary':
        if n != None:
            return Ternary(sig,n)
        else:
            return None
        
def convert_dis(dis):
    if dis == "Binomial":
        return "CenteredBinomial"
    elif dis == "Gaussian":
        return "DiscreteGaussian"
    elif dis == "Ternary":
        return "Ternary"
    elif dis == "Uniform":
        return "Uniform"
def judge(Xs , Xe , flag):
    if flag == 0:
        
        if Xs.stddev < Xe.stddev:
            error = Xs.next()
            if error == -1:
                return judge(Xs , Xe , 2)
        else:
            error = Xe.next()
            if error == -1:
                return judge(Xs , Xe , 1)
    elif flag == 1:
        error = Xs.next()
    elif flag == 2:
        error = Xe.next()
    if error == -1:
        return -1
    return 1