# coding:utf-8
import sys
from PyQt5.QtCore import Qt

from qfluentwidgets import NavigationInterface, NavigationItemPosition
from qfluentwidgets import FluentIcon as FIF
from PyQt5.QtWidgets import QApplication, QStackedWidget
from qframelesswindow import FramelessWindow
from config import *
from BasicWidget import *
from LWEWidget import *
from SISWidget import *
from LWRWidget import *
from NTRUWidget import *
class Window(FramelessWindow):

    def __init__(self):
        super().__init__()
        self.hBoxLayout = QHBoxLayout(self)
        self.navigationInterface = NavigationInterface(self, showMenuButton=True)
        self.stackWidget = QStackedWidget(self)
        self.navigationInterface.setExpandWidth(200)
        self.navigationInterface.setCollapsible(False)
        
        # create sub interface
        self.TitleInterface = TitleWidget("hardness estimater of lattice-based problems", self)
        self.LWEInterface = LWEWidget(parent=self)
        self.SISInterface = SISWidget(parent=self)
        self.LWRInterface = LWRWidget(parent=self)
        self.NTRUInterface = BasicWidget(NTRUconf , est = NTRU_est , rec = NTRU_rec , parent = self)
        # initialize layout
        self.initLayout()

        # add items to navigation interface
        self.initNavigation()

        self.initWindow()
    
    def initLayout(self):
        self.hBoxLayout.setSpacing(0)
        self.hBoxLayout.setContentsMargins(0, self.titleBar.height(), 0, 0)
        self.hBoxLayout.addWidget(self.navigationInterface)
        self.hBoxLayout.addWidget(self.stackWidget)
        self.hBoxLayout.setStretchFactor(self.stackWidget, 1)

    def initNavigation(self):
        # enable acrylic effect
        # self.navigationInterface.setAcrylicEnabled(True)
        self.stackWidget.addWidget(self.TitleInterface)
        self.addSubInterface(self.LWEInterface , FIF.VPN , "LWE")
        self.addSubInterface(self.SISInterface , FIF.UPDATE , "SIS")
        self.addSubInterface(self.LWRInterface , FIF.ALBUM , "LWR")
        self.addSubInterface(self.NTRUInterface , FIF.QUICK_NOTE , "NTRU")
        # self.addSubInterface(self.albumInterface, FIF.UPDATE, 'Albums', position=NavigationItemPosition.SCROLL , route = False)
        # self.addSubInterface(self.albumInterface1, FIF.ALBUM, 'Album 1', parent=self.albumInterface)
        # self.addSubInterface(self.albumInterface1_1, FIF.ALBUM, 'Album 1.1', parent=self.albumInterface1)
        # self.addSubInterface(self.albumInterface2, FIF.ALBUM, 'Album 2', parent=self.albumInterface)

        # self.addSubInterface(self.folderInterface, FIF.QUICK_NOTE, 'Folder library', position=NavigationItemPosition.SCROLL)


        # self.stackWidget.currentChanged.connect(self.onCurrentInterfaceChanged)
        self.stackWidget.setCurrentIndex(0)

        # always expand
        # self.navigationInterface.setCollapsible(False)

    def initWindow(self):
        
        self.resize(1000, 800)
        self.titleBar.setAttribute(Qt.WA_StyledBackground)

        desktop = QApplication.desktop().availableGeometry()
        w, h = desktop.width(), desktop.height()
        self.move(w//2 - self.width()//2, h//2 - self.height()//2)
        self.setQss()

    def addRoute(self ,routeKey, icon , text:str , position = NavigationItemPosition.SCROLL,parent = None):
        self.navigationInterface.addItem(
            routeKey=routeKey,
            icon=icon,
            text=text,
            position=position,
            parentRouteKey=parent.objectName() if parent else None
        )

    def addSubInterface(self, interface, icon, text: str, position=NavigationItemPosition.SCROLL, route =True,parent=None):
        """ add sub interface """
        self.stackWidget.addWidget(interface)
        tempf = lambda: self.stackWidget.setCurrentWidget(interface)
        if route == False:
            tempf = lambda: None
        
        self.navigationInterface.addItem(
            routeKey=interface.objectName(),
            icon=icon,
            text=text,
            onClick=tempf,
            position=position,
            tooltip=text,
            parentRouteKey=parent
        )
    def setQss(self):
        with open(f'./demo.qss', encoding='utf-8') as f:
            self.setStyleSheet(f.read())

if __name__ == '__main__':
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps)

    app = QApplication(sys.argv)
    w = Window()
    w.show()
    app.exec_()