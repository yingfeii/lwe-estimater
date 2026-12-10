from math import sqrt

class NoiseDistribution:
    """
    All noise distributions are Instance_Num s of this class.

    """
    def __init__(self, stddev , mean = 0):
        self.step = 0.1
        self.min = 0.1
        self.stddev = stddev
        self.mean = mean
        self.type = "DiscreteGaussian"
        self.main_param = stddev
    def update(self):
        self.stddev = self.main_param
    def next(self):
        self.main_param += self.step
        self.update()
        return 1
    def __str__(self):
        return "Gaussian({:.1f})".format(float(self.stddev))

class CenteredBinomial(NoiseDistribution):

    def __init__(self , eta):
        self.step = 1
        self.mean = 0
        self.min = 1
        self.eta = eta
        self.main_param = eta
        self.update()
        self.type = 'CenteredBinomial'
    def update(self):
        self.eta = self.main_param
        self.stddev = sqrt(self.eta / 2)
        self.range = 2 * self.eta + 1

    def __str__(self):
        return "Binomial({})".format(self.eta)
class UniformMod(NoiseDistribution):

    def __init__(self , bound):
        self.step = 1
        self.min = 1
        self.type = 'UniformMod'
        self.bound = bound
        self.main_param = bound
        self.update()
    def update(self):
        self.bound = self.main_param
        self.stddev = sqrt((self.bound+1)*self.bound/3)
        self.range = 2*self.bound

    def __str__(self):
        return "Uniform({})".format(self.bound)

class Ternary(NoiseDistribution):
    def __init__(self , hw , n):
        self.step = 1
        self.range = 3
        self.type = 'Ternary'
        self.min = 1
        self.step = 1
        self.hw = hw
        self.n = n
        self.mean = 0
        self.main_param = hw
        self.update()
    def update(self):
        self.hw = self.main_param
        self.frac = self.hw/self.n
        self.stddev = sqrt(self.hw/self.n)
    def next(self):
        self.main_param += self.step
        if self.main_param > self.n:
            self.main_param = self.n
            self.update()
            return -1
        else:
            self.update()
            return 1
    def __str__(self):
        return "离散三元分布({}/{})".format(self.hw , self.n)