# Minimal aprsc stand-in: accepts one client, reads lines, logs the time each line is complete.
# Sends nothing after the greeting/login reply (worst case for delayed ACK, like an idle aprsc feed).
import socket, sys, time
port = int(sys.argv[1]); out = open(sys.argv[2], "w")
s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(("0.0.0.0", port)); s.listen(1)
c, _ = s.accept()
c.sendall(b"# aprsc test\r\n")
buf = b""; logged_in = False
while True:
    d = c.recv(4096)
    if not d: break
    t = time.time()
    buf += d
    while b"\r\n" in buf:
        line, buf = buf.split(b"\r\n", 1)
        if not logged_in:
            logged_in = True; c.sendall(b"# logresp TEST verified\r\n"); continue
        out.write("%s %.6f\n" % (line.split(b" ", 1)[0].decode(), t)); out.flush()
