"""The workloads of examples/dns_bench.tuo, timed in Python — with dnspython
(2.8.0, what the backend's venv carried until October 2026) and with a
stdlib `struct` codec that walks the message exactly as the port does, so the
two Python lines separate "what the library costs" from "what Python costs".

    python -m venv .venv && .venv/bin/pip install dnspython==2.8.0
    .venv/bin/python examples/dns_bench.py

Same inputs, same output: per workload the best of several batches, in
nanoseconds per operation, and a check of the result to compare with the
port's. The live lines (a lookup against 1.1.1.1, and `socket.getaddrinfo`
for reference) need UDP to port 53 and are dominated by the network.
"""

import os
import socket
import struct
import sys
import time

import dns.flags
import dns.message
import dns.name
import dns.query
import dns.rcode
import dns.rdatatype
import dns.version

# www.apple.com A, as 1.1.1.1 answered it on 2026-10-03: three CNAMEs, then
# the A — every owner name and target compressed. examples/dns_bench.tuo
# carries the same hex.
APPLE = bytes.fromhex(
    "12348180000100040000000003777777056170706c6503636f6d0000010001c00c0005"
    "00010000011e001a0d7777772d6170706c652d636f6d0176076161706c696d67c016c0"
    "2b000500010000011e001b03777777056170706c6503636f6d07656467656b6579036e"
    "657400c051000500010000011e00190565363835380564736365390a616b616d616965"
    "646765c067c0780001000100000006000417d1d13d"
)
# The A record's owner: a pointer to a pointer — two hops to decode.
A_OWNER = 145
ID = 4660


def best(fn, batch, reps):
    out, t = None, float("inf")
    for _ in range(reps):
        t0 = time.perf_counter_ns()
        for _ in range(batch):
            out = fn()
        t = min(t, time.perf_counter_ns() - t0)
    return t / batch, out


def report(name, nanos, chk):
    print("%s\t%.1f\t%s" % (name, nanos, chk))


# --- The stdlib codec: the port's algorithm, line for line. -----------------


def build_query(qid, name):
    out = bytearray(struct.pack(">HHHHHH", qid, 0x0100, 1, 0, 0, 0))
    total = 1
    for label in name.rstrip(".").split("."):
        n = len(label)
        if n == 0 or n > 63:
            return None
        total += n + 1
        if total > 255:
            return None
        out.append(n)
        out += label.encode()
    out.append(0)
    out += struct.pack(">HH", 1, 1)
    return bytes(out)


def encoded_len(msg, at):
    i = at
    while True:
        if i >= len(msg):
            return None
        o = msg[i]
        if o & 0xC0 == 0xC0:
            return i + 2 - at if i + 2 <= len(msg) else None
        if o == 0:
            return i + 1 - at
        if o > 63:
            return None
        i += 1 + o


def decode_name(msg, at):
    out, i, hops, total, bound = [], at, 0, 0, at
    while True:
        if i >= len(msg):
            return None
        o = msg[i]
        if o & 0xC0 == 0xC0:
            if i + 2 > len(msg) or hops >= 16:
                return None
            target = ((o & 63) << 8) | msg[i + 1]
            if target >= bound:
                return None
            bound = i = target
            hops += 1
        elif o == 0:
            return ".".join(out)
        elif o > 63 or i + 1 + o > len(msg):
            return None
        else:
            total += o + 1
            if total > 255:
                return None
            out.append(msg[i + 1 : i + 1 + o].decode("latin-1"))
            i += 1 + o


