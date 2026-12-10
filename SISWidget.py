from lattice_est.estimator import *
from lattice_est.lwe import *
from lattice_est.util import *
from lattice_est.sis import *
from BasicWidget import *
from config import *

def convert_norm(norm_type):
    if norm_type == "2_Norm":
        return "2_norm"
    elif norm_type == "infty_Norm":
        return "inf_norm"

class SISWidget(BasicWidget):
    def __init__(self, parent):
        super().__init__(SISconf , est = SIS_est ,rec = SIS_rec, parent = parent , coresvp_enabled=0)
        self.paramlist[3].setDisabled(True)
        self.paramlist[0].currentIndexChanged.connect(self.change_type)
    
    def change_type(self):
        if self.paramlist[0].currentText() == "SIS":
            self.paramlist[3].setDisabled(True)
            self.paramlabel[1].setText("Instance_Num  n")
            self.paramlabel[2].setText("Secret_Dim m")
            self.paramlabel[3].setText("")
        else:
            self.paramlist[3].setText("")
            self.paramlist[2].setText("")
            self.paramlist[1].setText("")
            self.paramlist[3].setDisabled(False)
            self.paramlabel[1].setText("PolyDegree")
            self.paramlabel[2].setText("Instance_Num  n")
            self.paramlabel[3].setText("Secret_Dim m")
    
    def getdata(self):
        data = []
        config1 = [
            ["Problem", str , "SIS" ,"MSIS"],
            ["Instance_Num  n" , int],
            ["Secret_Dim m" , int],
            ["" , int],
            ["Mod_q" , int],
            ["Norm_Type" , str , "2_Norm" , "infty_Norm"],
            ["expected norm" , float],
            ["Security" , int]
        ]
        config2 = [
            ["Problem", str , "SIS" ,"MSIS"],
            ["PolyDegree" , int],
            ["Instance_Num  n" , int],
            ["Secret_Dim m" , int],
            ["Mod_q" , int],
            ["Norm_Type" , str , "2_Norm" , "infty_Norm"],
            ["expected norm" , float],
            ["Security" , int]
        ]
        if self.paramlist[0].text() == "SIS":
            config = config1
        else:
            config = config2
        for i in range(len(config)):
            if config[i][1] == int:
                if self.paramlist[i].text() == "":
                    data.append(None)
                elif self.paramlist[i].text().isdigit() == False or int(self.paramlist[i].text()) <= 0:
                    self.logger(config[i][0] + " must be a positive integer")
                    return None
                else:
                    data.append(int(self.paramlist[i].text()))
            elif config[i][1] == str:
                data.append(self.paramlist[i].currentText())
            elif config[i][1] == float:
                if self.paramlist[i].text() == "":
                    data.append(None)
                else:
                    try:
                        float(self.paramlist[i].text())
                    except:
                        self.logger(config[i][0]+" must be a positive rational number")
                        return None
                    if float(self.paramlist[i].text()) <= 0:
                        self.logger(config[i][0]+" must be a positive rational number")
                        return None
                    data.append(float(self.paramlist[i].text()))
        return data
class SIS_est(BasicThread):
    def check_data(self):
        SIStype , _n , _m , _k , q , norm_type , v, _ = self.datalist
        if q == None:
            self.log_sig.emit("q is empty")
            return 0
        if SIStype == 'MSIS':
            if _n == None:
                self.log_sig.emit("PolyDegree is empty")
                return 0
            if _m == None:
                self.log_sig.emit("Instance_Num n is empty")
                return 0
            if _k == None:
                self.log_sig.emit("Secret_Dim m is empty")
                return 0
            n = _n * _m
            m = _n* _k
        else:
            if _n == None:
                self.log_sig.emit("Instance_Num n is empty")
                return 0
            if _m == None:
                self.log_sig.emit("Secret_Dim m is empty")
                return 0
            n = _n
            m = _m
        if v == None:
            self.log_sig.emit("expected norm is empty")
            return 0
        if m <= n:
            self.log_sig.emit("Secret_Dim should be bigger than Instance_Num ")
            return 0
        return 1
    def run(self):
        SIStype , _n , _m , _k , q , norm_type , v , _ = self.datalist
        if self.check_data() == 0:
            self.fin_sig.emit()
            return 
        if SIStype == 'MSIS':
            n = _n * _m
            m = _n* _k
        else:
            n = _n
            m = _m
            
        
        # if norm_type == "infty_Norm":
        #     v = v * m**0.5
        print('get parameters' , self.datalist)
        print('estimating with Core-SVP model.')

        # param error 
        if v > q and norm_type == "2_Norm":
            log = 'expected 2_Norm v is bigger Mod_q, SIS problem is not secure\n'
            self.log_sig.emit(log)
            self.fin_sig.emit()
            print('done.')
            print('waiting for input')
            self.exit(0)
            return

        temp = sis_core_svp(n,m,q,v , convert_norm(norm_type))
        if temp == None:
            self.log_sig.emit("SIS problem is unconditionally secure with the given parameters.")
            self.fin_sig.emit()
            print('done.')
            print('waiting for input')
            self.exit(0)
            return
        b_pcs , c_pcs = temp
        log = 'Hardness\n'
        log += 'Core-SVP model:\n'
        log += 'Security(bit): ' + dis_play(c_pcs) + '\n'
        log += 'BlockSize(beta): ' + str(b_pcs) + '\n'
        self.log_sig.emit(log)
        print('done.')
        # if self.coresvp:
        #     self.fin_sig.emit()
        #     return 
        # print('estimating with RAM/QRAM model.')
        # import time
        # t1 = time.time()
        # temp = sis_ram(n , m , q ,v , convert_norm(norm_type))
        # if temp == None:
        #     log = 'SIS problem is unconditionally secure with the given parameters.\n'
        #     self.log_sig.emit(log)
        #     self.fin_sig.emit()
        #     print('done.')
        #     print('waiting for input')
        #     self.exit(0)
        #     return 
        # b_pram , c_pram ,c_pram1 = temp
        # t2 = time.time()
        # print('t:' , t2-t1)
        # log += 'RAM model(Classical):\n'
        # log += 'Security(bit): ' + dis_play(c_pram) + '\n'
        # log += 'BlockSize(beta): ' + dis_play(b_pram) + '\n'
        # log += 'RAM model(Quantum):\n'
        # log += 'Security(bit): ' + dis_play(c_pram1) + '\n'
        # log += 'BlockSize(beta): ' + dis_play(b_pram) + '\n'
        # self.log_sig.emit(log)
        self.fin_sig.emit()
        print('done.')
        print('waiting for input')

