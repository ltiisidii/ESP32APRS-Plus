# Parse "tcpdump -tt -nn -S" text: data segments client->server, retransmissions, server ACK delay.
import sys, re
for m in ["2w-nagle","1w-nagle","2w-nodelay","1w-nodelay"]:
    lines=open(f"{sys.argv[1]}/{m}.txt").read().splitlines()
    data=0; seen=set(); retx=0; pend={}; ackd=[]; small=0
    for l in lines:
        t=float(l.split()[0])
        cli_to_srv = ".14580:" in l and "> " in l and l.split(" > ")[1].split(":")[0].endswith(".14580")
        mseq=re.search(r"seq (\d+):(\d+)",l); mack=re.search(r"ack (\d+)",l); mlen=re.search(r"length (\d+)",l)
        if cli_to_srv and mseq and int(mlen.group(1))>0:
            a,b=int(mseq.group(1)),int(mseq.group(2))
            if (a,b) in seen: retx+=1
            seen.add((a,b)); data+=1; pend[b]=t
            if b-a<=2: small+=1
        elif not cli_to_srv and mack:
            ak=int(mack.group(1))
            for e in [e for e in pend if e<=ak]:
                ackd.append((t-pend.pop(e))*1000)
    ackd.sort()
    q=lambda p: ackd[int((len(ackd)-1)*p)]
    print(f"{m:11s} data_segs={data:4d} crlf_only_segs={small:3d} retrans={retx} srv_ack_delay p50={q(.5):5.1f} p95={q(.95):5.1f} max={ackd[-1]:5.1f} ms (n={len(ackd)})")
