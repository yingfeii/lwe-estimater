from lattice_est.estimator import *
from lattice_est.lwe import *
from lattice_est.util import *
from lattice_est.dual_martin import *
from BasicWidget import *
from config import *

class LWEWidget(BasicWidget):
    def __init__(self , parent):
        super().__init__(LWEconf , est = LWE_est,rec = LWE_rec , parent = parent)
        self.paramlist[4].setDisabled(True)
        self.paramlist[0].currentIndexChanged.connect(self.disable_k)
    def disable_k(self):
        if self.paramlist[0].currentText() == "MLWE":
            self.paramlist[4].setDisabled(False)
        else:
            self.paramlist[4].setText("")
            self.paramlist[4].setDisabled(True)
class LWE_est(BasicThread):
    def check_data(self):
        LWE_type ,alg_type, n , q , k , m , dis_s , sig_s , dis_e , sig_e , _ = self.datalist
        if n == None:
            self.log_sig.emit("n is empty")
            return 0
        if q == None:
            self.log_sig.emit("q is empty")
            return 0
        if LWE_type == "MLWE" and k == None:
            self.log_sig.emit("k is empty")
            return 0
        if dis_s == None:
            self.log_sig.emit("Dist_Type(s) is empty")
            return 0
        if sig_s == None:
            self.log_sig.emit("Dist_Parameter(s) is empty")
            return 0
        if dis_e == None:
            self.log_sig.emit("Dist_Type(e) is empty")
            return 0
        if sig_e == None:
            self.log_sig.emit("Dist_Parameter(e) is empty")
            return 0
        if LWE_type == 'MLWE':
            n = n * k
        return 1
    def run(self):
        if self.check_data() == 0:
            self.fin_sig.emit()
            return 
        LWE_type ,alg_type, n , q , k , m , dis_s , sig_s , dis_e , sig_e , _ = self.datalist
        if LWE_type == 'MLWE':
            n = n * k
        if m != None:
            m_max = m
        else:
            m_max = n
        print('get parameters' , self.datalist)
        
        s = get_dis(sig_s , convert_dis(dis_s) , n)
        e = get_dis(sig_e , convert_dis(dis_e) , n)
        print(type(s) , convert_dis(dis_s))
        if n**0.5 * max(s.stddev,e.stddev) > q:
            self.log_sig.emit("dist_param too large")
            self.fin_sig.emit()
            return 
        LWE_param = LWEParameters(n , q , s , e , m_max)
        if alg_type == "PrimeAttack":
            self.primal_est(LWE_param)
        elif alg_type == "DualAttack":
            self.dual_est(LWE_param)
    def primal_est(self , LWE_param):
        n = LWE_param.n
        print('estimating with Core-SVP model.')
        b_pcs , c_pcs , m = primal_core_svp(LWE_param , quantum=0)
        log = 'Hardness\n'
        log += 'Core-SVP model:\n'
        log += 'Security(bit): ' + dis_play(c_pcs) + '\n'
        log += 'BlockSize(beta): ' + str(b_pcs) + '\n'
        log += "Instance_Num (m):" + str(m - n -1) + '\n'
        self.log_sig.emit(log)
        
        print('done.')
        print("security:", c_pcs , "beta:",b_pcs)
        if self.coresvp:
            self.fin_sig.emit()
            return 
        print('estimating with RAM/QRAM model.')
        import time
        t1 = time.time()
        b_pram , c_pram ,c_pram1 , m= primal_ram(LWE_param)
        t2 = time.time()
        print('t:' , t2-t1)
        log += 'RAM model(Classical):\n'
        log += 'Security(bit): ' + dis_play(c_pram) + '\n'
        log += 'BlockSize(beta): ' + dis_play(b_pram) + '\n'
        log += "Instance_Num (m):" + str(m) + '\n'
        log += 'RAM model(Quantum):\n'
        log += 'Security(bit): ' + dis_play(c_pram1) + '\n'
        log += 'BlockSize(beta): ' + dis_play(b_pram) + '\n'
        log += "Instance_Num (m):" + str(m) + '\n'
        self.log_sig.emit(log)
        self.fin_sig.emit()
        print('done.')
        print("classic security:", c_pram , "beta:",b_pram)
        print("quantum security:", c_pram1 , "beta:",b_pram)
        print('waiting for input')
    
    def dual_est(self , LWE_param):
        n = LWE_param.n
        print('estimating with Core-SVP model.')
        c_dcs, b_dcs ,zeta = dual_coresvp(LWE_param)
        log = 'Hardness\n'
        log += 'Core-SVP model:\n'
        log += 'Security(bit): ' + dis_play(c_dcs) + '\n'
        log += 'BlockSize(beta): ' + str(b_dcs) + '\n'
        log += "Dimension :" + str(zeta) + '\n'
        self.log_sig.emit(log)
        print('done.')
        print("security:", c_dcs , "beta:",b_dcs)
        if self.coresvp:
            self.fin_sig.emit()
            return 
        print('estimating with RAM/QRAM model.')
        import time
        t1 = time.time()
        c_dram, b_dram ,zeta= dual_ram(LWE_param)
        t2 = time.time()
        print('t:' , t2-t1)
        log += 'RAM model(Classical):\n'
        log += 'Security(bit): ' + dis_play(c_dram) + '\n'
        log += 'BlockSize(beta): ' + dis_play(b_dram) + '\n'
        log += "Dimension :" + str(zeta) + '\n'
        self.log_sig.emit(log)
        self.fin_sig.emit()

        c_dram1, b_dram1 ,zeta1= dual_ram(LWE_param , quantum= "quantum")
        log += 'RAM model(Quantum):\n'
        log += 'Security(bit): ' + dis_play(c_dram1) + '\n'
        log += 'BlockSize(beta): ' + dis_play(b_dram1) + '\n'
        log += "Dimension :" + str(zeta1) + '\n'
        self.log_sig.emit(log)
        self.fin_sig.emit()
        print('done.')
        print("classic security:", c_dram , "beta:",b_dram)
        print("quantum security:", c_dram1 , "beta:",b_dram1)
        print('waiting for input')

