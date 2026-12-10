from BasicWidget import *
from lattice_est.util import *
from lattice_est.ntru import *
from lattice_est.estimator import dis_play
class NTRU_est(BasicThread):
    def check_data(self):
        n , q , dis_s , sig_s, _ = self.datalist
        if n == None:
            self.log_sig.emit("PolyDegree is empty")
            return 0
        if q == None:
            self.log_sig.emit("Mod_q is empty")
            return 0
        if dis_s == None:
            self.log_sig.emit("多项式Dist_Type is empty")
            return 0
        if sig_s == None:
            self.log_sig.emit("多项式Dist_Parameter is empty")
            return 0
        return 1
    def run(self):
        if self.check_data() == 0:
            self.fin_sig.emit()
            return 
        n , q , dis_s , sig_s, _ = self.datalist

        print('get parameters' , self.datalist)
        
        s = get_dis(sig_s , convert_dis(dis_s) , n)
        self.recover(n , q , s)
        # if alg_type == "私钥恢复":
        #     self.recover(n , q , s)
    def recover(self , n , q , s):

        print('estimating with Core-SVP model.')
        b_pcs , c_pcs , m = ntru_core_svp(n , q , s.stddev)
        log = 'Hardness\n'
        log += 'Core-SVP model:\n'
        log += 'Security(bit): ' + dis_play(c_pcs) + '\n'
        log += 'BlockSize(beta): ' + str(b_pcs) + '\n'
        self.log_sig.emit(log)
        print('done.')
        print("security:", c_pcs , "beta:",b_pcs)
        if self.coresvp:
            self.fin_sig.emit()
            return 
        print('estimating with RAM/QRAM model.')
        import time
        t1 = time.time()
        b_pram , c_pram ,c_pram1 , m= ntru_ram(n , q , s.stddev)
        t2 = time.time()
        print('t:' , t2-t1)
        log += 'RAM model(Classical):\n'
        log += 'Security(bit): ' + dis_play(c_pram) + '\n'
        log += 'BlockSize(beta): ' + dis_play(b_pram) + '\n'
        log += 'RAM model(Quantum):\n'
        log += 'Security(bit): ' + dis_play(c_pram1) + '\n'
        log += 'BlockSize(beta): ' + dis_play(b_pram) + '\n'
        self.log_sig.emit(log)
        self.fin_sig.emit()
        print('done.')
        print("classic security:", c_pram , "beta:",b_pram)
        print("quantum security:", c_pram1 , "beta:",b_pram)
        print('waiting for input')

class NTRU_rec(BasicThread):
    rec_sig = pyqtSignal(list)
    def check_data(self):
        n , q , dis_s , sig_s, target = self.datalist
        if n == None:
            self.log_sig.emit("please input n")

        elif target == None:
            self.log_sig.emit("please input expected Security")
        else:
            return 1
        return 0
    def rec_data(self , q , sig):
        self.datalist[1] = q
        self.datalist[3] = sig
        print(self.datalist)
        self.rec_sig.emit(self.datalist)
    def run(self):
        n , q , dis_s , sig_s, target = self.datalist
        if self.check_data() == 0:
            self.fin_sig.emit()
            return 
        dis_s = convert_dis(dis_s)
        print('get parameters', self.datalist)

        if q == None:
            print('search for module q')
            q = choose_q(n)
            qchoosed = 0
        else:
            qchoosed = 1

        print('use q =', q)
        print('search for sigma')
        sig_s = 1
        tempXs = get_dis(sig_s , dis_s , n)
        if self.coresvp:
            reduction_model = Reduction(model = 'CORE_SVP' , quantum=0)
        else:
            reduction_model = Reduction(model = 'RAM' , ram_mod ='AGPS' , quantum=0)
        while 1:
            
            b_pram , c_pram ,_ = ntru_cost_gsa(n , q , tempXs.stddev , reduction_model)
            if c_pram > target:
                break
            
            if (n**0.5 * tempXs.stddev > q):
                if qchoosed == 0:
                    q = choose_q(n , q)
                    tempXs = get_dis(sig_s , dis_s , n)
                else:
                    self.log_sig("can't find a secure parameter. Please change parameters.")
                    self.fin_sig()
                    return 
            error = tempXs.next()
            if error == -1:
                self.log_sig("can't find a secure parameter. Please change parameters.")
                self.fin_sig()
                return 
        print('done.')
        print('get parameters:')
        print('n = ' + str(n)+ '; q = ' + str(q)+ '; Xs = ' + str(tempXs))
        log = 'Recommended parameters: \n'
        log += 'n = ' + str(n)
        log += ';\nq = ' + str(q)
        log += ';\nXs = ' + str(tempXs)
        log += '\n'
        self.log_sig.emit(log)
        self.rec_data(q , tempXs.main_param)
        print('estimating with Core-SVP model.')
        b_pcs , c_pcs , m = ntru_core_svp(n , q , tempXs.stddev)
        log = 'Hardness\n'
        log += 'Core-SVP model:\n'
        log += 'Security(bit): ' + dis_play(c_pcs) + '\n'
        log += 'BlockSize(beta): ' + str(b_pcs) + '\n'
        self.log_sig.emit(log)
        print('done.')
        print("security:", c_pcs , "beta:",b_pcs)
        if self.coresvp:
            self.fin_sig.emit()
            return 
        print('estimating with RAM/QRAM model.')
        import time
        t1 = time.time()
        b_pram , c_pram ,c_pram1 , m= ntru_ram(n , q , tempXs.stddev)
        t2 = time.time()
        print('t:' , t2-t1)
        log += 'RAM model(Classical):\n'
        log += 'Security(bit): ' + dis_play(c_pram) + '\n'
        log += 'BlockSize(beta): ' + dis_play(b_pram) + '\n'
        log += 'RAM model(Quantum):\n'
        log += 'Security(bit): ' + dis_play(c_pram1) + '\n'
        log += 'BlockSize(beta): ' + dis_play(b_pram) + '\n'
        self.log_sig.emit(log)
        self.fin_sig.emit()
        print('done.')
        print("classic security:", c_pram , "beta:",b_pram)
        print("quantum security:", c_pram1 , "beta:",b_pram)
        print('waiting for input')