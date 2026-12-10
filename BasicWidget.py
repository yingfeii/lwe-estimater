from qfluentwidgets import ComboBox, LineEdit, PrimaryPushButton , SwitchButton

from PyQt5.QtWidgets import QFrame,  QHBoxLayout, QLabel , QVBoxLayout , QTextBrowser , QGridLayout, QSizePolicy
from PyQt5.QtCore import Qt,QSize,QThread
from PyQt5.QtGui import QFont
from PyQt5.QtCore import QThread,pyqtSignal
class TitleWidget(QFrame):

    def __init__(self, objname , parent=None):
        super().__init__(parent=parent)
        self.setObjectName(objname.replace(' ', '-'))
        
        self.vBoxLayout = QVBoxLayout(self)
        self.vBoxLayout.setContentsMargins(0, 0, 0, 0)
        
        # title
        font = QFont()
        font.setPointSize(20)
        self.label = QLabel(objname, self)
        self.label.setAlignment(Qt.AlignCenter)
        self.label.setFont(font)
        self.vBoxLayout.addWidget(self.label ,1 ,  Qt.AlignCenter)

class BasicWidget(QFrame):
    def __init__(self, config, est = None , rec = None,parent=None , coresvp_enabled = 1):
        super().__init__(parent=parent)
        self.coresvp_enabled = coresvp_enabled
        self.config = config[1:]
        self.setObjectName(config[0][0].replace(' ', '-'))
        
        self.vBoxLayout = QVBoxLayout(self)
        self.vBoxLayout.setContentsMargins(20, 0, 20, 10)
        
        # title
        font = QFont()
        font.setPointSize(18)
        self.label = QLabel(config[0][1], self)
        self.label.setAlignment(Qt.AlignCenter)
        self.label.setFont(font)
        self.vBoxLayout.addWidget(self.label ,1 ,  Qt.AlignCenter)
        
        # input 
        self.inputLayout = QGridLayout()
        self.inputLayout.setContentsMargins(0,10,100,10)
        self.setupInput()
        self.vBoxLayout.addLayout(self.inputLayout ,3)

        # button
        self.ButtonLayout = QHBoxLayout()
        self.ButtonLayout.setContentsMargins(0,10,0,10)
        self.setupButton()
        self.vBoxLayout.addLayout(self.ButtonLayout , 2)
        
        # output
        self.ResultBrowser = QTextBrowser(self)
        self.vBoxLayout.addWidget(self.ResultBrowser,3)
        font = QFont()
        font.setPointSize(12)
        self.ResultBrowser.setFont(font)
        self.running = 0
        self.estclass = est
        self.recclass = rec
        
    def setupButton(self):
        font = QFont()
        font.setPointSize(12)
        self.estimateButton = PrimaryPushButton(self)
        self.recommandButton = PrimaryPushButton(self)
        sizePolicy = QSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.estimateButton.setMinimumSize(QSize(120, 50))
        self.estimateButton.setSizePolicy(sizePolicy)
        self.estimateButton.setText("estimate")
        self.estimateButton.setFont(font)
        self.recommandButton.setMinimumSize(QSize(120, 50))
        self.recommandButton.setSizePolicy(sizePolicy)
        self.recommandButton.setText("recommend")
        self.recommandButton.setFont(font)
        self.ButtonLayout.addWidget(self.estimateButton)
        self.ButtonLayout.addWidget(self.recommandButton)

        self.estimateButton.clicked.connect(self.estimate)
        self.recommandButton.clicked.connect(self.recommand)

    def setupInput(self):
        paramnum = len(self.config)

        self.paramlist = []
        self.paramlabel = []
        self.Layoutlist = []
        font = QFont()
        font.setPointSize(12)
        sizePolicy = QSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        for i in range(paramnum):
            configitem = self.config[i]
            self.paramlabel.append(QLabel(configitem[0] , self))
            if configitem[1] == str:
                self.paramlist.append(ComboBox(self))
                self.paramlist[-1].addItems(configitem[2:])
            else:
                self.paramlist.append(LineEdit(self))

            self.paramlabel[-1].setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.paramlabel[-1].setMinimumSize(QSize(140, 40))
            self.paramlabel[-1].setFont(font)

            self.paramlist[-1].setMinimumSize(QSize(160, 40))
            self.paramlist[-1].setSizePolicy(sizePolicy)
            if i + 1 - (paramnum+1)//2 <= 0:
                self.inputLayout.addWidget(self.paramlabel[-1] , i, 0)
                self.inputLayout.addWidget(self.paramlist[-1] , i , 1)
            else:
                self.inputLayout.addWidget(self.paramlabel[-1] ,i-(paramnum+1)//2 , 2)
                self.inputLayout.addWidget(self.paramlist[-1] , i-(paramnum+1)//2 , 3)

        # coresvp button
        if self.coresvp_enabled:
            self.coresvp_label = QLabel("仅Core-SVP" , self)
            self.coresvp_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.coresvp_label.setMinimumSize(QSize(140, 40))
            self.coresvp_label.setFont(font)
            self.coresvp_button = SwitchButton(self)
            self.coresvp_button.setOffText("")
            self.coresvp_button.setOnText("")
            self.inputLayout.addWidget(self.coresvp_button , (paramnum+1) // 2 , 1)
            self.inputLayout.addWidget(self.coresvp_label , (paramnum+1) // 2 , 0)


        self.inputLayout.addWidget(QLabel("") , 0 , 4)
        # if paramnum < 9:
        #     for i in range((paramnum+1)//2 , 5):
        #         self.inputLayout.addWidget(QLabel("") , i,0)
        self.inputLayout.setHorizontalSpacing(20)
        self.inputLayout.setVerticalSpacing(10)

    def logger(self , l):
        self.ResultBrowser.setText(l)
    def fin(self):
        self.running = 0
        self.estimateButton.setEnabled(1)
        self.recommandButton.setEnabled(1)
    def rec_data(self , datalist):
        for i in range(len(self.config)):
            if self.config[i][1] != str and datalist[i] != None:
                if self.config[i][1] == float:
                    self.paramlist[i].setText("{:.1f}".format(datalist[i]))
                else:
                    self.paramlist[i].setText(str(datalist[i]))
            
    def getdata(self):
        data = []
        for i in range(len(self.config)):
            if self.config[i][1] == int:
                if self.paramlist[i].text() == "":
                    data.append(None)
                elif self.paramlist[i].text().isdigit() == False or int(self.paramlist[i].text()) <= 0:
                    self.logger(self.config[i][0] + " must be a positive integer")
                    return None
                else:
                    data.append(int(self.paramlist[i].text()))
            elif self.config[i][1] == str:
                data.append(self.paramlist[i].currentText())
            elif self.config[i][1] == float:
                if self.paramlist[i].text() == "":
                    data.append(None)
                else:
                    try:
                        float(self.paramlist[i].text())
                    except:
                        self.logger(self.config[i][0]+"must be a rational number")
                        return None
                    if float(self.paramlist[i].text()) <= 0:
                        self.logger(self.config[i][0]+"must be a positive rational number")
                        return None
                    data.append(float(self.paramlist[i].text()))
        return data
    def estimate(self):
        if self.estclass == None:
            return 
        if self.running == 0:
            self.running = 1
            self.ResultBrowser.setText('')
            data = self.getdata()
            if data == None:
                self.fin()
                return 
            if self.coresvp_enabled:
                self.est = self.estclass(data , self.coresvp_button.isChecked())
            else:
                self.est = self.estclass(data , 1)
            self.est.log_sig.connect(self.logger)
            self.est.fin_sig.connect(self.fin)
            self.est.start()

            self.estimateButton.setDisabled(1)
            self.recommandButton.setDisabled(1)
    def recommand(self):
        if self.recclass == None:
            return 
        if self.running == 0:
            self.running = 1
            self.ResultBrowser.setText('')
            data = self.getdata()
            if data == None:
                self.fin()
                return 
            if self.coresvp_enabled:
                self.rec = self.recclass(data , self.coresvp_button.isChecked())
            else:
                self.rec = self.recclass(data , 1)
            self.rec.log_sig.connect(self.logger)
            self.rec.fin_sig.connect(self.fin)
            self.rec.rec_sig.connect(self.rec_data)
            self.estimateButton.setDisabled(1)
            self.recommandButton.setDisabled(1)
            self.rec.start()

            
class BasicThread(QThread):
    log_sig = pyqtSignal(str)
    fin_sig = pyqtSignal()
    def __init__(self , datalist , coresvp):
        super().__init__()
        self.datalist = datalist
        self.coresvp = coresvp
    def run(self):
        res = self.func(self.datalist)

        self.log_sig.emit(res)
        self.fin_sig.emit()