class LWE_rec(BasicThread):
    rec_sig = pyqtSignal(list)
    def check_data(self):
        LWE_type ,alg_type, n , q , k , m , dis_s , sig_s , dis_e , sig_e , target = self.datalist
        if n == None:
            self.log_sig.emit("please input n")
        elif LWE_type == "MLWE" and k == None:
            self.log_sig.emit("please input k")
        elif target == None:
            self.log_sig.emit("please input expected Security")
        else:
            return 1
        return 0
    def rec_data(self , LWE_param):
        self.datalist[3] = LWE_param.q
        self.datalist[7] = LWE_param.Xs.main_param
        self.datalist[9] = LWE_param.Xe.main_param
        print(self.datalist)
        self.rec_sig.emit(self.datalist)
    def run(self):
        LWE_type ,alg_type, n , q , k , m , dis_s , sig_s , dis_e , sig_e , target = self.datalist
        if self.check_data() == 0:
            self.fin_sig.emit()
            return 
        dis_s = convert_dis(dis_s)
        dis_e = convert_dis(dis_e)
        print('get parameters', self.datalist)

        if LWE_type == 'MLWE':
            n = n * k
        if m != None:
            m_max = m
        else:
            m_max = n

        if q == None:
            print('search for module q')
            q = choose_q(n , 1024)
            qchoosed = 0
        else:
            qchoosed = 1

        print('use q =', q)
        print('search for sigma')
        if sig_s == None and sig_e == None:
            flag = 0
            sig_s = 1
            sig_e = 1
        elif sig_s == None and sig_e != None:
            flag = 1
            sig_s = 1
        elif sig_s != None and sig_e == None:
            flag = 2
            sig_e = 1
        else:
            flag = 3
        LWE_param = None
        tempXs = get_dis(sig_s , dis_s , n)
        tempXe = get_dis(sig_e , dis_e , n)
        if self.coresvp:
            reduction_model = Reduction(model = 'CORE_SVP' , quantum=0)
        else:
            reduction_model = Reduction(model = 'RAM' , ram_mod ='AGPS' , quantum=0)
        while 1:
            error = judge(tempXs , tempXe , flag)
            temp_param = LWEParameters(n , q , tempXs , tempXe)
            b_pram , c_pram ,_ = primal_cost_gsa(temp_param , reduction_model)
            if c_pram > target:
                LWE_param = temp_param
                break
            if flag == 3 or error == -1:
                self.log_sig("can't find a secure parameter. Please change parameters.")
                self.fin_sig()
                return 
            if (n**0.5 * max(tempXs.stddev,tempXe.stddev) > q):
                if qchoosed == 0:
                    q = choose_q(n , q)
                    tempXs = get_dis(sig_s , dis_s , n)
                    tempXe = get_dis(sig_e , dis_e , n)
                else:
                    self.log_sig("can't find a secure parameter. Please change parameters.")
                    self.fin_sig()
                    return 
        print('done.')
        print('get parameters:')
        print('n = ' + str(LWE_param.n)+ '; q = ' + str(LWE_param.q)+ '; m = ' + str(LWE_param.m_max)+ '; Xs = ' + str(LWE_param.Xs)+ '; Xe = ' + str(LWE_param.Xe))
        log = 'Recommended parameters: \n'
        log += 'n = ' + str(LWE_param.n)
        log += '; q = ' + str(LWE_param.q)
        log += '; m = ' + str(LWE_param.m_max)
        log += '; Xs = ' + str(LWE_param.Xs)
        log += '; Xe = ' + str(LWE_param.Xe)
        log += '\n'
        self.log_sig.emit(log)
        self.rec_data(LWE_param)
        print('estimating with Core-SVP model.')
        b_pcs , c_pcs , m = primal_core_svp(LWE_param , quantum=0)
        log += 'Hardness\n'
        log += 'Core-SVP model:\n'
        log += 'Security(bit): ' + dis_play(c_pcs) + '\n'
        log += 'BlockSize(beta): ' + str(b_pcs) + '\n'
        log += "Instance_Num (m):" + str(m - n - 1) + '\n'
        self.log_sig.emit(log)
        print('done.')
        print("security:", c_pcs , "beta:",b_pcs)
        if self.coresvp:
            self.fin_sig.emit()
            return 
        print('estimating with RAM/QRAM model.')
        import time
        t1 = time.time()
        b_pram , c_pram ,c_pram1 , m= primal_ram(LWE_param)
        t2 = time.time()
        print('t:' , t2-t1)
        log += 'RAM model(Classical):\n'
        log += 'Security(bit): ' + dis_play(c_pram) + '\n'
        log += 'BlockSize(beta): ' + dis_play(b_pram) + '\n'
        log += "Instance_Num (m):" + str(m) + '\n'
        log += 'RAM model(Quantum):\n'
        log += 'Security(bit): ' + dis_play(c_pram1) + '\n'
        log += 'BlockSize(beta): ' + dis_play(b_pram) + '\n'
        log += "Instance_Num (m):" + str(m) + '\n'
        self.log_sig.emit(log)
        self.fin_sig.emit()
        print('done.')
        print("classic security:", c_pram , "beta:",b_pram)
        print("quantum security:", c_pram1 , "beta:",b_pram)
        print('waiting for input')