class SIS_rec(BasicThread):
    rec_sig = pyqtSignal(list)
    def check_data(self):
        SIStype , _n , _m , _k , q , norm_type , v, target = self.datalist
        if q == None:
            self.log_sig.emit("q is empty")
            return 0
        if SIStype == 'MSIS':
            if _n == None:
                self.log_sig.emit("PolyDegree is empty")
                return 0
            if _m == None:
                self.log_sig.emit("Instance_Num  n is empty")
                return 0
            if _k == None:
                self.log_sig.emit("Secret_Dim m is empty")
                return 0
            n = _n * _m
            m = _n* _k
        else:
            if _n == None:
                self.log_sig.emit("Instance_Num n is empty")
                return 0
            if _m == None:
                self.log_sig.emit("Secret_Dim m is empty")
                return 0
            n = _n
            m = _m
        if target == None:
            self.log_sig.emit("Security is empty")
            return 0
        if m <= n:
            self.log_sig.emit("Secret_Dim m should be bigger than Instance_Num n ")
            return 0
        return 1
    def rec_data(self , v):
        self.datalist[6] = v
        print(self.datalist)
        self.rec_sig.emit(self.datalist)
    def run(self):
        SIStype , _n , _m , _k , q , norm_type , v , target = self.datalist
        if self.check_data() == 0:
            self.fin_sig.emit()
            return 
        if SIStype == 'MSIS':
            n = _n * _m
            m = _n* _k
        else:
            n = _n
            m = _m

        print('get parameters' , self.datalist)
        if self.coresvp:
            reduction_model = Reduction(model = 'CORE_SVP' , quantum=0)
        else:
            reduction_model = Reduction(model = 'RAM' , ram_mod ='AGPS' , quantum=0)
        minv = 0
        maxv = q
        while maxv - minv > 10:
            res = sis_core_svp(n , m , q , (maxv + minv)// 2 , norm_type=convert_norm(norm_type) , reduction_model=reduction_model)
            print(res , maxv , minv)
            if res == None:
                minv = (maxv+minv)//2
            else:
                resbeta , rescost = res
                if rescost >= target:
                    minv = (maxv+minv)//2
                else:
                    maxv = (maxv+minv)//2
        resv = maxv
        temp = sis_core_svp(n,m,q,resv , convert_norm(norm_type) , Reduction(model = 'CORE_SVP' , quantum=0))
        if temp == None:
            self.log_sig.emit("SIS problem is unconditionally secure with the given parameters.")
            self.fin_sig.emit()
            print('done.')
            print('waiting for input')
            self.exit(0)
            return
        b_pcs , c_pcs = temp
        log = 'Hardness\n'
        log += 'Core-SVP model:\n'
        log += 'Security(bit): ' + dis_play(c_pcs) + '\n'
        log += 'BlockSize(beta): ' + str(b_pcs) + '\n'
        self.log_sig.emit(log)
        print('done.')
        self.rec_data(maxv)
        # if self.coresvp:
        #     self.fin_sig.emit()
        #     return 
        # print('estimating with RAM/QRAM model.')
        # import time
        # t1 = time.time()
        # temp = sis_ram(n , m , q ,v , convert_norm(norm_type))
        # if temp == None:
        #     log = 'SIS problem is unconditionally secure with the given parameters.\n'
        #     self.log_sig.emit(log)
        #     self.fin_sig.emit()
        #     print('done.')
        #     print('waiting for input')
        #     self.exit(0)
        #     return 
        # b_pram , c_pram ,c_pram1 = temp
        # t2 = time.time()
        # print('t:' , t2-t1)
        # log += 'RAM model(Classical):\n'
        # log += 'Security(bit): ' + dis_play(c_pram) + '\n'
        # log += 'BlockSize(beta): ' + dis_play(b_pram) + '\n'
        # log += 'RAM model(Quantum):\n'
        # log += 'Security(bit): ' + dis_play(c_pram1) + '\n'
        # log += 'BlockSize(beta): ' + dis_play(b_pram) + '\n'
        # self.log_sig.emit(log)
        self.fin_sig.emit()
        print('done.')
        print('waiting for input')
