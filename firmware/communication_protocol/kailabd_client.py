"""Windows: py -m pip install pyserial; py kailabd_client.py COM5 --help."""
import argparse
import time


def exchange(port, command, until, timeout=3):
    port.write((command + '\n').encode('ascii'))
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        line = port.readline().decode('ascii', errors='replace').strip()
        if line:
            print(line)
            if line.startswith(until):
                return line
    raise TimeoutError(command + ': no matching response')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('port')
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--suite', action='store_true')
    modes.add_argument('--sort', type=int, choices=range(1, 5))
    modes.add_argument('--stop', action='store_true')
    modes.add_argument('--drop', action='store_true', help='stop heartbeats during a virtual job')
    args = parser.parse_args()
    import serial
    with serial.Serial(args.port, 115200, timeout=.03, write_timeout=1) as port:
        time.sleep(2)
        status = exchange(port, 'STATUS', 'STATUS ')
        if args.suite:
            exchange(port, 'RUN', 'TESTS_END', 20)
        elif args.stop:
            exchange(port, 'STOP', 'STOPPED')
        elif args.sort or args.drop:
            token = exchange(port, 'RESET ' + status.split()[1], 'RESET_OK ').split()[1]
            exchange(port, 'PING ' + token, 'PONG')
            port.write(f'SORT {token} 1 {args.sort or 3}\n'.encode('ascii'))
            deadline = time.monotonic() + 4
            next_ping = time.monotonic() + .1
            while time.monotonic() < deadline:
                now = time.monotonic()
                if not args.drop and now >= next_ping:
                    port.write(f'PING {token}\n'.encode('ascii'))
                    next_ping = now + .1
                line = port.readline().decode('ascii', errors='replace').strip()
                if line:
                    print(line)
                if line.startswith('RESULT 1 '):
                    return
            raise TimeoutError('No result: delivery unknown. Do not replay.')


if __name__ == '__main__':
    main()
