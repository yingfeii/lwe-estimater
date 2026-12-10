from math import log , lgamma , sqrt , pi , e,floor, ceil
from .util import logGH, compute_clist , compute_delta


class SVPCost:
    '''
    estimate the time of SVP oracle
    '''
    # RAM model with list-decoding
    # data from [MATZOV22]. 
    NN_MAT = {
        "classical": {"a": 0.29613500308205365, "b": 20.387885985467914},
        "quantum": {"a": 0.2663676536352464, "b": 25.299541499216627}
        }
    # data from [AC:AGPS20].
    NN_AGPS = {
        "classical": {"a": 0.2988026130564745, "b": 26.011121212891872},
        "quantum": {"a": 0.26944796385592995, "b": 28.97237346443934}
    }

    def __init__(self , model="RAM" , ram_mod = "AGPS"):
        '''
        param model: `RAM` model or `CORE_SVP` model
        param ram_mod: cost model for RAM model ("AGPS" or "MAT")
        '''
        self.model = model
        if ram_mod == "AGPS":
            self.ram_mod = self.NN_AGPS
        else:
            self.ram_mod = self.NN_MAT

    @staticmethod
    def d4f(beta , model = 1):
        '''
        `dimension for free` trick in [EC:Docus18]
        param beta: block size used in BKZ algorithm
        param model: model used in d4f
                    model == 1:   Asympptotic model in [EC:Docus18] (more strict)
                    model == 0:   G6K model in [EC:ADH+19] (more relaxed)
        return the dimension after using d4f trick
        '''
        if model == 1:
            return beta - ceil(max(beta * log(4 / 3.0) / log(beta / (2 * pi * e)) , 0))
        else:
            if beta < 40:
                return beta
            elif beta < 75:
                return beta - (beta-40)//2
            else: 
                return beta - int(11.5+beta*0.075)

    def BDGL_classical(self , beta):
        '''
        compute the classical time cost of BDGL sieve from [SODA:BDGL16]
        param beta: dimension of sieving
        return time_cost
        '''
        agps20_gate_data = {
          64  :42.5948446291284,   72  :44.8735917172503, 80  :47.4653141889341, 88  :50.0329479433691, 96  :52.5817667347844,  
          104 :55.1130237325179,   112 :57.6295421450947, 120 :60.133284108578,  128 :62.1470129451821, 136 :65.4744488064273, 
          144 :67.951405476229,    152 :70.0494944191399, 160 :72.50927387359,   168 :74.9619105412039, 176 :77.4100782579645, 
          184 :79.3495443657483,   192 :81.7856479853679, 200 :84.2178462414349, 208 :86.646452845262,  216 :89.0717383389617, 
          224 :91.4939375786565,   232 :93.9132560751063, 240 :96.3298751307529, 248 :98.7439563146036, 256 :101.155644837658, 
          264 :104.091650357302,   272 :106.500713866161, 280 :108.907671199501, 288 :111.312627066864, 296 :113.715679081585, 
          304 :116.11691871212,    312 :118.516432037545, 320 :120.914300351043, 328 :123.310600632063, 336 :125.705405925853, 
          344 :128.098785623819,   352 :130.490805751072, 360 :132.881529104042, 368 :135.271015458153, 376 :137.659321707881, 
          384 :140.046501985502,   392 :142.432607773479, 400 :144.817688009257, 408 :147.201789183958, 416 :149.584955436701, 
          424 :151.967228645918,   432 :154.348648518547, 440 :156.729252677678, 448 :159.109076748918, 456 :161.488154445581, 
          464 :163.866517652676,   472 :166.24419650959,  480 :168.621219491327, 488 :170.997613488119, 496 :173.373403883249, 
          504 :175.748614628914,   512 :178.123268319974, 520 :180.931640474467, 528 :183.305745118107, 536 :185.679338509895, 
          544 :188.052439374005,   552 :190.425065356218, 560 :192.797233085084, 568 :195.168958230518, 576 :197.540255559816, 
          584 :199.911138991095,   592 :202.281621644196, 600 :204.651715889082, 608 :207.02143339179,  616 :209.390785157985, 
          624 :211.759781574203,   632 :214.128432446848, 640 :216.496747039019, 648 :218.864734105257, 656 :221.232401924303, 
          664 :223.599758329925,   672 :225.96681073994,  680 :228.333566183483, 688 :230.700031326626, 696 :233.066212496418, 
          704 :235.43211570344,    712 :237.797746662944, 720 :240.163110814653, 728 :242.528213341298, 736 :244.893059185964, 
          744 :247.25765306831,    752 :249.621999499728, 760 :251.986102797502, 768 :254.349967098032, 776 :256.71359636917,  
          784 :259.076994421734,   792 :261.440164920231, 800 :263.803111392861, 808 :266.165837240825, 816 :268.528345816343, 
          824 :270.890640143248,   832 :273.252723321704, 840 :275.614598434176, 848 :277.976268306208, 856 :280.337735739304, 
          864 :282.699003457275,   872 :285.060074111424, 880 :287.420950285349, 888 :289.781634499399, 896 :292.142129214795, 
          904 :294.502436837451,   912 :296.862559721505, 920 :299.222500172584, 928 :301.582260450819, 936 :303.941842773632, 
          944 :306.301249318305,   952 :308.660482224348, 960 :311.019543595679, 968 :313.378435502636, 976 :315.737159983825, 
          984 :318.095719047813,   992 :320.454114674691, 1000:322.8123488175,   1008:325.170423403542,1016:327.52834033558, 
          1024:329.886101492934
        }
        if self.model == 'CORE_SVP':
            return 0.292*beta
        elif self.model == 'RAM':
            b = self.d4f(beta)
            if b > 1024 or b < 64:
                a = self.ram_mod['classical']['a']
                b1 = self.ram_mod['classical']['b']
                return a* b + b1
            k = b / 8
            if k != round(k):
                x = k - floor(k)
                d1 = agps20_gate_data[8*floor(k)]
                d2 = agps20_gate_data[8*(floor(k) + 1)]
                return x * d2 + (1 - x) * d1
            else:
                return agps20_gate_data[b]
    def BDGL_quantum(self , beta):
        '''
        compute the classical time cost of BDGL sieve from [SODA:BDGL16]
        param beta: dimension of sieving
        return time_cost
        '''
        
        if self.model == 'CORE_SVP':
            return 0.265*beta
        elif self.model == 'RAM':
            d = self.d4f(beta)
            a = self.ram_mod['quantum']['a']
            b = self.ram_mod['quantum']['b']
            return a* d + b
        


