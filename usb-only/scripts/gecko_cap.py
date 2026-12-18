import socket, sys, time
out = open(sys.argv[1], 'wb'); end = time.time() + float(sys.argv[2])
while time.time() < end:
    try:
        s = socket.create_connection(('127.0.0.1', 55020), timeout=1)
    except OSError:
        time.sleep(0.2); continue
    s.settimeout(1)
    while time.time() < end:
        try:
            b = s.recv(4096)
            if not b: break
            out.write(b); out.flush()
        except socket.timeout: pass
        except OSError: break
    out.write(b'\n--reconnect--\n')
