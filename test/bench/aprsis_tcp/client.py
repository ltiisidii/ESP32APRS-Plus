# Sends synthetic TNC2 lines in one of four modes; logs the time of the first write of each line.
# mode: 2w-nagle, 1w-nagle, 2w-nodelay, 1w-nodelay. Pattern: single lines 300-700 ms apart, and
# every 5th event is a burst of 2 lines 5 ms apart (like a digipeated copy arriving right after).
import socket, sys, time, random
host, port, mode, n, out = sys.argv[1], int(sys.argv[2]), sys.argv[3], int(sys.argv[4]), open(sys.argv[5], "w")
random.seed(1)
s = socket.create_connection((host, port))
s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1 if "nodelay" in mode else 0)
s.recv(100); s.sendall(b"user TEST pass -1 vers bench 1\r\n"); s.recv(100)
time.sleep(1)
body = b"LU0XXX-9>APE32A,WIDE1-1,qAR,LU0XXX-10:!4045.59S/07139.07W>test packet for latency bench 0123456789"
seq = 0
def send(seq):
    line = b"%06d " % seq + body
    t = time.time()
    if mode.startswith("2w"):
        s.send(line); s.send(b"\r\n")
    else:
        s.send(line + b"\r\n")
    out.write("%06d %.6f %d\n" % (seq, t, burst)); out.flush()
for i in range(n):
    burst = 1 if i % 5 == 4 else 0
    send(seq); seq += 1
    if burst:
        time.sleep(0.005); send(seq); seq += 1
    time.sleep(random.uniform(0.3, 0.7))
time.sleep(1); s.close()
