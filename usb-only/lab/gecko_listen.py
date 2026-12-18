import socket, sys, time
out = open(sys.argv[1], 'wb'); end = time.time() + float(sys.argv[2])
while time.time() < end:
    try:
        s = socket.create_connection(('127.0.0.1', 55020), timeout=1)
    except OSError:
        time.sleep(0.5); continue
    s.settimeout(1)
    while time.time() < end:
        try:
            d = s.recv(65536)
            if not d: break
            out.write(d); out.flush()
        except socket.timeout:
            pass
        except OSError:
            break
