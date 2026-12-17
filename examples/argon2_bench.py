"""The workloads of examples/argon2_bench.tuo, timed in Python — with hashlib
for BLAKE2b, with argon2-cffi (the reference C implementation, what passlib
calls) for Argon2, and with the backend's own `hash_password` and
`verify_password` from app/api/auth_utils.py.

    ../shallowflaws/.venv/bin/python examples/argon2_bench.py

Same inputs, same output: per workload the best of several batches, in
microseconds per operation, and a check of the result to compare with the
port's.

libargon2 runs one thread per lane, so at p=4 argon2-cffi and passlib use
four cores where the port uses one. Each Argon2 line is therefore timed
twice in C: as argon2-cffi calls it (threads = lanes), and through
`argon2.low_level.core` with a single thread — the like-for-like number.
"""

import base64
import hashlib
import importlib.util
import os
import platform
import sys
import time
from importlib.metadata import version

from argon2.low_level import ARGON2_VERSION, Type, core, error_to_str, ffi, hash_secret_raw

here = os.path.dirname(os.path.abspath(__file__))

# The PHC string app/api/auth_utils.py's hash_password("testpassword")
# returned on 2026-09-14 — the one examples/argon2.tuo verifies.
BACKEND_HASH = (
    "$argon2id$v=19$m=65536,t=3,p=4$LSVEyHlPKeX8H6MUAqAUgg"
    "$Oi3eSjP4fdW0xxgFUTTwmAy9JeDc6J2v6DnyGRazITI"
)


def best(fn, batch, reps):
    out, t = None, float("inf")
    for _ in range(reps):
        t0 = time.perf_counter_ns()
        for _ in range(batch):
            out = fn()
        t = min(t, time.perf_counter_ns() - t0)
    return t / batch / 1000.0, out


def report(name, micros, chk):
    print("%s\t%.2f\t%s" % (name, micros, chk))


def raw(password, salt, t, m, p, threads, secret=b"", ad=b""):
    """Argon2id through libargon2's argon2_ctx, with the thread count free."""
    out = ffi.new("uint8_t[]", 32)
    pwd = ffi.new("uint8_t[]", password)
    slt = ffi.new("uint8_t[]", salt)
    sec = ffi.new("uint8_t[]", secret) if secret else ffi.NULL
    dat = ffi.new("uint8_t[]", ad) if ad else ffi.NULL
    ctx = ffi.new(
        "argon2_context *",
        {
            "out": out,
            "outlen": 32,
            "pwd": pwd,
            "pwdlen": len(password),
            "salt": slt,
            "saltlen": len(salt),
            "secret": sec,
            "secretlen": len(secret),
            "ad": dat,
            "adlen": len(ad),
            "t_cost": t,
            "m_cost": m,
            "lanes": p,
            "threads": threads,
            "version": ARGON2_VERSION,
            "allocate_cbk": ffi.NULL,
            "free_cbk": ffi.NULL,
            "flags": 0,
        },
    )
    rv = core(ctx, Type.ID.value)
    if rv != 0:
        raise RuntimeError(error_to_str(rv))
    return bytes(ffi.buffer(out, 32))


def main():
    for n, batch in ((64, 10000), (1024, 2000)):
        msg = bytes(i & 255 for i in range(n))
        t, out = best(lambda: hashlib.blake2b(msg, digest_size=64).digest(), batch, 7)
        label = "64 bytes" if n == 64 else "1 KiB"
        report("blake2b-512, %s (hashlib)" % label, t, out.hex())

    pw, salt = b"password", b"somesalt"
    t, out = best(lambda: hash_secret_raw(pw, salt, 1, 8, 1, 32, Type.ID), 200, 7)
    report("argon2id, 8 KiB, t=1, p=1 (argon2-cffi)", t, out.hex())

    rfc = (b"\x01" * 32, b"\x02" * 16)
    rfc_extra = {"secret": b"\x03" * 8, "ad": b"\x04" * 12}
    label = "argon2id, RFC 9106 §5.3 (32 KiB, t=3, p=4)"
    t, out = best(lambda: raw(*rfc, 3, 32, 4, 4, **rfc_extra), 50, 7)
    report(label + " (C, 4 threads)", t, out.hex())
    t, out = best(lambda: raw(*rfc, 3, 32, 4, 1, **rfc_extra), 50, 7)
    report(label + " (C, 1 thread)", t, out.hex())

    label = "argon2id, 1 MiB, t=3, p=4"
    t, out = best(lambda: hash_secret_raw(pw, salt, 3, 1024, 4, 32, Type.ID), 1, 5)
    report(label + " (argon2-cffi, 4 threads)", t, out.hex())
    t, out = best(lambda: raw(pw, salt, 3, 1024, 4, 1), 1, 5)
    report(label + " (C, 1 thread)", t, out.hex())

    backend = os.path.join(here, "..", "..", "shallowflaws", "app", "api", "auth_utils.py")
    spec = importlib.util.spec_from_file_location("auth_utils", backend)
    auth = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(auth)

    # hash_password draws its own salt, so the check is the backend's
    # stored string re-derived under that salt with the same pre-hash.
    prehash = hashlib.sha256(b"testpassword").hexdigest().encode()
    backend_salt = base64.b64decode("LSVEyHlPKeX8H6MUAqAUgg==")

    def phc(tag):
        b64 = base64.b64encode(tag).decode().rstrip("=")
        return "$argon2id$v=19$m=65536,t=3,p=4$LSVEyHlPKeX8H6MUAqAUgg$" + b64

    label = "hash_password, 64 MiB, t=3, p=4"
    t, out = best(lambda: auth.hash_password("testpassword"), 1, 3)
    report(label + " (auth_utils, passlib, 4 threads)", t, "(own salt) " + out[:31])
    t, out = best(lambda: raw(prehash, backend_salt, 3, 65536, 4, 1), 1, 3)
    report(label + " (C, 1 thread)", t, phc(out))

    label = "verify_password, 64 MiB, t=3, p=4"
    t, out = best(lambda: auth.verify_password("testpassword", BACKEND_HASH), 1, 3)
    report(label + " (auth_utils, passlib, 4 threads)", t, out)

    print(
        "argon2-cffi %s, CPython %s, %s" % (version("argon2-cffi"), sys.version.split()[0], platform.machine()),
        file=sys.stderr,
    )


main()
