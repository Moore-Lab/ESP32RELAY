import sys
from PyQt5.QtWidgets import QApplication, QWidget, QPushButton, QVBoxLayout, QLabel, QComboBox, QLineEdit, QMessageBox
from relay_api import RelayController

class RelayGUI(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('ESP32 Relay Controller')
        self.ctl = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        self.mode_box = QComboBox()
        self.mode_box.addItems(['tcp', 'serial'])
        layout.addWidget(QLabel('Mode:'))
        layout.addWidget(self.mode_box)
        self.addr_input = QLineEdit()
        self.addr_input.setPlaceholderText('IP address or Serial port')
        layout.addWidget(self.addr_input)
        self.connect_btn = QPushButton('Connect')
        self.connect_btn.clicked.connect(self.connect)
        layout.addWidget(self.connect_btn)
        self.status_label = QLabel('Not connected')
        layout.addWidget(self.status_label)
        self.r1_on = QPushButton('Relay 1 ON')
        self.r1_off = QPushButton('Relay 1 OFF')
        self.r2_on = QPushButton('Relay 2 ON')
        self.r2_off = QPushButton('Relay 2 OFF')
        self.status_btn = QPushButton('Status')
        for btn in [self.r1_on, self.r1_off, self.r2_on, self.r2_off, self.status_btn]:
            btn.setEnabled(False)
            layout.addWidget(btn)
        self.r1_on.clicked.connect(lambda: self.send('relay1on'))
        self.r1_off.clicked.connect(lambda: self.send('relay1off'))
        self.r2_on.clicked.connect(lambda: self.send('relay2on'))
        self.r2_off.clicked.connect(lambda: self.send('relay2off'))
        self.status_btn.clicked.connect(lambda: self.send('status'))
        self.setLayout(layout)

    def connect(self):
        mode = self.mode_box.currentText()
        addr = self.addr_input.text().strip()
        try:
            if self.ctl:
                self.ctl.close()
            if mode == 'tcp':
                self.ctl = RelayController('tcp', address=addr)
            else:
                self.ctl = RelayController('serial', serial_port=addr)
            self.ctl.connect()
            self.status_label.setText('Connected')
            for btn in [self.r1_on, self.r1_off, self.r2_on, self.r2_off, self.status_btn]:
                btn.setEnabled(True)
        except Exception as e:
            QMessageBox.critical(self, 'Error', str(e))
            self.status_label.setText('Not connected')

    def send(self, cmd):
        try:
            if cmd == 'relay1on':
                resp = self.ctl.relay1(True)
            elif cmd == 'relay1off':
                resp = self.ctl.relay1(False)
            elif cmd == 'relay2on':
                resp = self.ctl.relay2(True)
            elif cmd == 'relay2off':
                resp = self.ctl.relay2(False)
            elif cmd == 'status':
                resp = self.ctl.status()
            else:
                resp = 'Unknown command'
            QMessageBox.information(self, 'Response', resp)
        except Exception as e:
            QMessageBox.critical(self, 'Error', str(e))

if __name__ == '__main__':
    app = QApplication(sys.argv)
    gui = RelayGUI()
    gui.show()
    sys.exit(app.exec_())
