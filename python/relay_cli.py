import argparse
from relay_api import RelayController

def main():
    parser = argparse.ArgumentParser(description='ESP32 Relay CLI')
    parser.add_argument('--mode', choices=['tcp', 'serial'], required=True, help='Connection mode')
    parser.add_argument('--address', help='IP address for TCP mode')
    parser.add_argument('--port', type=int, default=3000, help='TCP port (default: 3000)')
    parser.add_argument('--serial-port', help='Serial port for serial mode (e.g., COM3 or /dev/ttyUSB0)')
    parser.add_argument('command', choices=['relay1on', 'relay1off', 'relay2on', 'relay2off', 'status'], help='Command to send')
    args = parser.parse_args()

    if args.mode == 'tcp' and not args.address:
        parser.error('--address required for tcp mode')
    if args.mode == 'serial' and not args.serial_port:
        parser.error('--serial-port required for serial mode')

    ctl = RelayController(
        mode=args.mode,
        address=args.address,
        port=args.port,
        serial_port=args.serial_port
    )
    ctl.connect()
    try:
        if args.command == 'relay1on':
            print(ctl.relay1(True))
        elif args.command == 'relay1off':
            print(ctl.relay1(False))
        elif args.command == 'relay2on':
            print(ctl.relay2(True))
        elif args.command == 'relay2off':
            print(ctl.relay2(False))
        elif args.command == 'status':
            print(ctl.status())
    finally:
        ctl.close()

if __name__ == '__main__':
    main()
