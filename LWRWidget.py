from BasicWidget import *
from config import LWRconf
from LWEWidget import *
from lattice_est.util import *


class LWRWidget(BasicWidget):
    def __init__(self , parent):
        super().__init__(LWRconf , est = LWR_est,rec = LWR_rec , parent = parent)
        self.paramlist[4].setDisabled(True)
        self.paramlist[0].currentIndexChanged.connect(self.disable_k)
    def disable_k(self):
        if self.paramlist[0].currentText() == "MLWR":
            self.paramlist[4].setDisabled(False)
        else:
            self.paramlist[4].setText("")
            self.paramlist[4].setDisabled(True)

class LWR_est(LWE_est):
    def check_data(self):
        LWR_type ,alg_type, n , q , k , m ,p , dis_e , sig_e , _ = self.datalist
        if n == None:
            self.log_sig.emit("n is empty")
            return 0
        if q == None:
            self.log_sig.emit("q is empty")
            return 0
        if LWR_type == "MLWR" and k == None:
            self.log_sig.emit("k is empty")
            return 0
        if p == None:
            self.log_sig.emit("p is empty")
            return 0
        if dis_e == None:
            self.log_sig.emit("Dist_Type(e) is empty")
            return 0
        if sig_e == None:
            self.log_sig.emit("Dist_Parameter(e) is empty")
            return 0
        if LWR_type == 'MLWR':
            n = n * k
        return 1
    def run(self):
        if self.check_data() == 0:
            self.fin_sig.emit()
            return 
        LWR_type ,alg_type, n , q , k , m ,p , dis_s , sig_s , _ = self.datalist
        if LWR_type == 'MLWR':
            n = n * k
        if m != None:
            m_max = m
        else:
            m_max = n
        print('get parameters' , self.datalist)
        
        e = UniformMod(q//p)
        s = get_dis(sig_s , convert_dis(dis_s) , n)
        if n**0.5 * max(s.stddev,e.stddev) > q:
            self.log_sig.emit("dist_param too large")
            self.fin_sig.emit()
            return 
        LWE_param = LWEParameters(n , q , s , e , m_max)
        if alg_type == "PrimeAttack":
            self.primal_est(LWE_param)
        elif alg_type == "DualAttack":
            self.dual_est(LWE_param)

class LWR_rec(LWE_rec):
    def check_data(self):
        LWE_type ,alg_type, n , q , k , m , p , dis_e , sig_e , target = self.datalist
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
        self.datalist[6] = LWE_param.q // LWE_param.Xs.main_param
        self.datalist[8] = LWE_param.Xe.main_param
        print(self.datalist)
        self.rec_sig.emit(self.datalist)

    def run(self):
        LWE_type ,alg_type, n , q , k , m , p , dis_e , sig_e , target = self.datalist
        if self.check_data() == 0:
            self.fin_sig.emit()
            return 
        dis_s = "Uniform"
        dis_e = convert_dis(dis_e)
        print('get parameters', self.datalist)

        if LWE_type == 'MLWR':
            n = n * k
        if m != None:
            m_max = m
        else:
            m_max = n
        if q == None:
            print('search for module q')
            q = choose_q(n)
            qchoosed = 0
        else:
            qchoosed = 1
        print('use q =', q)
        print('search for sigma')
        if p == None and sig_e == None:
            flag = 0
            sig_s = 1
            sig_e = 1
        elif p == None and sig_e != None:
            flag = 1
            sig_s = 1
        elif p != None and sig_e == None:
            flag = 2
            sig_s = q // p
            sig_e = 1
        else:
            sig_s = q // p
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
                    tempXs = get_dis(sig_s , dis_s)
                    tempXe = get_dis(sig_e , dis_e)
                else:
                    self.log_sig("can't find a secure parameter. Please change parameters.")
                    self.fin_sig()
                    return 
        print('done.')
        print('get parameters:')
        print('n = ' + str(LWE_param.n)+ '; q = ' + str(LWE_param.q)+ '; m = ' + str(LWE_param.m_max)+ '; p = ' + str(int(q // tempXs.main_param)) + '; Xe = ' + str(LWE_param.Xe))
        log = 'Recommended parameters: \n'
        log += 'n = ' + str(LWE_param.n)
        log += ';\n q = ' + str(LWE_param.q)
        log += ';\n m = ' + str(LWE_param.m_max)
        log += ';\n q = ' + str(int(q // tempXs.main_param))
        log += ';\n Xe = ' + str(LWE_param.Xe)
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
