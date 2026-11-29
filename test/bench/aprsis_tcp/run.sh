#!/bin/sh
# run one mode: server + client containers, 12 ms netem each way (RTT 24 ms like soam.aprs2.net here)
M=$1; N=$2
docker network create bench-$M >/dev/null 2>&1
docker run -d --rm --name srv-$M --network bench-$M --cap-add NET_ADMIN -v "$BW:/b" tcpbench sh -c "tc qdisc add dev eth0 root netem delay 12ms; tcpdump -U -i eth0 -tt -nn -w /b/out/$M.pcap tcp port 14580 & sleep 1; python server.py 14580 /b/out/$M.srv; sleep 1; kill %1" >/dev/null
sleep 3
docker run --rm --name cli-$M --network bench-$M --cap-add NET_ADMIN -v "$BW:/b" tcpbench sh -c "tc qdisc add dev eth0 root netem delay 12ms; python client.py srv-$M 14580 $M $N /b/out/$M.cli"
sleep 3; docker stop srv-$M >/dev/null 2>&1; docker network rm bench-$M >/dev/null
