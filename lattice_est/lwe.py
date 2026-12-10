
from .nd import *

class LWEParameters:
    '''The parameters for a LWE Instance_Num .'''

    def __init__(self , n , q , Xs , Xe , m_max = None):
        '''
        n: int                    dimension 
        q: int                    modulus
        m_max:                    number of the LWE Instance_Num 
        Xs: NoiseDistribution     distribution of lwe secret
        Xe: NoiseDistribution     distribution of lwe error
        '''
        self.n = n
        self.q = q
        if m_max == None:
            self.m_max = 2 * n
        else:
            self.m_max = m_max
        self.Xs = Xs
        self.Xe = Xe
        if Xs.stddev > Xe.stddev:
            self.Xs = self.Xe

class LWRParameters(LWEParameters):
    '''The parameters for a LWR Instance_Num .'''
    
    def __init__(self, n , q , p , Xs , m_max = None):
        Xe = Uniform(-q//p , q//p+1)
        super.__init__(self , n , q , Xs , Xe , m_max = m_max)