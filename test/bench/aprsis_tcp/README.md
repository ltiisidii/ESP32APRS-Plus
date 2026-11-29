# APRS-IS TCP latency bench

Measures how the way a gated line is written to the APRS-IS socket changes the time until
the server has the complete line. It runs a stand-in aprsc server and a client in two Linux
containers, with `netem` adding 12 ms each way (24 ms RTT, the RTT measured from the
LU4YYY-10 LAN to soam.aprs2.net on 2026-11-29). It sends nothing to the real APRS-IS.

Modes (client.py):

| mode         | writes per line        | Nagle |
|--------------|------------------------|-------|
| `2w-nagle`   | line, then `\r\n`      | on    | <- firmware up to v1.8d (`aprsIsSendLine`)
| `1w-nagle`   | `line\r\n`             | on    |
| `2w-nodelay` | line, then `\r\n`      | off   |
| `1w-nodelay` | `line\r\n`             | off   |

Traffic pattern: single lines 300-700 ms apart; every 5th event is a burst of two lines
5 ms apart (a packet plus its digipeated copy, or two stations back to back).

Latency = time from the client's first `send()` to the server's `recv()` that completes the
line. Both containers share the Docker VM clock, so no clock sync is needed.

## Run (Git Bash on Windows, Docker Desktop running)

```sh
cd test/bench/aprsis_tcp
docker build -t tcpbench .
mkdir -p out
export MSYS_NO_PATHCONV=1 BW="$(cygpath -w "$PWD")"
for m in 2w-nagle 1w-nagle 2w-nodelay 1w-nodelay; do sh run.sh $m 300 & done; wait
python -I lat.py out
docker run --rm -v "$BW:/b" tcpbench sh -c 'for m in 2w-nagle 1w-nagle 2w-nodelay 1w-nodelay; do tcpdump -r out/$m.pcap -tt -nn -S > out/$m.txt; done'
python -I pcap.py out
```

On Linux/macOS drop the `MSYS_NO_PATHCONV`/`cygpath` part and use `BW="$PWD"`.

## Limits

- The client is the Linux TCP stack, not lwIP on the ESP32. Both hold a small segment while
  an earlier small segment is unacknowledged (Nagle), so the effect is the same in kind; the
  ESP32 numbers must still be measured on a test board (see docs/audit-2026-11.md, phase B).
- The stand-in server sends nothing after login. A real aprsc also sends the filtered feed
  and a keepalive every ~20 s; piggybacked ACKs can then hide or shift part of the delay.
- Linux re-enters quick-ACK after an idle gap, so most ACKs here were immediate; a server in
  delayed-ACK mode adds 40 ms (seen in the tail) or up to 200 ms (other stacks).