def classify_first_a(msg, sent_id):
    if len(msg) < 12:
        return "server"
    qid, flags, qd, an = struct.unpack_from(">HHHH", msg)
    if qid != sent_id or not flags & 0x8000:
        return "server"
    if flags & 0x0200:
        return "truncated"
    rcode = flags & 15
    if rcode == 3:
        return "nxdomain"
    if rcode != 0:
        return "server"
    at = 12
    for _ in range(qd):
        n = encoded_len(msg, at)
        if n is None:
            return "server"
        at += n + 4
    for _ in range(an):
        n = encoded_len(msg, at)
        if n is None or at + n + 10 > len(msg):
            return "no address"
        f = at + n
        rtype, _, _, rdlen = struct.unpack_from(">HHIH", msg, f)
        if f + 10 + rdlen > len(msg):
            return "no address"
        if rtype == 1 and rdlen == 4:
            return "ok " + ".".join(str(b) for b in msg[f + 10 : f + 14])
        at = f + 10 + rdlen
    return "no address"


# --- The same three questions put to dnspython. ------------------------------


def dnspython_build(name):
    q = dns.message.make_query(name, "A")
    q.id = ID
    return q.to_wire()


def dnspython_classify_first_a(msg, sent_id):
    m = dns.message.from_wire(msg)
    if m.id != sent_id or not m.flags & dns.flags.QR:
        return "server"
    if m.flags & dns.flags.TC:
        return "truncated"
    if m.rcode() == dns.rcode.NXDOMAIN:
        return "nxdomain"
    if m.rcode() != dns.rcode.NOERROR:
        return "server"
    for rrset in m.answer:
        if rrset.rdtype == dns.rdatatype.A:
            return "ok " + rrset[0].address
    return "no address"


def dnspython_decode_name(msg, at):
    return dns.name.from_wire(msg, at)[0].to_text(omit_final_dot=True)


# --- Live. --------------------------------------------------------------------


def lookup_stdlib(server, name):
    qid = int.from_bytes(os.urandom(2), "big")
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.settimeout(2.0)
        s.sendto(build_query(qid, name), (server, 53))
        reply, _ = s.recvfrom(512)
    except OSError:
        return "unreachable"
    finally:
        s.close()
    v = classify_first_a(reply, qid)
    return "ok" if v.startswith("ok") else v


def lookup_dnspython(server, name):
    try:
        reply = dns.query.udp(dns.message.make_query(name, "A"), server, timeout=2.0)
    except Exception:
        return "unreachable"
    return "ok" if any(r.rdtype == dns.rdatatype.A for r in reply.answer) else "no address"


def lookup_getaddrinfo(name):
    try:
        socket.getaddrinfo(name, None, socket.AF_INET, socket.SOCK_STREAM)
    except OSError:
        return "unreachable"
    return "ok"


def main():
    name = "www.example.com"
    t, out = best(lambda: build_query(ID, name), 10000, 7)
    report("build query www.example.com A (stdlib)", t, out.hex())
    t, out = best(lambda: dnspython_build(name), 10000, 7)
    report("build query www.example.com A (dnspython)", t, out.hex())

    t, out = best(lambda: classify_first_a(APPLE, ID), 10000, 7)
    report("classify + first A, www.apple.com reply (stdlib)", t, out)
    t, out = best(lambda: dnspython_classify_first_a(APPLE, ID), 10000, 7)
    report("classify + first A, www.apple.com reply (dnspython)", t, out)

    t, out = best(lambda: decode_name(APPLE, A_OWNER), 10000, 7)
    report("decode name, two pointer hops (stdlib)", t, out)
    t, out = best(lambda: dnspython_decode_name(APPLE, A_OWNER), 10000, 7)
    report("decode name, two pointer hops (dnspython)", t, out)

    t, out = best(lambda: lookup_stdlib("1.1.1.1", "example.com"), 1, 10)
    report("live: lookup example.com via 1.1.1.1 (stdlib)", t, out)
    t, out = best(lambda: lookup_dnspython("1.1.1.1", "example.com"), 1, 10)
    report("live: lookup example.com via 1.1.1.1 (dnspython)", t, out)
    t, out = best(lambda: lookup_getaddrinfo("example.com"), 1, 10)
    report("live: getaddrinfo example.com (system resolver, cached)", t, out)
    print("dnspython %s, CPython %s" % (dns.version.version, sys.version.split()[0]), file=sys.stderr)


main()
