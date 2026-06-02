from enum import Enum
from PyQt5 import QtWidgets, QtCore, QtGui


class Style(Enum):
    WHITE = 1
    BLACK = 2
    ZAMAY = 3


class Ui_MainWindow(object):
    def setupUi(self, MainWindow, initial_style=Style.WHITE):
        self.MainWindow = MainWindow
        self.current_style = initial_style
        self.MainWindow.setObjectName("MainWindow")
        self.MainWindow.resize(700, 700)

        self.base_stylesheet = """
                    QPushButton {
                        border: none;
                        padding: 8px 16px;
                        font-size: 14px;
                        border-radius: 4px;
                    }
                    QPushButton:hover {
                        background-color: #45a049;
                    }
                    QPushButton#bonusButton:hover {
                        background-color: #F57C00;
                    }
                    QLCDNumber {
                        border: 2px solid #555;
                        border-radius: 5px;
                        padding: 2px;
                    }
                    QTableView {
                        gridline-color: #888;
                        border: 2px solid #555;
                        border-radius: 5px;
                    }
                    QLabel.scoreLabel, QLabel.timerLabel {
                        font-size: 16px;
                        font-weight: bold;
                        padding: 5px 10px;
                        border-radius: 4px;
                        text-align: center;
                    }
                """

        theme_stylesheet = """
                        QMainWindow {
                            background-color: #f0f0f0;
                        }
                        QPushButton {
                            background-color: #4CAF50;
                            color: white;
                        }
                        QPushButton#bonusButton {
                            background-color: #FF9800;
                            color: white;
                        }
                        QLCDNumber {
                            background-color: white;
                            color: black;
                        }
                        QTableView {
                            background-color: #e0e0e0;
                        }
                        QLabel {
                            color: black;
                        }
                        QLabel.scoreLabel, QLabel.timerLabel {
                            background-color: rgba(255, 255, 255, 0.7);
                            border: 1px solid #4CAF50;
                            color: #2E7D32;
                        }
                    """
        self.MainWindow.setStyleSheet(self.base_stylesheet + theme_stylesheet)

        self.centralwidget = QtWidgets.QWidget(self.MainWindow)
        self.centralwidget.setObjectName("centralwidget")

        self.mainVerticalLayout = QtWidgets.QVBoxLayout(self.centralwidget)
        self.mainVerticalLayout.setContentsMargins(20, 20, 20, 20)
        self.mainVerticalLayout.setSpacing(15)

        self.topPanel = QtWidgets.QHBoxLayout()

        self.timerLayout = QtWidgets.QHBoxLayout()
        self.timeLcdNumber = QtWidgets.QLCDNumber()
        self.timeLcdNumber.setDigitCount(5)
        self.timeLcdNumber.setMinimumSize(50, 40)
        self.timeLcdNumber.setMaximumSize(200, 40)
        self.timerLayout.addWidget(self.timeLcdNumber)
        self.topPanel.addLayout(self.timerLayout, QtCore.Qt.AlignLeft)

        self.topPanel.addStretch()

        self.PauseButton = QtWidgets.QPushButton("Пауза")
        self.PauseButton.setMinimumSize(200, 40)
        self.topPanel.addWidget(self.PauseButton, 0, QtCore.Qt.AlignRight)

        self.mainVerticalLayout.addLayout(self.topPanel)

        self.gameFieldContainer = QtWidgets.QWidget()
        self.gameFieldLayout = QtWidgets.QHBoxLayout(self.gameFieldContainer)
        self.gameFieldLayout.setContentsMargins(0, 0, 0, 0)

        self.gameFieldTableView = QtWidgets.QTableView()
        self.gameFieldTableView.setMinimumSize(634, 559)
        self.gameFieldTableView.horizontalHeader().setVisible(False)
        self.gameFieldTableView.horizontalHeader().setDefaultSectionSize(30)
        self.gameFieldTableView.verticalHeader().setVisible(False)
        self.gameFieldTableView.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)

        self.gameFieldLayout.addWidget(self.gameFieldTableView, 0, QtCore.Qt.AlignCenter)
        self.mainVerticalLayout.addWidget(self.gameFieldContainer, 1)

        self.bottomPanel = QtWidgets.QHBoxLayout()

        self.scoreLayout = QtWidgets.QHBoxLayout()
        self.scoreLcdNumber = QtWidgets.QLCDNumber()
        self.scoreLcdNumber.setDigitCount(5)
        self.scoreLcdNumber.setMinimumSize(50, 40)
        self.scoreLcdNumber.setMaximumSize(200, 40)
        self.scoreLayout.addWidget(self.scoreLcdNumber)
        self.bottomPanel.addLayout(self.scoreLayout, QtCore.Qt.AlignLeft)

        self.bottomPanel.addStretch()

        self.bonusButton = QtWidgets.QPushButton("Использовать бонус")
        self.bonusButton.setObjectName("bonusButton")
        self.bonusButton.setMinimumSize(200, 40)
        self.bottomPanel.addWidget(self.bonusButton, 0, QtCore.Qt.AlignRight)

        self.mainVerticalLayout.addLayout(self.bottomPanel)

        self.MainWindow.setCentralWidget(self.centralwidget)

        icon = QtGui.QIcon("images/break.svg")
        self.MainWindow.setWindowIcon(icon)

        self.retranslateUi(self.MainWindow)
        QtCore.QMetaObject.connectSlotsByName(self.MainWindow)
        self.apply_style(initial_style)

    def apply_style(self, style: Style):
        self.current_style = style

        if style == Style.WHITE:
            self._apply_white_theme()
        elif style == Style.BLACK:
            self._apply_black_theme()
        elif style == Style.ZAMAY:
            self._apply_zamay_theme()

    def _apply_white_theme(self):
        theme_stylesheet = """
                        QDialog {
                            background-color: #f0f0f0;
                        }
                        QMainWindow {
                            background-color: #f0f0f0;
                        }
                        QPushButton {
                            background-color: #4CAF50;
                            color: white;
                        }
                        QPushButton#bonusButton {
                            background-color: #FF9800;
                            color: white;
                        }
                        QLCDNumber {
                            background-color: white;
                            color: black;
                        }
                        QTableView {
                            background-color: #e0e0e0;
                        }
                        QLabel {
                            color: black;
                        }
                        QLabel[text^="<href"] {
                            color: black;
                        }
                        QLabel.scoreLabel, QLabel.timerLabel {
                            background-color: rgba(255, 255, 255, 0.7);
                            border: 1px solid #4CAF50;
                            color: #2E7D32;
                        }
                    """
        self.MainWindow.setStyleSheet(self.base_stylesheet + theme_stylesheet)

    def _apply_black_theme(self):
        theme_stylesheet = """
                        QDialog {
                            background-color: #121212;
                        }
                        QMainWindow {
                            background-color: #121212;
                        }
                        QPushButton {
                            background-color: #4CAF50;
                            color: black;
                        }
                        QPushButton#bonusButton {
                            background-color: #FF9800;
                            color: black;
                        }
                        QLCDNumber {
                            background-color: black;
                            color: white;
                        }
                        QTableView {
                            background-color: #333333;
                        }
                        QLabel {
                            color: white;
                            font-weight: bold;
                            text-shadow: 1px 1px 2px black;
                        }
                        QLabel[text^="<href"] {
                            color: white;
                            font-weight: bold;
                            text-shadow: 1px 1px 2px black;
                        }
                        QLabel.scoreLabel, QLabel.timerLabel {
                            background-color: rgba(0, 0, 0, 0.7);
                            border: 1px solid #4CAF50;
                            color: #4CAF50;
                        }
                        #rules {
                            background-color: black;
                        }
                    """
        self.MainWindow.setStyleSheet(self.base_stylesheet + theme_stylesheet)

    def _apply_zamay_theme(self):
        self.MainWindow.setStyleSheet("""
                        QMainWindow {
                            background-image: url('images/zamay_bg4.jpg');
                            background-position: center;
                            background-repeat: no-repeat;
                            background-attachment: fixed;
                            background-size: contain;
                        }
                    """)
        theme_stylesheet = """
                        QDialog {
                            background-color: #300000;
                        }
                        QPushButton {
                            background-color: #8B0000;
                            color: black;
                            font-weight: bold;
                        }
                        QPushButton#bonusButton {
                            background-color: #B22222;
                            color: black;
                        }
                        QLCDNumber {
                            background-color: black;
                            color: #8B0000;
                        }
                        QTableView {
                            background-color: rgba(139, 0, 0, 0.3);
                        }
                        QLabel {
                            color: white;
                            font-weight: bold;
                            text-shadow: 1px 1px 2px black;
                        }
                        QLabel[text^="<href"] {
                            color: white;
                            font-weight: bold;
                            text-shadow: 1px 1px 2px black;
                        }
                        QLabel.scoreLabel, QLabel.timerLabel {
                            background-color: rgba(0, 0, 0, 0.7);
                            border: 1px solid #8B0000;
                        }
                        #rules {
                            background-color: #300000;
                        }
                        color: #FF4500;
                    }
                    """
        self.MainWindow.setStyleSheet(self.MainWindow.styleSheet() + self.base_stylesheet + theme_stylesheet)

    def retranslateUi(self, MainWindow):
        _translate = QtCore.QCoreApplication.translate
        MainWindow.setWindowTitle(_translate("MainWindow", "Супер-пупер игра"))
        self.PauseButton.setText(_translate("MainWindow", "Пауза"))
        self.bonusButton.setText(_translate("MainWindow", "Использовать бонус"))