class Reduction:
    '''
    simulate BKZ-like algorithm without jump 
    '''
    # rk[i] is average log(||b_i*||) of an HKZ-reduced random unit-volumn 45-dim lattice 
    rk = (
        0.789527997160000,
        0.780003183804613,
        0.750872218594458,
        0.706520454592593,
        0.696345241018901,
        0.660533841808400,
        0.626274718790505,
        0.581480717333169,
        0.553171463433503,
        0.520811087419712,
        0.487994338534253,
        0.459541470573431,
        0.414638319529319,
        0.392811729940846,
        0.339090376264829,
        0.306561491936042,
        0.276041187709516,
        0.236698863270441,
        0.196186341673080,
        0.161214212092249,
        0.110895134828114,
        0.0678261623920553,
        0.0272807162335610,
        -0.0234609979600137,
        -0.0320527224746912,
        -0.0940331032784437,
        -0.129109087817554,
        -0.176965384290173,
        -0.209405754915959,
        -0.265867993276493,
        -0.299031324494802,
        -0.349338597048432,
        -0.380428160303508,
        -0.427399405474537,
        -0.474944677694975,
        -0.530140672818150,
        -0.561625221138784,
        -0.612008793872032,
        -0.669011014635905,
        -0.713766731570930,
        -0.754041787011810,
        -0.808609696192079,
        -0.859933249032210,
        -0.884479963601658,
        -0.886666930030433,
    )
    # c[beta] is average log(||lambda_1||) of an random unit-volumn beta-dim lattice
    c = compute_clist(rk)
    def __init__(self , model = 'RAM' , ram_mod = 'AGPS' , quantum = 0):
        
        
        
        self.model = model
        svp_cost = SVPCost(model = model , ram_mod=ram_mod)
        if quantum == 0:
            self.a = 0.292
            self.svp_oracle = svp_cost.BDGL_classical
        else:
            self.a = 0.265
            self.svp_oracle = svp_cost.BDGL_quantum


    
    def pro_bkz_gsa(self , d , beta):
        '''
        a rough approach to simulating Progressive BKZ with GSA
        param d: dimension of the lattice
        param beta: block size

        return cost of pro_BKZ
        '''
        if self.model == 'CORE_SVP':
            call_time = 1
        else:
            call_time = (1 / (1 - 2**(-self.a)))**2 * (d - beta)
        cost = log(call_time,2) + self.svp_oracle(beta)
        return cost

    @classmethod
    def bkz_simulator(cls , log_gso , beta , max_loops = None):
        '''
        BKZ simulator in [AC:CN11]
        param log_gso: log Squared norms of the GSO vectors of the basis.
        param beta: block size

        return log squared Gram-Schmidt norms
        '''

        d = len(log_gso)
        d = len(log_gso)
        if d > len(cls.c):
            cls.c = compute_clist(cls.rk , d)
        _l1 = [i for i in log_gso]
        _l2 = [i for i in log_gso]

        if max_loops == None:
            max_loops = d
        for i in range(max_loops):
            phi = True
            for k in range(d - min(45, beta)):
                beta_local = min(beta, d - k)
                f = k + beta_local
                logV = sum(_l1[:f]) - sum(_l2[:k])
                lma = logV / beta_local + cls.c[beta_local - 1]
                
                if phi:
                    if lma < _l1[k]:
                        _l2[k] = lma
                        phi = False
                else:
                    _l2[k] = lma

            if phi or _l1 == _l2:
                break

            beta_local = min(45,  beta)
            logV = sum(_l1) - sum(_l2[:-beta_local])

            if beta < 45:
                tmp = sum(cls.rk[-beta:]) / beta
                rk1 = [r_ - tmp for r_ in cls.rk[-beta:]]
            else:
                rk1 = cls.rk

            for k, r in zip(range(d - beta_local, d), rk1):
                _l2[k] = logV / beta_local + r
            _l1 = [i for i in _l2]

        return _l1
