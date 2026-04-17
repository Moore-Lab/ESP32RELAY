import socket
import serial
import time

class RelayController:
    def __init__(self, mode, address=None, port=3000, serial_port=None, baudrate=115200, timeout=2):
        self.mode = mode
        if mode == 'tcp':
            self.address = address
            self.port = port
            self.sock = None
        elif mode == 'serial':
            self.serial_port = serial_port
            self.baudrate = baudrate
            self.timeout = timeout
            self.ser = None
        else:
            raise ValueError('mode must be "tcp" or "serial"')

    def connect(self):
        if self.mode == 'tcp':
            self.sock = socket.create_connection((self.address, self.port), timeout=3)
            # Read greeting
            time.sleep(0.2)
            if self.sock.recv(1024):
                pass
        elif self.mode == 'serial':
            self.ser = serial.Serial(self.serial_port, self.baudrate, timeout=self.timeout)
            # Wait for greeting
            time.sleep(0.5)
            if self.ser.in_waiting:
                self.ser.read(self.ser.in_waiting)

    def send_command(self, cmd):
        cmd = cmd.strip() + '\n'
        if self.mode == 'tcp':
            self.sock.sendall(cmd.encode())
            return self.sock.recv(1024).decode(errors='ignore')
        elif self.mode == 'serial':
            self.ser.write(cmd.encode())
            time.sleep(0.1)
            resp = b''
            while self.ser.in_waiting:
                resp += self.ser.readline()
            return resp.decode(errors='ignore')

    def close(self):
        if self.mode == 'tcp' and self.sock:
            self.sock.close()
        elif self.mode == 'serial' and self.ser:
            self.ser.close()

    def relay1(self, state):
        return self.send_command(f'RELAY1 {"ON" if state else "OFF"}')

    def relay2(self, state):
        return self.send_command(f'RELAY2 {"ON" if state else "OFF"}')

    def status(self):
        return self.send_command('STATUS')
