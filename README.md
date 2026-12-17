# tuonelang-python-tools

**The Python dependency surface of `shallowflaws/`, ported to
[tuonelang](../tuonelang)** — one library at a time, in the order the
[roadmap](ROADMAP.md) sets, each proven by colocated specs against its
published test vectors.

Nineteen ports so far:

| Port | Replaces | Proven by |
|---|---|---|
| **`dns`** — a stub resolver on the v0 UDP primitives | `socket.getaddrinfo` | 82 specs, and a live lookup against a public server |
| **`argon2`** — Argon2id/i/d, BLAKE2b, and the PHC string format | `passlib[argon2]` | 125 specs, RFC 9106's vectors, and a hash the Python backend itself wrote |
| **`redis`** — a RESP2 client, the commands Celery and slowapi use, `redis://` URLs | `redis` (under `celery[redis]` and `slowapi`) | 40 specs against bytes a Redis 7 server sent, and a 35-check live oracle |
| **`http`** — HTTP/1.1 framing, a client with redirects, a keep-alive server | `httpx`, `requests`, `uvicorn` (behind Caddy) | 107 specs against bytes Cloudflare and gunicorn sent, an 18-check loopback oracle, an 11-check live one |
| **`tls`** — a TLS 1.3 client on the catalog's `std::tls`, and `https://` in the HTTP client | the `ssl` module | RFC 8448's trace reproduced from the client's side, a 12-check loopback oracle against `std::tls`, an 8-check interop oracle against three OpenSSL servers, and live `https://` to Stripe, Sentry, and Cloudflare |
| **`x509`**, **`ec`**, **`rsa`** — certificate parsing, chain validation, a root store, ECDSA on P-256/P-384, RSA PKCS#1 v1.5 and PSS, SHA-384 | the `ssl` module's trust half (`certifi`, `cryptography`'s verifier) | 380 specs (RFC 6979 and a test PKI natively), a 27-check oracle over chains captured from Cloudflare, Sentry, and Stripe |
| **`sql`** — a typed query builder, DDL, Alembic's revision chain, SCRAM login, nested transactions, a connection pool | `sqlalchemy` (Core), `alembic`, `asyncpg`'s login | 34 specs, 117 statements compiled by SQLAlchemy 2.0 and Alembic 1.20 rebuilt byte for byte, RFC 7677, and a 51-check live oracle against PostgreSQL 18 |
| **`s3`** — SigV4 signing, the seven S3 calls the backend makes, presigned URLs, CRC-32 checksums | `boto3` (the R2 half) | 15 specs, 22 requests captured from boto3 1.43 reproduced byte for byte, and a 35-check live oracle against MinIO |
| **`log`** — `logging`'s records, levels, `%`-formatting, and the backend's two line formats | `logging` (as `app/main.py` configures it) | 4 specs, 7 records formatted as CPython 3.14 formats them |
| **`sentry`** — DSNs, scope with breadcrumbs and tags, message and error events, the envelope, the logging integration | `sentry-sdk` | 6 specs, 7 envelopes serialized by sentry-sdk 2.69 reproduced byte for byte, and a 12-check loopback oracle |
| **`dotenv`** — `.env` files read as python-dotenv reads them: quoting, escapes, `export`, comments, broken statements and the lines they are reported on, `${VAR:-default}` | `python-dotenv` | 6 specs, and 29 `.env` texts — among them the backend's three example files — read as python-dotenv 1.2.3 read them |
| **`settings`** — a `BaseSettings` class as data, bound to the environment and a `.env` file: aliases, `AliasChoices`, JSON lists, lax conversion, forbidden extras | `pydantic-settings` | 4 specs, and 33 instantiations of the backend's own 93-field `Settings` by pydantic-settings 2.15 reproduced byte for byte — dumps, errors, and messages |
| **`inflate`** — deflate and the zlib wrapper, with every zlib error | `zlib` (as `zipfile` and openpyxl use it) | 20 specs, and 82 streams — zlib's own, hand-built corners, and one per error — decompressed as zlib 1.2.12 decompresses them |
| **`zip`** — archives read as `zipfile` reads them: the end record and ZIP64, names, extra fields, every check `zf.read` makes | `zipfile` | 8 specs, and 54 archives from zipfile, Info-ZIP, `ditto`, and a byte-level builder opened and read alike, exceptions and all |
| **`ratelimit`** — `limits`' grammar, keys, and fixed window in memory and in Redis; slowapi's check, 429, and headers | `slowapi`, `limits` | 21 specs, 63 strings, 9 storage scripts, 16 Redis exchanges, and 103 requests through slowapi and FastAPI reproduced byte for byte, and a 14-check live oracle |
| **`jinja`** — the template engine: inheritance, `if`/`elif`/`else`, expressions with filters, autoescaping with `Markup`, Jinja's whitespace rules | `jinja2`, `markupsafe` | 9 specs, and 100 renders of the backend's 30 email templates by Jinja2 3.1.6 reproduced byte for byte |
| **`web`** — routing as Starlette does it, request models as data, Pydantic's lax validation, FastAPI's 422 body | `fastapi`, `pydantic`, `starlette`, `email-validator` (the request path) | 37 specs, and 107 responses captured from FastAPI 0.141 reproduced byte for byte — as a pure function, and again over a socket |
| **`numpy`** — n-dimensional arrays in bool, int64, float32, and float64: broadcasting, NEP 50 promotion, elementwise arithmetic, `where`, `clip`, `round`, sums in numpy's own order, extrema, stable sorting, `take` | `numpy` (the questionnaire's float32 math) | 66 specs, and 488 expressions evaluated by numpy 2.5.3 reproduced bit for bit — every element's IEEE pattern, every exception's text |
| **`celery`** — the job-queue engine: task states, `task_routes`, the eight-queue broker with ETAs and `acks_late`, retry policies, beat, workers on a thread pool, and a read-only monitoring API | `celery` (the engine; the broker is modelled in memory) | 57 specs, and a native oracle in which a pool of OS threads must reproduce the serial engine — see [docs/CELERY.md](docs/CELERY.md) |

```bash
./run-tests.sh          # front end, the specs, formatting, the native Argon2, X.509,
                        # settings, rate-limit, inflate, zip, numpy, and Celery oracles, and the
                        # HTTP, web, and TLS loopback oracles (no network)
./run-tests.sh --live   # also resolve real names over UDP, fetch from public HTTP servers,
                        # complete TLS 1.3 handshakes with three openssl s_server instances,
                        # fetch https:// from Stripe, Sentry, and Cloudflare, and drive the
                        # Redis client and the rate limiter against shallowflaws's
                        # docker compose redis on 6380,
                        # and the S3 client against its MinIO on 9000, post to a
                        # Sentry-shaped loopback receiver, and run the query layer
                        # against a throwaway PostgreSQL
```

Every port is pure tuonelang over the v0 core, with the catalog modules
it needs vendored as compiler inputs (see [Layout](#layout)). Nothing is
embedded in the runtime.

---

## `argon2` — password hashing

`shallowflaws` stores every password as
`$argon2id$v=19$m=65536,t=3,p=4$<salt>$<tag>`, written by passlib over a
SHA-256 pre-hash of the password. This port produces and verifies exactly
those strings. The proof that matters is the last line of the native oracle:

```
ok    shallowflaws hash_password("testpassword") verifies at m=65536, t=3, p=4
```

That hash was produced by `app/api/auth_utils.py` on 2026-09-14, salt and
all, and `argon2::password::verify` accepts it — and rejects a
one-character variation — at the production memory cost, in about a second
per verify as `run-tests.sh` builds it, and 0.13 s with `tuo --release`
(see [Speed](#speed)).

### Status

| Layer | State |
|---|---|
| `argon2::word` — 64-bit words on a trapping signed `Int` | ✅ proven |
| `argon2::blake2b` — BLAKE2b, RFC 7693 | ✅ proven against RFC 7693 and `hashlib` |
| `argon2::hprime` — the variable-length hash H' | ✅ proven |
| `argon2::block` — the 1024-byte block and compression function G | ✅ proven |
| `argon2::index` — the reference-block rules, all three variants | ✅ proven, window by window |
| `argon2::hash` — the Argon2 operation | ✅ proven; RFC 9106 §5 asserted natively |
| `argon2::phc` — the `$argon2id$…` string, encode/decode/verify | ✅ proven byte-for-byte against argon2-cffi |
| `argon2::password` — the backend's pre-hash pipeline | ✅ proven; the backend's own hash asserted natively |

### The 64-bit problem

Argon2 and BLAKE2b are defined over unsigned 64-bit words with wrapping
addition. tuonelang's `Int` is a signed i64 whose `+` and `*` **trap** on
overflow (ADR-0026), and whose `>>` is arithmetic. A word with its top bit
set is simply a negative `Int` holding the right pattern, and `as U64` keeps
that pattern in every engine. So a logical shift is a cast to `U64` and
back, and the 32×32→64 multiply Argon2 adds to BLAKE2b is one `U64`
multiply, which cannot overflow. Addition is the hard case, because `U64`'s
`+` traps too. `argon2::word::add64` clears the top bit of one operand and
sets it on the other: a non-negative number plus a negative one cannot
overflow. It then puts the top bit right with two xors. Argon2's own
`a + b + 2·lo(a)·lo(b)` sums its three terms by 32-bit halves, where nothing
comes near 2^63.

### What the specs pin that a comment cannot

**The digest length is an input, not a truncation.** BLAKE2b folds the
output length into its first state word, so BLAKE2b-256 of a message is not
a prefix of BLAKE2b-512 of it. H' adds a second length prefix of its own.
An implementation that got either wrong would agree with itself perfectly
and with no other implementation; the specs assert `hashlib.blake2b` at
lengths 1, 4, 32, and 64, and a Python transcription of H' at 4, 32, 64, 65,
100, and 1024.

**`G(X, X)` is the zero block, for every X.** The compression function
xors its input into its output, and the permutation fixes zero — so two
equal inputs produce nothing. The spec pins this identity alongside a
vector, because the identity is what a wrong row/column addressing would
break first.

**Which blocks may be referenced.** RFC 9106 §3.4.2 describes the reference
window in prose that the reference implementation's `index_alpha` spells
out in four cases. `argon2::index::area_size` is spec'd with hand-derived
window sizes for every case at the smallest legal geometry — first pass and
later, same lane and other, first block of a segment and not — because an
off-by-one here still produces a hash, just not Argon2.

**The PHC string is byte-for-byte argon2-cffi's.** `argon2::phc::encode`
of a tag computed here equals the string argon2-cffi's `hash_secret` returns
for the same inputs, unpadded Base64 and all; and `decode` refuses
`shallowflaws`'s own `$argon2id$v=19$m=65536,t=3,p=4$fakehash` test fixture
along with a missing leading `$`, an unknown variant, `v=16`, and the cost
parameters out of order.

### The fuel boundary

The spec sandbox grants ten million interpreted instructions per assertion.
A memory-hard hash is built to spend more, and RFC 9106's own vectors (32
KiB, three passes, four lanes) exceed it during initialisation. So the specs
prove every layer at the smallest legal geometry — one lane, eight blocks —
where argon2-cffi vectors for all three variants, a 100-byte tag, and an
empty password all fit, and `examples/argon2.tuo` asserts the rest natively:
the three RFC tags, six interim block values, two multi-lane vectors, and
the backend's hash. ADR-0020 draws the same line for PBKDF2's iteration
count. `run-tests.sh` runs the oracle by default; it needs no network.

### Speed

`examples/argon2_bench.tuo` and `examples/argon2_bench.py` run the same
workloads on the same inputs. Each prints a check of its result: the
digest or tag in hex, the PHC string, or the verdict. Every check agrees.
The `hash_password` line rehashes under the backend's own salt and
reproduces its stored string. These are best-of-five times in
microseconds, with the port and Python interleaved. The port was compiled
with `tuo --release` from tuonelang `1ccbfd2`. The C is libargon2 as
argon2-cffi-bindings 26.1.0 builds it, and hashlib for BLAKE2b, on CPython
3.14.7, arm64.

libargon2 runs one thread per lane, so at `p=4` argon2-cffi and passlib use
four cores. The port uses one. The "C, one thread" column is libargon2
restricted to one thread through `argon2.low_level.core`, the like-for-like
number. "First port" is the code as first proven, before the speed work.

| Workload | First port | Port | C, one thread | C, as the backend calls it |
|---|---|---|---|---|
| BLAKE2b-512, 64 bytes | 0.87 | 0.60 | 0.27 (hashlib) | |
| BLAKE2b-512, 1 KiB | 5.53 | 3.34 | 0.90 (hashlib) | |
| Argon2id, 8 KiB, t=1, p=1 | 94 | 55 | 23 | 23 |
| Argon2id, RFC 9106 §5.3 (32 KiB, t=3, p=4) | 532 | **250** | 108 | 357 |
| Argon2id, 1 MiB, t=3, p=4 | 8,805 | 1,871 | 1,162 | 672 |
| `hash_password`, 64 MiB, t=3, p=4 | 575,185 | 131,617 | 91,429 | 26,387 (passlib) |
| `verify_password`, 64 MiB, t=3, p=4 | 574,419 | 130,959 | | 25,334 (passlib) |

The speed work made the backend's hash 4.4 times faster. Every check is
unchanged. What it took:
- **No allocation in the fill.** G had allocated about twenty small arrays
  per block: copies of its two inputs, `R`, `Z`, and a 16-word array for
  each of the sixteen applications of P. On this macOS, `free` reads the
  clock, so allocation was 40% of the time. Now P keeps its sixteen
  words in locals, the row pass reads `X ^ Y` straight out of the memory,
  and the column pass writes its result straight back. One block of
  scratch is allocated per segment.
- **Cheaper words.** See [The 64-bit problem](#the-64-bit-problem). A shift
  or a multiply is now one instruction, and `mix_add` about twelve.
- **No overflow checks on indices.** Each row's and column's base index is
  masked to 46 bits. LLVM can then see that adding a constant offset
  never overflows, and drops the check.
- **BLAKE2b without its table.** `compress` built SIGMA, 160 pushes, on
  every call. The rounds now pass its rows as literals.

The compiler did part of it. Measured interleaved against a mid-September
`tuo`, tuonelang `41dc662` (pointer provenance kept in LLVM lowering) made
every workload here 23 to 41% faster. `ab14b19` (the program optimized as a
whole) took 3 to 5% off BLAKE2b, but made the 1 MiB and 64 MiB fills about
3% slower. That is why the last three port numbers are higher than those
measured at `8b36aea`.

At the backend's cost the port is 1.4 times slower than libargon2 on one
core. Most of the gap is addition. C adds two words in one instruction;
here a wrapping add is six instructions and `mix_add` twelve, against
C's four. The rest is bounds checks on array accesses, about one
instruction in six. Both are language rules, not port choices. The
constitution (§24) already promises named wrapping operations
(`wrapping_add`), but their spelling is an open question and nothing
implements them yet.

Against the backend as it runs, a login costs 132 ms of one core instead
of 26 ms on four, five times the wall-clock time. The core-time is
closer, 132 ms against at most 106 ms, and under concurrent logins the four
cores are shared anyway. The port fills its lanes in turn because
`std::sync::par_map` passes each worker an `Int` and nothing else, so
workers cannot share the memory (see below). Below a few hundred KiB the
port is faster than the backend's call: at 32 KiB, starting four threads
costs libargon2 more than the hash.

### What is deliberately not here

The lanes are filled sequentially. The RFC allows the segments of a slice
to run in parallel, and `std::sync::par_map` could fork them, but it cannot
share the memory array between workers without an effect — and the tag is
identical either way. Drawing a salt is an effect, so
`argon2::password::hash` takes one; the example shows the shape. Version
`0x10` is not spoken; nothing in the backend has ever written it. The secret
and associated-data inputs are plumbed through `argon2::hash` (the RFC
vectors use both) but not through `argon2::password`, because passlib does
not use them.

---

## `redis` — the broker's wire protocol

`shallowflaws` reaches Redis through two libraries. Celery's transport is
lists — `LPUSH` to publish, `BRPOP` to consume — plus sets and hashes for
bindings and unacknowledged deliveries, and `SET ... EX` / `GET` for task
results. slowapi's rate limiter is a Lua script run by `EVALSHA`, plus
`GET`, `TTL`, and `DEL` (the conversation is in [`ratelimit`](#ratelimit--slowapi-and-the-limits-library-under-it)). This port is a
RESP2 client with exactly those commands as typed builders, a parser for
the `redis://` URLs the backend is configured by, and an effect boundary
that reads each reply one socket read at a time under the parser's
direction. It is the piece the [`celery`](docs/CELERY.md) port said it
lacked: its broker is modelled in memory because there was no RESP client.

### Status

| Layer | State |
|---|---|
| `redis::resp` — RESP2 framing, a flat reply arena, `needed` | ✅ proven against server bytes |
| `redis::command` — the two dozen commands the backend uses | ✅ proven byte-for-byte |
| `redis::url` — `redis://[user][:password@]host[:port][/db]` | ✅ proven on the repo's own `.env` shapes |
| `redis::client` — open, send, read one reply, close, and typed round trips | ✅ 35 live checks against Redis 7.4 |

### What the specs pin that a comment cannot

**A bulk string is framed by its length, not by its line.** The fixture
`$12\r\nline1\r\nline2\r\n` is a value with the protocol's own
terminator inside it, and the spec asserts the parser returns all twelve
bytes. Reading to the next `\r\n` — the tempting implementation — would
return five and leave the connection desynchronised on the next reply.

**The parser says how much to read.** `redis::resp::needed` is pure and
returns `0` for a complete reply, `-1` for one that can never complete, and
otherwise a lower bound on the bytes still missing — exact for a bulk
payload (`$5\r\nhel` needs 4), one for a line whose length is not yet
known. The effect layer loops on that number and contains no framing logic
at all, so the only code that decides where a reply ends is code a spec can
reach.

**Nested replies are a flat arena.** `EXEC` answers with an array of
replies, one of which may be an array. v0 refuses recursive types, so a
reply is a preorder node list with parent links, as `std::json` does, and
`child_at` is spec'd to skip a nested array's own elements when counting
the root's.

**Every fixture is what the server sent.** Each reply the `resp` specs
parse — `+OK`, `$-1`, `*-1`, `-WRONGTYPE ...`, the `EXEC` array — is the
literal byte string a Redis 7.4 server returned over a socket on
2026-09-14. The parser is checked against Redis, not against itself.

### The live oracle

`examples/redis.tuo` drives `redis::client` against the docker compose
Redis in database 15 under `tuo:oracle:` keys: a 5000-byte value framed
across several reads, a value containing `\r\n`, the empty value
distinguished from a fallback, a `BRPOP` that times out and one that
returns, a `WRONGTYPE` error that leaves the connection usable, a
`MULTI`/`EXEC` transaction, and `open_url` on the compose URL — and
refusing `rediss://` — the TLS session exists now, and wiring it in is a small follow-up.

### What is deliberately not here

`rediss://` parses and is refused at `open_url` (the TLS session is there; the flag is not wired yet). No name
resolution in the client: `std::net::connect` takes a numeric address, and
joining `dns::resolver` to it is a small future change. No RESP3 or
`HELLO`; Redis 7 speaks RESP2 by default and the backend's libraries use
it. No pipelining helper — `call` is one round trip, though `end_of` on a
parsed reply is what a pipeline reader would loop on. No pub/sub. And no
kombu message format: this is the transport, and the Celery message
envelope on top of it belongs with the `celery` port.

---

## `tls` — a TLS 1.3 client that reaches the public web

The tuonelang catalog landed a TLS 1.3 *server* stack on 2026-09-15 —
X25519, ChaCha20-Poly1305, Ed25519 certificates, verified live against an
OpenSSL client — and every primitive under it. What it did not have was a
client, which is the half the roadmap needs: it is what `https://` in
`http::client` runs on, and the layer under every outbound integration.
This port is that client, built on the catalog's record protection, key
schedule, and DER decoder, with the handshake logic pure and the socket
sequence a thin loop over it — and, since 2026-09-16, the trust layer
under it: `x509` parses and validates chains against a root store, `ec`
and `rsa` verify the signatures public CAs actually make. `get` of an
`https://` URL now reaches Stripe, Sentry, and Cloudflare.

### Status

| Layer | State |
|---|---|
| `tls::handshake` — ClientHello, ServerHello, the server's flight, the key schedule, the three checks, `Trust` | ✅ proven; RFC 8448 reproduced from the client's side, its RSA-PSS CertificateVerify verified |
| `tls::client` — the session: handshake over a socket, records to bytes, tickets skipped | ✅ 12 loopback checks against `std::tls`, 8 against OpenSSL 3.6 |
| `tls::clock` — the time of day, over SNTP, since the runtime's clock is monotonic only | ✅ decode spec'd; live against `time.cloudflare.com` |
| `x509::certificate`, `x509::chain`, `x509::name`, `x509::time` — parse, walk, match, date | ✅ 190 specs on a test PKI and real certificates |
| `x509::roots` — 19 roots from the Mozilla bundle `certifi` ships | ✅ every entry spec'd to be a self-issued CA |
| `ec::field`, `ec::curve`, `ec::p256`, `ec::p384`, `ec::ecdsa` — Barrett arithmetic, Jacobian group law, ECDSA | ✅ 120 specs on small moduli and a 19-point curve; RFC 6979 natively |
| `rsa::verify`, `crypto::sha384` — PKCS#1 v1.5, RSASSA-PSS, MGF1, SHA-384 | ✅ 30 specs on OpenSSL signatures and FIPS digests |
| `http::client::get` — `https://` validated against the root store | ✅ live to `api.stripe.com`, `sentry.io`, `api.cloudflare.com`, `www.cloudflare.com` |

### What the specs pin that a comment cannot

**The key schedule is the RFC's, from the client's chair.** RFC 8448
prints every secret of one handshake. From its ECDHE result and its
messages, the specs derive the same handshake secrets, the same IVs, the
same application secrets, and — byte for byte — the client's Finished. The
RFC's cipher is AES-GCM, so the record keys are not comparable; every
hash, secret, IV, and MAC is, and every one is asserted. Its
CertificateVerify is `rsa_pss_rsae_sha256` under a 1024-bit key, and
that now verifies too, inside the sandbox. The X25519 step exceeds the
sandbox's fuel and is asserted natively by the loopback oracle instead.

**Our ClientHello is one the server accepts.** The catalog's own
`hello_acceptable`, `hello_offers_suite`, `hello_offers_tls13`, and
`hello_key_share` — the server-side readers an OpenSSL client has satisfied
— are run over the hello this client builds, and its ServerHello reply is
parsed back and accepted. A HelloRetryRequest is recognised by its random
and refused rather than mistaken for a second hello.

**Three checks, each spec'd to fail.** The certificates must satisfy the
`Trust` — a pinned Ed25519 key compared in constant time and never
matched by an empty pin, or a chain `x509::chain` validates; the
CertificateVerify must sign the transcript through the Certificate with
the leaf's key, under a scheme that fits it (Ed25519, ECDSA on the key's
own curve, or RSA-PSS — never PKCS#1 v1.5, which TLS 1.3 forbids there);
the Finished must MAC the transcript through the CertificateVerify. Each
has a spec that passes on the right input and one that fails on the
wrong transcript, data, scheme, or key.

**A chain validates for the reasons RFC 5280 gives, and fails for each
one.** `x509::chain::validate` returns a verdict, and the specs walk an
RSA-1024 test PKI through every one: ok for `localhost`, `EXAMPLE.test`,
and `a.wild.test`; name mismatch for `wild.test` (a wildcard matches one
label, never zero) and `example.com`; not current before `notBefore` and
after `notAfter`; untrusted under the wrong root, with no root, without
the intermediate, and with one signature byte flipped; no leaf for an
empty or malformed list. The walk is depth-first over the bag the server
sent, so a cross-signed bag with two routes to two roots is handled by
trying both — `api.stripe.com` sends five certificates that way and
validates — and honours `CA:TRUE`, `keyCertSign`, and `pathlen`.

**A certificate is read strictly.** Unknown critical extensions reject
it, as §4.2 says they must, and so does a critical name-constraints
extension this crate does not yet enforce; a duplicate extension, a
mismatch between the inner and outer signature algorithms, a version
that cannot carry extensions, and every truncation are `ok` false, never
a trap. Only DNS names are read from the alternative names, and a
certificate without them names no host: the Common Name fallback is not
offered.

**The arithmetic is checked where a person can check it.** `ec::field`'s
Barrett constants and reductions are asserted limb by limb for one-,
two-, and three-limb moduli against Python's integers; Knuth's Algorithm
D divides multi-limb numbers with the quotients Python gives; the group
law runs on the 19-point curve `y² = x³ + 2x + 2` over F₁₇, every
multiple of whose generator is listed in the spec, and an ECDSA
signature on it (d = 7, k = 3, e = 10 → (10, 14)) verifies and its six
corruptions do not. P-256's and P-384's parameters are pinned by their
Barrett constants and by `2G`, compared in Jacobian form because one
inversion on P-384 is past the fuel.

### The oracles

`examples/tls.tuo` forks a server on the catalog's `std::tls` and a client
on `http::client::get_pinned` in one process and joins them: a full
handshake, an HTTPS request answered through the record layer, the same
server refused under a wrong pin before any Finished is sent.
`examples/x509.tuo` runs natively what the sandbox cannot: RFC 6979's
P-256/SHA-256 and P-384/SHA-384 signatures verify and their swaps do
not; the P-256-under-P-384 and RSA-2048 test PKIs validate and fail for
the wrong host, time, and root; and chains captured from
`api.cloudflare.com`, `www.cloudflare.com`, `sentry.io`,
`api.stripe.com`, and `r2.cloudflarestorage.com` on 2026-09-15 validate
against `x509::roots` at that date — the R2 leaf, which had expired six
days earlier, is refused as not current and accepted a fortnight before.
`examples/tls_openssl.tuo` fetches from three `openssl s_server`
instances `run-tests.sh --live` starts: the pinned Ed25519 certificate,
the P-256 chain (an ECDSA CertificateVerify from an independent
implementation), and the RSA-2048 chain (RSA-PSS), each validated against
the test root in `examples/tls-test/` and refused under the wrong one.
`examples/https_live.tuo` is the point of it all: the time from
`time.cloudflare.com` over SNTP, then `GET https://api.stripe.com/v1/charges`
(401, as it should be without a key), `https://sentry.io/`,
`https://api.cloudflare.com/client/v4/`, and `https://www.cloudflare.com/`,
each chain validated against the root store, plus a public server
refused under a pin and under an empty store.

### What is deliberately not here

**There is no unverified mode.** `https://` needs a pin, or roots and a
time; with neither, or when the SNTP query fails, the request is refused
before connecting. **The time comes from the network** because
`std::rt::now_nanos` is monotonic with an arbitrary epoch and the runtime
has no wall clock; a process that knows the time passes it to
`tls::handshake::trust_roots` directly. **Not enforced:** name
constraints (critical ones reject the certificate), policies, revocation
(CRL, OCSP), Certificate Transparency, IP-address names. **Not spoken:**
HelloRetryRequest, resumption, 0-RTT, key updates, client certificates,
any key exchange but X25519, any suite but ChaCha20-Poly1305 — every
public server tried accepts that pair, and a server that does not is
refused at the ServerHello. **The root store is 19 roots, not 140:** the
ones the backend's integrations chain to plus the other large public
CAs; adding one is one base64 line. And the catalog's own caveat carries
over: `std::bignum` is variable-time, so the client's X25519 step leaks
timing on its ephemeral key. Signature *verification* is variable-time
by design, and there is no signing function in `ec` or `rsa` at all.

---

## `numpy` — arrays, as numpy computes them

numpy reaches the backend through `shapely` and `torchvision`. The array
arithmetic it actually runs is the questionnaire matching in
`app/core/matching.py`, written with torch: float32 vectors, broadcasting,
`where`, sums along an axis, square roots, a clamp, and the five largest
and smallest of each row. This port is that kind of array, with numpy's
semantics: an n-dimensional `NdArray` in bool, int64, float32, or float64,
and the operations that computation is made of, each as numpy does it.

```tuo
let answers = numpy::ndarray::reshape(numpy::ndarray::from_floats(numpy::dtype::float32(), values), shape);
let weighted = numpy::ufunc::multiply(answers, numpy::ndarray::python_float(0.5));    // stays float32
let per_row = numpy::reduce::sum(weighted, numpy::ndarray::python_int(1), false);   // numpy's order
let order = numpy::sort::argsort(numpy::ufunc::unary(per_row, 0), numpy::ndarray::python_int(0 - 1));
```

### Status

| Layer | State |
|---|---|
| `numpy::ieee` — binary64 and binary32 bit patterns taken apart and put together arithmetically, exact scaling, a correctly rounded `sqrt`, `rint`, `floor`, `ceil`, one-rounding int-to-float | ✅ proven |
| `numpy::dtype` — the four dtypes, the promotion lattice, NEP 50's weak Python scalars | ✅ proven |
| `numpy::ndarray` — the array, `reshape`, `expand_dims`, `squeeze`, `ravel`, `astype`, `arange`, numpy's shape and axis errors | ✅ proven |
| `numpy::ufunc` — broadcasting; `add`, `subtract`, `multiply`, `divide`, `maximum`, `minimum`, the six comparisons; `negative`, `absolute`, `sqrt`, `square`, `rint`, `floor`, `ceil`, `isnan`; `where`, `clip`, `round` | ✅ proven |
| `numpy::reduce` — `sum` and `mean` in numpy's summation order; `max`, `min`, `argmax`, `argmin` | ✅ proven |
| `numpy::sort` — stable `sort` and `argsort`, `take`, `take_along_axis` | ✅ proven |
| all of it against numpy | ✅ 488 of 488 captured expressions alike, in the specs and natively |

### The oracle is numpy itself

`examples/numpy_oracle.py` writes each case as named input arrays and one
expression in a small call syntax, such as `sum(multiply(a, b), 1)`. It
evaluates the expression with numpy 2.5.3 from the backend's virtualenv
and records the result bit for bit: dtype, shape, and every element (floats
as their IEEE patterns, NaN as `nan`), or the exception, type and message.
`numpy::demo` parses the same text, evaluates it with the port, and renders
the result the same way. The cases cover:
- sums of every length across the pairwise boundaries, along every axis
  of 2-d and 3-d arrays
- arithmetic on ordinary and special values (NaN, infinities, signed
  zeros, subnormals, the largest finite values)
- all sixteen dtype pairings, and each dtype against Python scalars
- broadcasting, shapes and their errors
- `where`, `clip`, and `round`, with NaN and signed zeros
- extrema with NaN, ties, and empty axes
- sorting with NaN, infinities, signed zeros, and ties
- the questionnaire score itself, written in numpy

```bash
../shallowflaws/.venv/bin/python examples/numpy_oracle.py
python3 examples/numpy_fixture.py && tuo fmt src/numpy/fixture.tuo
```

The specs replay every case in the interpreter (about 3.5 s), and
`examples/numpy.tuo` replays them as native code. The machine matters: the
capture ran on aarch64 macOS, where numpy's SIMD loops are NEON's.

### What the specs pin that a comment cannot

**The order of a sum.** Float addition is not associative, so numpy's
result depends on its loops:
- **Along the last axis, or over the whole array:** the pairwise sum.
  Under eight elements are added in turn. Up to 128 run through eight
  interleaved accumulators, combined as `((r0+r1)+(r2+r3))+((r4+r5)+(r6+r7))`.
  Longer runs split in two at a multiple of eight.
- **Along any other axis:** one whole slice at a time.
- **Either way:** the sum starts from 0.0, so a sum of `-0.0`s is `0.0`.

A float32 sum stays float32 throughout. An axis followed only by axes of
length one counts as the last. Lengths from 1 to 1031, and every axis of
`(200, 7)`, `(7, 200)`, `(4, 33, 10)`, and five other shapes, pin it.

**float32 is rounded once per operation.** Each float32 `+ - * /` and
`sqrt` is the binary64 operation rounded to binary32. That is exact
because 53 ≥ 2·24 + 2. The runtime has no bit-cast, so `numpy::ieee`
takes a float apart arithmetically to read and write the patterns the
fixture holds. `sqrt` is `std::float::sqrt`, the hardware's correctly
rounded root (ADR-0029), held to a digit-by-digit reference;
`std::math::sqrt` returns 0 for negative input, where numpy returns NaN.
`int64` to float32 is
also rounded once, never through float64: `2**62 + 2**38 + 1` tells the
difference.

**NEP 50.** A Python `float` meeting a float32 array becomes float32, so
`x * 0.1` stays float32. Meeting int64, it becomes float64. A Python
`int` meeting a bool array becomes int64. A numpy scalar, such as a
sum's result, is strong: int64 plus a float32 scalar is float64.

**Signed zeros and NaN, where numpy's loops decide them.**
- **`maximum`, `minimum`, `max`, `min`:** propagate NaN and put -0.0
  below 0.0, in every lane and tail and when broadcasting.
- **`clip` with two scalar bounds:** keeps `x` when it equals a bound,
  so `clip(-0.0, 0.0, 1.0)` is -0.0.
- **`clip` with an array bound:** takes the bound on equality.
- **`clip` with one bound `None`:** is `maximum` or `minimum`.
- **`argmax` and `argmin`:** return the first NaN, or the first of tied
  extremes.
- **`sort`:** puts NaN last, with -0.0 and 0.0 kept in their original
  order.

**`round` is not Python's.** `np.round(2.675, 2)` is 2.68 because
2.675 × 100 is 267.5 in binary64. numpy multiplies by 10^d, applies
`rint`, which rounds halves to even, and divides back, all in the
array's own dtype.

**Errors are numpy's, word for word**, and so are their shapes:
- "operands could not be broadcast together with shapes (2,3) (4,) "
  (each shape followed by a space)
- "cannot reshape array of size 6 into shape (4,newaxis)"
- `AxisError` with the axis exactly as the caller gave it
- the two refused bool operations, with numpy's long TypeErrors
- `take`'s `same_kind` cast error

### Next to torch

The backend computes the score with torch. The port, with the same inputs
and operations, returns the same float32 numbers as
`compute_questionnaire_scores`. All six scores and all thirty top-five
impacts are bit-identical, checked by calling the backend's function.
torch.topk's tie order is not specified, so for tied impacts it can list
the indices differently from a stable `argsort`.

### Speed

`examples/numpy_bench.tuo` and `examples/numpy_bench.py` run the same
workloads on the same inputs. Each prints a checksum of its result, and
the checksums agree. These are best-of-five times in microseconds, with
the port and numpy run interleaved on the same loaded machine. The port
was compiled with `tuo --release` from tuonelang `1ccbfd2`; torch is
2.14, on one thread.

| Workload | Port | numpy | torch, `matching.py` |
|---|---|---|---|
| sum, 1M float32 | 352 | 97 | |
| add, 1M + 1M float32 | 881 | 89 | |
| sqrt, 1M float32 | 639 | 113 | |
| multiply, 1000×1000 by a row, float64 | 1,102 | 218 | |
| sum along axis 0, 1000×1000 float32 | 482 | 59 | |
| stable argsort, 100k float64 | 8,626 | 5,533 | |
| matching, 6 applicants × 12 questions | **7** | 14 | 51 |
| matching, 1,000 × 50 | 3,399 | 1,109 | 5,786 |
| matching, 10,000 × 50 | 36,683 | 11,795 | 63,458 |

On the backend's real workload the port is faster than the torch code it
would replace at every size. At the size a job posting usually has it is
faster than numpy too, because numpy's per-call overhead dominates there.
On large arrays numpy's SIMD loops win by 3 to 10 times:
- **`sqrt`.** Each root is `std::float::sqrt`, the hardware's correctly
  rounded instruction (tuonelang `db2009b`, ADR-0029). It replaced a
  Newton estimate with an exact integer correction, and took this row
  from 12,089 µs to 1,148 and the 10,000-applicant match from 47,104 to
  40,717, timed interleaved on the same compiler. No guard runs
  before it: IEEE fixes zeros and infinities, and which NaN a negative
  gives is not observable here, while a sign test mispredicted on every
  other element of a mixed-sign array and cost five times the root.
  `examples/numpy_sqrt.tuo` checks it against the digit-by-digit
  reference (`sqrt_digits`) on 43 million roots: every float32, every
  float32 subnormal, and 18 million doubles, some built next to a
  rounding midpoint.
- **Elementwise loops.** These walk the output a row at a time: the
  broadcasting odometer moves once per row, and operands in the
  operation's own dtype are read without conversion. Each operation has
  its own inner loop, chosen once per row. Chosen per element, the
  choice cost as much as the arithmetic: LLVM neither unswitched the
  loop nor inlined a helper called with a literal operation. Choosing it
  outside took `add` from 1,254 µs to 881, `sqrt` from 1,062 to 639, and
  `multiply` from 1,499 to 1,102, timed interleaved on the same
  compiler. float32 is still stored as 8-byte floats.
- **Sums.** Sums along an outer axis run in memory order, which adds to
  each output in the same order as walking its column.
- **`argsort`.** Its two index buffers are reused from row to row, runs
  of 16 are sorted by insertion, and merges alternate between the
  buffers.

The rest belongs to the compiler. tuonelang `41dc662` (real GEPs in LLVM
lowering) took a `push(get + get)` loop from 3,450 to 739 µs per million
elements, faster than a C `realloc` loop. On this benchmark, measured interleaved
against a mid-September `tuo`, `981e71f` (no stack growth in
release-build loops) took `add` and `multiply` from about 3,800 µs to
1,550. `41dc662` took the axis-0 sum from 655 to 518. The move off LLVM 19
(`0cf8032`) took the Newton `sqrt` the port used then from 15,519 to
13,356. `ab14b19` (the program optimized as a whole) took a further 4 to
9% off `add`, that `sqrt`, `argsort`, and matching. What remains is float bit casts, the cost of a
struct advanced through a `mut` parameter in a hot loop, and `Array[F32]`.

### A finding in the backend

`matching.py` scales the applicant's answers by `sqrt(employer_weight *
applicant_weight)` and the employer's by `sqrt(employer_weight)` alone.
It then normalises by the largest distance the *combined* weights allow.
As a result, an applicant whose answers equal the employer's scores
100.0 only when every applicant weight is 1.0. With all weights 2.0 the
same answers score 91.03, and with 0.5 they score 87.32. A large enough
difference can also exceed the normaliser and clamp to 0. This is
recorded, not fixed. The application is out of scope here, and the
oracle reproduces the formula as written.

### What is deliberately not here

- **Views and transposes.** numpy sums a transposed view in memory
  order, and a contiguous copy would not reproduce that. Arrays here are
  always C-ordered copies.
- **`matmul` and `dot`.** They are Accelerate's BLAS on this machine,
  whose summation order is not numpy's to specify.
- **`exp`, `log`, `power`, and the other transcendentals.** They call a
  libm whose results are not correctly rounded.
- **Other dtypes.** float16, int8, and the rest are not carried. Where
  numpy would return one (`sqrt` or `rint` of a bool, `square` of a
  bool), the port refuses with a TypeError of its own.
- **Printing, fancy and boolean indexing, in-place operations,
  `random`, and `linalg`.**
- **Float-to-int casts of NaN or out-of-range values.** numpy leaves
  these undefined. Here they saturate.
- **One iterator choice in `clip`.** When an array bound is broadcast
  along the last axis, numpy's iterator can still pick the scalar loop,
  which compares strictly. The port uses the strict comparison only when
  both bounds are 0-d.

Three things in the toolchain shaped the code:
- The catalog's `std::str::to_string`, and so `push_int`, traps on the
  int64 minimum because it negates first. `numpy::demo` prints integers
  from the negative side.
- `given` and `take` are keywords, so `take` is `take_` here, as `where`
  is `where_`.
- `std::math` is not usable for numpy's semantics (`sqrt` of a negative
  is 0, half-away `round`, `floor` through `Int`), so `numpy::ieee` replaces
  what it needs.

---

## `inflate` and `zip` — reading archives

The backend reads zip files three ways: uploaded batches of documents
through `zipfile` (`unpack_archive`), Excel workbooks through openpyxl,
and Word documents through its own `.docx` reader. All three are zip
archives of deflate streams. These two ports are the layer under all
three: `inflate` decodes RFC 1951 (and RFC 1950's zlib wrapper) as
CPython's `zlib` does, and `zip` opens and reads an archive as `zipfile`
does. Both come down to the exception they would raise, with its message
word for word.

```tuo
let a = zip::archive::open(bytes);
if a.ok {
    var i = 0;
    while i < zip::archive::count(a) {
        let e = zip::archive::entry(a, i);
        let r = zip::archive::read(a, bytes, std::string::as_str(e.filename));
        i = i + 1;
    }
}
```

### Status

| Layer | State |
|---|---|
| `inflate::huffman` — canonical codes, with `inflate_table`'s rules for what is over-subscribed or incomplete; a nine-bit lookup table per code | ✅ proven |
| `inflate::raw` — stored, fixed, and dynamic blocks; every zlib data error, in zlib's order; truncation as `Z_BUF_ERROR`; bounded output, as `max_length` bounds it | ✅ 82 of 82 captured streams alike |
| `inflate::zlib` — `zlib.decompress(data, wbits)`: the RFC 1950 header, Adler-32, `Z_NEED_DICT`; `crc32` | ✅ proven |
| `zip::text` — UTF-8 with CPython's `UnicodeDecodeError` text, cp437, `repr` of `str` and `bytes` | ✅ proven |
| `zip::archive` — the end record and ZIP64, the central directory, name decoding and extra fields, `zf.read` with every check zipfile makes | ✅ 54 of 54 captured archives alike |

### The oracle is zlib and zipfile themselves

`examples/zip_oracle.py` gives CPython's `zlib.decompress` 82 streams:
zlib's own output at every level and strategy, raw and wrapped;
streams written bit by bit for what zlib's compressor never emits (the
longest match at the farthest distance, a lone distance code, a stored
block of length zero, every code-length repeat); and one malformed
stream per error inflate reports. It records the output's length,
CRC-32, and bytes, or the message. Then it writes 54 archives. zipfile
writes some, Info-ZIP `zip` and macOS `ditto` others, and a
field-by-field builder the rest: cp437 names, Unicode path fields, a NUL
in a name, and one malformed archive per exception zipfile raises. The
script opens each from a file on disk, as the backend does, and records
every entry and every `zf.read`.

```bash
../shallowflaws/.venv/bin/python examples/zip_oracle.py   # needs zip and ditto (macOS)
python3 examples/zip_fixture.py && tuo fmt src/inflate/fixture.tuo src/zip/fixture.tuo
```

The specs replay the 75 streams held inline and all 54 archives.
`examples/inflate.tuo` and `examples/zip.tuo` replay everything natively,
including the seven streams too large to hold inline, which live in
`examples/zip-test/inflate/`.

### What the specs pin that a comment cannot

**zlib's errors come in zlib's order.** `HLIT` and `HDIST` are judged
before a code length is read. An incomplete code-length code is refused,
but a lone one-bit distance code is accepted, and so is none at all
until a match needs one. A literal code with no end-of-block symbol is
refused as exactly that. Wherever the bits for a
decision are missing, the answer is "incomplete or truncated stream",
not the error those bits would have shown.

**Truncation is not an error inside a zip.** zipfile inflates what the
entry's compressed size holds and cuts the result to its stated size.
The CRC is the only check, so a deflate stream cut in half reads as
`Bad CRC-32`. A stored member shorter than its stated size reads
without complaint when its CRC agrees.

**Names are three things.** `orig_filename` is the decoded bytes, UTF-8
or cp437 by flag bit 11. `filename` is that cut at the first NUL, or the
Unicode path extra field's name when its CRC matches the raw bytes. The
local header must agree with `orig_filename`, and `zf.read` looks up by
`filename`, the last entry of a name winning.

**An archive can claim a small file and expand to a huge one.** zipfile
inflates in chunks of 2 GiB of output and stops after the chunk that
reaches the entry's stated size, so an error later in that chunk is still
reported. The port decodes just as far, but keeps only the stated size
plus a 32 KiB window for copies to reach back into. A 64 MB bomb stating
10 bytes reads in 0.3 s at a 45 MB peak, where decoding it whole peaked at
137 MB and grew with the bomb. Decoding runs at about 140 MB/s natively —
codes of up to nine bits resolve in one table lookup, bits come three
bytes at a time — against zlib's 2 GB/s, so the 2 GiB zipfile reads
through costs some fifteen seconds; the remaining cost is appending the
output a byte at a time. ZIP64 fields are read saturating: a crafted
0xFFFFFFFFFFFFFFFF is refused with zipfile's own error instead of
overflowing `Int`, which traps.

**A wrong central-directory offset can be survived.** zipfile finds the
directory by where the end record sits and treats the difference as a
prepended stub. That opens self-extracting archives, and it shifts every
header offset too. One that goes negative fails on the read with a real
file's `[Errno 22] Invalid argument`.

### What is deliberately not here

Passwords, and bzip2, LZMA, and Zstandard members, which zipfile reads.
The port refuses them with a `NotImplementedError` of its own wording.
Also missing: multi-disk archives, `metadata_encoding`, and writing.
Printing a name with `%r` escapes the controls, spaces, and format
characters real names meet, not everything Unicode calls unprintable.
Decoding assumes the 32 KiB window zip streams are written for. Given a
smaller one, zlib may also refuse a distance, depending on how CPython
split its output buffer, and that is not modelled. Two findings from
the compiler shaped the code: a function named `inflate` inside
`inflate::raw` vanished from native builds (the shadowed-path finding
again), and `take` is a keyword.

---

## `ratelimit` — slowapi, and the `limits` library under it

The backend limits its auth and upload endpoints with slowapi:
`@limiter.limit("5/minute")` on the two logins and `change_password`,
`3/hour` on password resets, `5/hour` on email verification, `30/minute`
on document extraction — fixed windows, keyed by the client address,
stored in Redis. This port is both layers. `limits` parses the strings,
names the keys, and keeps the windows, in memory or in Redis. slowapi
decides which limits a request checks, in what order, under which key,
and what the 429 and the headers say. The application's own 429 handler,
which reads the window stats for its `Retry-After`, stays in Python. The
stats it reads are here.

```tuo
let now = 1790000000000; // milliseconds since the epoch: the caller's clock
var l = ratelimit::limiter::new();
let _ = ratelimit::limiter::limit(l, "app.api.routers.job_applicant.auth.login_job_applicant", "5/minute");
let fd = ratelimit::client::open("redis://127.0.0.1:6380/0", 5000);
let d = ratelimit::client::check(fd, l, "app.api.routers.job_applicant.auth.login_job_applicant", "POST", "/api/v1/job_applicant/auth/login", "203.0.113.7", 5000);
if d.exceeded {
    let st = ratelimit::client::view_stats(fd, d, now, 5000);
    let raw = ratelimit::limiter::exceeded_response(l, d, st, now);
}
```

### Status

| Layer | State |
|---|---|
| `ratelimit::item` — `parse_many`'s grammar, with Python's Unicode `\s` and case-blind `[a-z]`; `repr`, `key_for`, expiry; the fixed window's arithmetic | ✅ 63 of 63 captured strings alike |
| `ratelimit::memory` — `MemoryStorage` and the fixed window on it | ✅ 9 of 9 captured scripts alike |
| `ratelimit::redis` — `RedisStorage` as a resumable conversation: `EVALSHA` of `incr_expire.lua`, `NOSCRIPT` then `SCRIPT LOAD`, `GET`/`TTL`, `DEL`, `PING` | ✅ 16 of 16 captured calls byte for byte |
| `ratelimit::limiter` — slowapi's plan and evaluation, `view_rate_limit`, the default 429, the `X-RateLimit-*` headers | ✅ proven through `demo` |
| `ratelimit::demo` — the oracle's four FastAPI applications on `web::route` | ✅ 103 of 103 captured requests reproduced |
| `ratelimit::client` — the conversation and the check over a socket | ✅ 14 live checks against the compose Redis |

### The oracle is limits and slowapi themselves

`examples/ratelimit_oracle.py` runs in the backend's virtualenv (limits
5.8.0, slowapi 0.1.10, redis-py 6.4, FastAPI 0.141) with `time.time`
frozen. It hands `parse_many` 63 strings, drives nine scripts of hits,
tests, stats, and clears through `MemoryStorage`, and drives the same
strategy on `RedisStorage` against a throwaway `redis-server` behind a
recording proxy, keeping every byte each way. Last, it puts slowapi in
front of four FastAPI applications — the backend's routes and limit
strings, one using every other knob of `limit` and `shared_limit` with
headers on, one keyed by endpoint, one disabled — and sends 103 requests
from chosen client addresses. For each one it records the status, the
body, the headers, and `request.state.view_rate_limit` with its window
stats.

```bash
../shallowflaws/.venv/bin/python examples/ratelimit_oracle.py   # needs redis-server on PATH
python3 examples/ratelimit_fixture.py && tuo fmt src/ratelimit/fixture.tuo
```

The specs replay all of it. `examples/ratelimit.tuo` replays it again
as native code, and `examples/ratelimit_live.tuo` runs the fixed window
and slowapi's check against the compose Redis in database 15, under
nonce keys.

### What the specs pin that a comment cannot

**The scope is the path, not the endpoint.** slowapi's default
`key_style="url"` puts `request.url.path` in the key, so `/jobs/1` and
`/jobs/2` are separate buckets, and the applicant and employer logins
never share one. Only `key_style="endpoint"` keys by `module.function`.

**A window starts at its first hit and a failed hit still counts.**
`incr` opens the window when the count equals what was just added, so a
hit of cost zero opens one and the next real hit reopens it later. Past
the limit the counter keeps climbing until the window closes. The window
closes at exactly its reset: a hit one millisecond earlier fails, and
one at the reset opens a new window.

**Limits are spent in order, and the first failure stops the rest.**
`2/second;5/minute` spends the per-minute limit only on requests the
per-second one let through. The limit slowapi reports is the first one
with the shortest *granularity*, not the shortest window, or else the one
that failed. Two stacked decorators append the three `X-RateLimit-*`
headers twice to a success, and once to the 429.

**Redis is asked for the script by digest first.** A server that has not
seen `incr_expire.lua` answers `NOSCRIPT`, and redis-py loads the script
and asks again. The first captured hit is that three-command exchange.
The live check confirms the server computes the same SHA-1
(`628bd136…`) the port sends.

**A missing key's `TTL` is `-2`, and it is a number.** The window stats
of an empty window read `GET` → null and `TTL` → `-2`, and `limits` makes
the reset "now". Writing that replay surfaced a bug in this repo's
`redis::resp`. It used `-2` internally for "not a number", so it
refused the integer reply `:-2`. It is fixed, with specs for `:-2`,
`:-1`, and the malformed `$-2`.

**The grammar has a typo, and it is honoured.** `limits`' pattern
writes `(:?` where it means `(?:`, so a separator may be preceded by a
`:`: `5/minute:;10/hour` is two limits. `5/minute:` alone is refused.

### A finding in the backend

The backend keys every limit by `get_remote_address`, which is the
socket peer. In production that peer is Caddy.
`docker-compose.prod.yml` runs it as a separate container that
proxies to `api:8000`. Gunicorn's `UvicornWorker` honours
`X-Forwarded-For` only from `FORWARDED_ALLOW_IPS`, which defaults to
`127.0.0.1,::1`, and nothing tracked sets it. So every user's requests
count against one bucket per endpoint. The whole site gets five login
attempts a minute, and three password-reset requests an hour. Run
through uvicorn 0.53's own `ProxyHeadersMiddleware`, two clients behind
a `172.18.0.5` peer both key as `172.18.0.5`, and the same header from
`127.0.0.1` keys as the client. The fix is in deployment:
`FORWARDED_ALLOW_IPS` set to the proxy network (`*` is safe while `api`
is only `expose`d), or `forwarded_allow_ips` in `gunicorn.conf.py`. This
repo does not change the backend.

### What is deliberately not here

The fixed window is the only strategy; the backend names it, and the
moving and sliding windows are other Lua scripts on the same machinery.
Also missing: slowapi's middleware and with it `default_limits` and
`application_limits`, dynamic limits, `exempt_when`, callable costs,
the in-memory fallback, `swallow_errors`, `http-date` `Retry-After`, the
`RATELIMIT_*` settings it reads from a `.env`, and `Limiter.reset`.
Handlers are named by string, since v0 cannot hold function values.
Amounts and multiples beyond `Int`, and windows beyond 2^40 seconds, are
refused where Python would accept them. Times are whole milliseconds,
passed in because the runtime has no wall clock. The float slowapi
prints in `X-RateLimit-Reset` and truncates for `Retry-After` comes out
the same for every time from 2004 to 2038, one binade of `float`, as
22,022 sampled pairs confirm.

---

## `dotenv` and `settings` — configuration

The backend's configuration is one pydantic-settings class, `Settings`:
93 fields, each read from the environment or from `.env`, some under an
alias or a choice of two, three of them JSON lists. These ports are the
two libraries under it — python-dotenv's parser, and pydantic-settings'
sources and binding — with the class itself left as data: the oracle
reads its declaration out of `model_fields`, so nothing of the
application is written out by hand.

```tuo
var s = settings::schema::new();
settings::schema::field(s, "debug", settings::schema::kind_bool(), false, "true");
settings::schema::field(s, "secret_key", settings::schema::kind_str(), false, "\"change-me\"");
settings::schema::alias(s, "SECRET_KEY");
settings::schema::alias(s, "JWT_SECRET");
var env = dotenv::parse::environ();
dotenv::parse::set(env, "DEBUG", "no");
let loaded = settings::load::load_path(s, env, ".env");
if settings::load::ok(loaded) {
    let debug = settings::load::flag(loaded, "debug");
}
```

### Status

| Layer | State |
|---|---|
| `dotenv::parse` — python-dotenv's grammar as scans: `export`, bare and single-quoted keys, the three kinds of value and their escapes, comments, CR/LF/CRLF, the BOM, Python's Unicode `\s`; broken statements skipped and reported by line; `dotenv_values` with `${NAME}` and `${NAME:-default}` | ✅ 29 of 29 captured texts read alike |
| `settings::schema` — fields with kinds, `Optional`, JSON defaults, a validation alias or `AliasChoices` | ✅ proven |
| `settings::load` — the environment, then the file, by lowercased name and alias; JSON for list fields and the `SettingsError` when it is not; Pydantic's lax conversions; extras from the file forbidden; `load_path` for a file on disk | ✅ 33 of 33 captured instantiations reproduced |

### The oracle is the backend's own `Settings`

`examples/settings_oracle.py` gives python-dotenv 1.2.3 a corpus of
hostile `.env` texts and the backend's three tracked example files, and
records `dotenv_values` and the lines it warns about. Then it
instantiates the backend's `Settings` 33 times, each time with the
process environment replaced wholesale and, for most cases, a `.env`
file. For each one it records the `model_dump`, the validation errors
as FastAPI renders them, or the `SettingsError` message. It imports
`app.config` from an empty directory with an empty environment, so the
developer's own `.env`, which holds secrets, is never read.

```bash
../shallowflaws/.venv/bin/python examples/settings_oracle.py   # writes examples/settings_oracle.json
python3 examples/settings_fixture.py && tuo fmt src/dotenv/fixture.tuo src/settings/fixture.tuo
```

The specs replay every case three at a time, within the sandbox's fuel.
`examples/settings.tuo` replays them all natively, then reads
`examples/settings-test/production.env` from disk through `load_path`.

### What the specs pin that a comment cannot

**A quoted value runs to its closing quote, across lines.** An
unterminated `A="…` takes everything up to the next `"` in the file, so
one bad line can swallow the rest of the file. The parser has to be
equally greedy to lose the same keys. The warning then names the line
where the *previous* statement ended, which is where python-dotenv sets
its mark.

**`${…}` is expanded even inside single quotes.** The file's own values
win over the environment. A key with no `=` expands to nothing, not to
its `:-` default. `$NAME`, `${A:=b}` and an unclosed `${` are left as
written.

**The environment wins, whichever alias it used.** With
`AliasChoices("SECRET_KEY", "JWT_SECRET")`, `JWT_SECRET` in the
environment beats `SECRET_KEY` in the file. The error `loc` is the first
alias as declared (`SMTP_PORT`), or the field's name (`debug`).

**`SettingsError` comes before validation.** A list field whose text is
not JSON (`CORS_ORIGINS=https://a`, or empty) stops the load with the
field and the source named. The file's bad JSON stops it even when the
environment already supplied that field.

**Only the file can have extras.** `BaseSettings` forbids them, and
pydantic-settings adds every non-empty `.env` key that no field is read
from. So `R2_ENDPOINT_OVERRIDE`, the field's *name* behind its alias
`R2_ENDPOINT_URL`, is an error in `.env` and silently ignored in the
environment.

### A finding in the backend

All three of the backend's tracked example files, `.env.example`,
`.env.analysis.example` and `.env.crawler.example`, set `CELERY_QUEUES`,
`CELERY_CONCURRENCY` and `CELERY_HOSTNAME`. `Settings` declares none of
them, so copying any example to `.env` makes `Settings()` fail with
three `extra_forbidden` errors before the app starts. The fixture
records this for all three. The live `.env` files don't set those keys,
which is why nothing is broken today. `scripts/worker-entrypoint.sh`
reads them from the process environment, where pydantic-settings
ignores extras, so they belong in the worker's environment rather than
in `.env`. `example_cloud_fixed` is `.env.example` with those three
lines moved to the environment, and it loads. This repo does not change
the backend; the fix is one line in `model_config`
(`extra="ignore"`) or three lines moved out of the examples.

### What is deliberately not here

The process environment is an argument. tuonelang's runtime has no
`getenv` ([docs/RUNTIME-FINDING-2.md](docs/RUNTIME-FINDING-2.md)), so
callers pass it as data: pairs, or `NAME=value` lines via
`dotenv::parse::environ_from_lines`. Also missing: required fields,
nested models and `env_nested_delimiter`, `env_prefix`,
`case_sensitive=True`, secrets directories, `env_parse_none_str`, and
enums, none of which the backend's class uses. Names are lowercased in
ASCII only. Floats follow `web::coerce`: `nan` and `inf` are refused,
and the printed text is the input's digits tidied up rather than
CPython's `repr`, which could differ past fifteen significant digits.
The `Settings` properties that build URLs (`database_url_complete` and
the like) are application code and stay in Python.

---

## `jinja` — the template engine

Every email the backend sends is a Jinja2 template: a child that
`{% extends %}` a base and fills one `{% block %}`, with `{% if %}`
branches, `{{ }}` expressions over nested dicts and one custom filter,
rendered twice — HTML with autoescaping and `Markup` translations, text
without. This port is that engine: the lexer with the two whitespace
options the backend turns on, an evaluator for the expressions the
templates use, and a renderer with inheritance.

```tuo
var l = jinja::template::loader();
jinja::template::add(l, "base.html", base_source);
jinja::template::add(l, "auth/welcome.html", welcome_source);
var ctx = jinja::context::from_json(context_json, safe_paths);
let html = jinja::template::render(l, "auth/welcome.html", ctx);
```

### Status

| Layer | State |
|---|---|
| `jinja::escape` — MarkupSafe's `escape` | ✅ proven |
| `jinja::context` — the context as JSON, with the paths that are `Markup` | ✅ proven |
| `jinja::lexer` — text, `{{ }}`, `{% %}`, `{# #}`; `trim_blocks`, `lstrip_blocks`, `-` and `+` | ✅ proven |
| `jinja::expr` — names with attributes, literals with Python's escapes, comparisons, `not`/`and`/`or`, `a if c else b`, filters; Python's truthiness | ✅ proven |
| `jinja::filters` — the backend's `currency`, and `safe`, `e`, `upper`, `lower`, `trim`, `length`, `default` | ✅ proven |
| `jinja::template` — `if`/`elif`/`else` nesting, `extends` and `block` through any depth, `select_autoescape(["html"])`, the dropped trailing newline | ✅ 100 of 100 captured renders reproduced |

### The oracle is Jinja2 rendering the backend's own templates

`examples/jinja_oracle.py` calls every email function in `app/emails` —
password reset, welcome with and without a verification link, purchases,
payment failures, analysis started and complete, unread message,
extraction complete and failed, VIES success and failure — in English
and Finnish, with names and titles that carry markup, quotes, and
non-ASCII text, and records what Jinja2 3.1.6 rendered through the
backend's own environment: the template, the context it was given as
JSON with the `Markup` paths listed, and the output. The thirty template
sources go into the fixture as shipped. `jinja::demo` renders the same
hundred and the spec holds each to byte equality.

```bash
../shallowflaws/.venv/bin/python examples/jinja_oracle.py   # writes examples/jinja_oracle.json
python3 examples/jinja_fixture.py && tuo fmt src/jinja/fixture.tuo
```

### What the specs pin that a comment cannot

**Whitespace is the hard part.** `trim_blocks` drops one newline after a
block tag or a comment; `lstrip_blocks` drops the blanks from the start
of a line up to one; neither touches `{{ }}`; `keep_trailing_newline` is
off, so one final newline of every template source is dropped. The
difference between `default<p>` and `default\n<p>` is a spec line.

**Escaping is MarkupSafe's**: `&#34;` and `&#39;` for the quotes, and a
`Markup` value — a translation string with author markup, a
pre-escaped greeting — passes through untouched, while the name inside
it was escaped before it got there.

**`{{ x if x else "\u2014" }}`** needs three things at once: the inline
conditional, Python's `\u` escape in a Jinja string literal, and an
undefined name printing as nothing. **`{{ amount | currency(currency) }}`**
is `f"{float(amount):.2f} {currency}"`, so `"12.5"` is `12.50 USD` and
`"nope"` is `nope EUR`.

**`elif` inside an inactive branch stays inactive**, and a branch already
taken keeps `else` from firing — the nested spec, and the four
`tier_reached` renders that first exposed it.

### What is deliberately not here

`for` loops, `set`, `include`, `import`, macros, `with`, `raw`, tests
(`is defined`), subscripts (`x["k"]`), arithmetic, method calls, the
rest of the built-in filters, and the sandbox — none of which the
backend's templates use. An unknown filter leaves its input unchanged
where Jinja would refuse the template. Rounding in `currency` is
decimal, not binary: `0.005` is `0.01` here and `0.01` in CPython too,
but a value that differs in the seventeenth digit could round the other
way. The backend's own translation interpolation
(`_interpolate_translations`) stays in Python: the oracle records its
result as the context.

---

## `log` and `sentry` — what the backend says about itself

The backend logs through Python's `logging` — a logger per module, five
levels, `%`-templates — with a format `app/main.py` chooses by
environment, and ships errors to Sentry through `sentry-sdk`, whose
logging integration turns every log record into a breadcrumb and every
error into an event. The two ports are those two layers, and the seam
between them.

```tuo
let cfg = log::logger::production();
var r = log::record::new("app.tasks.extraction_tasks", log::record::error(), "worker gave up after %d attempts", now_ms);
log::record::int(r, 3);
let _ = log::logger::emit(cfg, 2, r);                       // the JSON line, to stderr
let o = sentry::client::record(sentry, r, "", "", frames);  // a breadcrumb — and, at ERROR, an event
```

### Status

| Layer | State |
|---|---|
| `log::record` — records, levels, `getMessage`'s `%s`/`%d`/`%%`, the arguments with their types | ✅ proven against CPython |
| `log::format` — `asctime`, the development line, the production JSON line | ✅ proven |
| `log::logger` — the root threshold, stderr, an in-memory journal | ✅ proven |
| `sentry::dsn` — the DSN, the envelope endpoint, `X-Sentry-Auth`, the organisation id | ✅ proven against sentry-sdk |
| `sentry::scope` — environment, release, server name, tags, user, the last hundred breadcrumbs, the logging integration's breadcrumb | ✅ proven |
| `sentry::event`, `sentry::envelope` — message, exception, and logged events; the three-line envelope | ✅ 7 of 7 captured envelopes reproduced |
| `sentry::client` — ids, the SNTP clock, the POST | ✅ 12 loopback checks |

### The oracles are CPython and sentry-sdk

`examples/sentry_oracle.py` formats seven records with CPython 3.14's
`logging` under both of the backend's formats, and makes a fixed
sequence of calls — messages, logged records, a logged exception, a
captured one, tags and a user set along the way — against sentry-sdk
2.69 with a transport that keeps the envelopes. What is Python's rather
than the protocol's is stripped from each event (the installed modules,
`sys.argv`, the CPython runtime, the SDK block, the frame locals), and
every id and timestamp is fixed, so the port can be given the same
inputs. `log::demo` and `sentry::demo` make the same records and calls,
and the specs hold the lines and the envelopes to byte equality.

```bash
../shallowflaws/.venv/bin/python examples/sentry_oracle.py   # writes examples/sentry_oracle.json
python3 examples/sentry_fixture.py && tuo fmt src/log/fixture.tuo src/sentry/fixture.tuo
```

### What the specs pin that a comment cannot

**The production log format is not JSON.** `app/main.py` writes
`{"time":"%(asctime)s",…,"message":"%(message)s"}` by hand, so a message
with a quote or a newline produces a line no parser accepts; two of the
seven captured records show it. `log::format::production` escapes, and
the spec shows both what CPython wrote and what this port writes.
`asctime` has a comma before the milliseconds.

**Events are ordered as the SDK orders them.** `message`, `level`, then
`event_id`, `timestamp`, `contexts.trace`, `user` if set,
`transaction_info` (always `{}`), `tags` if set, `breadcrumbs` (always,
`{"values":[]}` when empty), `release`, `environment`, `server_name` —
and for a logged record, `level`, `exception` if one was attached,
`logger`, `logentry` with the template, the formatted text, and the
parameters as typed JSON (`[3]`, `["memory"]`). `CRITICAL` is `fatal`.

**Breadcrumbs differ by origin.** The logging integration writes `type`,
`level`, `category` (the logger's name), `message`, `timestamp`, `data`
— with the handler's `asctime` copied into `data`, because the backend's
format uses it; `add_breadcrumb` writes `category`, `message`, `level`,
`data`, `timestamp`, `type: "default"`. An ERROR record's event is made
before the record joins the breadcrumbs. The hundred-and-first
breadcrumb drops the first.

**The envelope is three lines and a newline**: a header with the event
id, `sent_at`, and a `trace` block carrying the environment, release,
public key, and organisation id (from `o123456.ingest…`); an item header
with `content_type` and the payload's byte length; the payload.

### What is deliberately not here

Envelopes are sent uncompressed (the SDK gzips them; Sentry accepts
both). Stack frames are what the caller names — there is no runtime
reflection to read a stack. Not modelled: tracing and transactions
(the backend samples 20 %; the `contexts.trace` ids identify a request
and nothing more), sessions, attachments, `before_send`, sampling,
retries and the transport queue, the Celery and FastAPI integrations'
own tags, and `logging`'s handlers, filters, and per-logger levels
beyond the root threshold. Timestamps are whole seconds from SNTP.

---

## `s3` — the R2 half of boto3

The backend keeps uploads and extraction results in Cloudflare R2 and,
in development, in a local MinIO — both speak S3. Of boto3's thousands
of operations it calls seven: `put_object`, `get_object`, `head_object`,
`delete_object`, `list_objects_v2` behind a paginator, `delete_objects`,
and `generate_presigned_url` for a download and an upload. This port is
those seven, on the crate's own HTTP and HTTPS clients, with every byte
boto3 would send — the SigV4 signature included — reproduced from a
capture of boto3 itself.

```tuo
let target = s3::request::target(endpoint, access_key, secret_key, "auto", bucket);
let c = s3::client::new(target, 10000);
let stored = s3::client::put(c, "extraction/7/result.csv", csv, "text/csv");
let url = s3::client::presigned_get(c, "extraction/7/result.csv", "text/csv", "attachment; filename=\"result.csv\"", 900);
let keys = s3::client::list(c, "extraction/7/docs/", 1000, pages);
let swept = s3::client::delete_many(c, keys);
```

### Status

| Layer | State |
|---|---|
| `s3::crc32` — CRC-32, as `x-amz-checksum-crc32` carries it | ✅ proven |
| `s3::sigv4` — canonical request, string to sign, signing key, `Authorization`, presigned queries | ✅ proven against boto3's signatures |
| `s3::request` — the seven calls as bytes, `aws-chunked` and whole-body uploads, `create_bucket`/`delete_bucket` for tests | ✅ 22 of 22 captured requests reproduced |
| `s3::xml` — listings, batch-delete results, errors | ✅ proven |
| `s3::client` — the calls on the wire, the clock from SNTP, errors as `Code` and `Message` | ✅ 35 live checks against MinIO |

### The oracle is boto3 itself

`examples/s3_oracle.py` builds the backend's client exactly as
`get_r2_client` does — `s3v4`, path-style addressing, region `auto` — in
`shallowflaws`'s virtualenv (boto3 1.43.98), freezes botocore's clock,
uses the AWS documentation's example credentials, and makes each call
against an R2-shaped HTTPS endpoint and the docker compose MinIO over
HTTP. A `before-send` hook records what would have left the process:
method, URL, headers, body. `src/s3/fixture.tuo` is the recording;
`s3::demo` makes the same calls through `s3::request` and one spec holds
URL, headers, and body to byte equality.

```bash
../shallowflaws/.venv/bin/python examples/s3_oracle.py   # writes examples/s3_oracle.json
python3 examples/s3_fixture.py && tuo fmt src/s3/fixture.tuo
```

### What the specs pin that a comment cannot

**The signature is over exactly these bytes.** Path encoded once
(`logo one.png` is `logo%20one.png`), query values encoded
(`extraction%2F7%2Fdocs%2F`), pairs sorted by name for signing but sent in
the order boto3 adds them, headers lowercased and sorted with `host`
among them, and the credential scope `20260922/auto/s3/aws4_request`. A
presigned URL is the same signature with the `X-Amz-*` parameters in the
query, `UNSIGNED-PAYLOAD` as the digest, and the signed headers reduced
to `host` — or `content-type;host` for an upload, which is why the
uploader must send the content type it was signed with.

**Uploads differ by scheme.** Over HTTPS boto3 sends `aws-chunked`: one
chunk, a zero chunk, the CRC-32 as a trailer, `STREAMING-UNSIGNED-PAYLOAD-TRAILER`
as the digest, no `Content-Length`. Over HTTP it sends the body whole,
the CRC-32 in a header, and the body's SHA-256 signed. Both are
reproduced; the client sends the whole-body form on either scheme
(see below).

**The empty body has a checksum too**: `AAAAAA==`, and `Content-Length: 0`
on a PUT or DELETE but not on a GET. `?delete` is sent bare, signed as
`delete=`.

**Listings are decoded as botocore decodes them.** The request asks for
`encoding-type=url`, so `b & c+d.pdf` comes back as `b+%26+c%2Bd.pdf`;
`+` is a space, then `%XX`.

### The live oracle

`examples/s3.tuo` runs against the MinIO that `shallowflaws/docker` starts,
in a bucket it creates and deletes: the seven calls, a listing of three
keys paged two at a time by continuation token, a presigned download
fetched by a plain `http::client::get` with the response headers it asked
for honoured, a presigned upload accepted with the signed content type
and refused with another, a wrong CRC-32 refused under
`UNSIGNED-PAYLOAD`, a wrong signature and a wrong secret refused, and a
batch delete of everything under a prefix.

### What is deliberately not here

The client sends every upload whole, never `aws-chunked`: the HTTP
client frames a body by `Content-Length`, and S3, R2, and MinIO all take
the whole-body form. Not modelled: multipart uploads, copy, versioning,
bucket policies, `list_objects` v1, virtual-host addressing, retries,
and the SES half of boto3 (`send_email`), which is a different service
signed the same way.

---

## `sql` — SQLAlchemy's Core, and Alembic's chain

The backend talks to PostgreSQL through SQLAlchemy: 218 `select`s, 53
`delete`s, 35 `update`s, all built from Python expressions and compiled
for asyncpg. [`tuonelang-db`](../tuonelang-db) already speaks the wire
protocol; this port is the layer above it that the roadmap asked for — a
query builder, row access, transactions, a pool, migrations — and the one
thing below it that a stock server demands and the adapter stops short
of: SCRAM-SHA-256.

The ORM's identity map and lazy loading are not here, by the roadmap's
own reasoning: they need capturing closures and recursive types. What is
here is Core — and the statement text is SQLAlchemy's own, byte for
byte, so a query log or a `pg_stat_statements` row reads the same from
either backend.

```tuo
var q = sql::select::new();
sql::select::column(q, sql::clause::col(users, "id"));
sql::select::column(q, sql::clause::col(users, "email"));
sql::select::filter(q, sql::clause::is_true(sql::clause::col(users, "active")));
sql::select::filter(q, sql::clause::ilike(sql::clause::col(users, "name"), pattern));
sql::select::order_by(q, sql::clause::desc(sql::clause::col(users, "created_at")));
sql::select::limit(q, 25);
let result = sql::session::execute(s, sql::select::render(q));
// SELECT users.id, users.email \nFROM users \nWHERE users.active IS true
//   AND users.name ILIKE $1::VARCHAR ORDER BY users.created_at DESC \n LIMIT $2::INTEGER
```

### Status

| Layer | State |
|---|---|
| `sql::table` — a table as data; `CREATE TABLE`, indexes, drops as SQLAlchemy emits them | ✅ proven |
| `sql::clause` — expressions: comparisons, `IN`, `BETWEEN`, `LIKE`, `and_`/`or_`/`not_`, functions, arithmetic, labels, subqueries | ✅ proven |
| `sql::select`, `sql::write` — SELECT with joins, grouping, ordering, paging, `FOR UPDATE`; INSERT with `ON CONFLICT` and `RETURNING`; UPDATE; DELETE | ✅ proven |
| `sql::migrate` — Alembic's revision chain, planned as data, rendered as `alembic upgrade --sql` renders it | ✅ proven against Alembic 1.20 |
| `sql::demo` — all 117 oracle statements rebuilt | ✅ 117 of 117, text and parameters |
| `sql::scram`, `sql::url` — SCRAM-SHA-256's messages; `DATABASE_URL` | ✅ proven against RFC 7677 |
| `sql::row` — `scalar_one_or_none`, `first`, cells by column name | ✅ proven |
| `sql::session`, `sql::pool` — login (SCRAM, MD5, cleartext), NULL parameters, nested transactions, running migrations; a pool with pre-ping and reset-on-return | ✅ 51 live checks against PostgreSQL 18 |

### The oracle is SQLAlchemy itself

`examples/sql_oracle.py` writes 117 statements in SQLAlchemy — the
constructs the backend's services use, and the edges around them — and
compiles each with the asyncpg dialect, in `shallowflaws`'s own
virtualenv (SQLAlchemy 2.0.54, Alembic 1.20.0). Four more are whole
migration scripts from Alembic's offline mode. It records the text and
the positional parameters as `src/sql/fixture.tuo`. `sql::demo::build`
writes the same statements with the tuonelang builder, case by case
under the same name, and one spec holds the two to byte equality. It was
broken on purpose once to see the spec fail. The demo doubles as a
phrase book: find the SQLAlchemy spelling in the oracle script, and the
tuonelang spelling is the branch of the same name.

```bash
../shallowflaws/.venv/bin/python examples/sql_oracle.py   # rewrites src/sql/fixture.tuo
```

### What the specs pin that a comment cannot

**Parameters are not numbered in text order.** SQLAlchemy expands an `IN`
list after compiling the rest, so its members take the *last* numbers:
`… AND users.id IN ($7::INTEGER, $8::INTEGER, $9::INTEGER) ORDER BY … LIMIT
$5::INTEGER OFFSET $6::INTEGER`, with the parameters sent in numeric
order. A clause here is text with marker bytes and its parameters beside
it, numbered only at `render`, which is what makes that reproducible —
and the live oracle checks the values still land on the right
placeholders.

**`not_` rewrites; it does not wrap.** `not_(a == b)` is `a != b`,
`not_(a < b)` is `a >= b`, `not_(x.in_(…))` is `(x NOT IN (…))` *with*
the parentheses, `not_(not_(active))` is `active`, and only a
conjunction becomes `NOT (… AND …)`. An empty `IN` is `IN (NULL) AND (1
!= 1)` — valid SQL that matches nothing — and its negation is `(x NOT IN
(NULL) OR (1 = 1))`.

**Every parameter is cast, and the cast is not always the column's.**
`$1::VARCHAR` even for a `Text` column; `$1::BIGINT` for an int against
a `BigInteger`, but `$1::INTEGER` for an int against a `Float` or a
`Numeric`; `$1::NUMERIC(10, 2)` for the same int as an INSERT value.
`== True` is written inline as `= true`; `== None` is `IS NULL`.

**Anonymous labels share a counter with parameters.** Two unlabelled
`coalesce(…, 0)` columns are `coalesce_1` and `coalesce_3`, because each
bound `0` took a number in between. The backend reads such columns by
position, but a port that labelled them `coalesce_2` would not be the
same statement.

**The layout's whitespace is part of the text.** `" \nFROM "`, `GROUP
BY` and `ORDER BY` staying on the line before, `" \n LIMIT "`, and an
`OFFSET` alone as `"\n LIMIT ALL OFFSET "` with no space before the
newline. `SET name=$1` has no spaces; `DO UPDATE SET name = $3` does.

**An INSERT returns the key it did not name.** `insert(users).values(email=…)`
compiles with `RETURNING users.id`; give `id` a value and the clause is
gone. **DDL matches too**: `SERIAL` for a lone integer key and
`BIGSERIAL` for a big one, `DEFAULT` before `NOT NULL`, the primary key,
then uniques, then foreign keys, tabs and trailing spaces included.

**Migrations are Alembic's.** The version table's DDL, `INSERT … RETURNING`
for the first stamp, `UPDATE` between, `DELETE` back to base, and the
`-- Running upgrade  -> 1a2b3c4d5e6f` comment with its two spaces. A
database migrated here can be picked up by Alembic, and the reverse.

**SCRAM against RFC 7677 §3**: the client-final message with its proof,
the server signature accepted, and one flipped character in it refused.
A challenge whose nonce does not extend the client's is refused.

### The live oracle

`examples/sql-test/server.sh` creates a PostgreSQL cluster in a temporary
directory, on port 54329, with three roles — one per password method —
and deletes it afterwards. `examples/sql.tuo` then logs in all three
ways; is refused with `28P01` for a wrong password; creates the oracle's
tables from `sql::table::create`; inserts every column kind with a NULL
among them and reads them back typed; stores `'; DROP TABLE users; --`
as data; pages with late-numbered `IN` members; aggregates, joins,
correlates; hits a unique violation (`23505`) and carries on; rolls back
a transaction, rolls back a savepoint inside one and keeps the outer
work; upgrades to head, downgrades, and watches a revision that fails
half-way leave *nothing* behind; and drives the pool — exhaustion, reuse
of the same server process, rollback of an abandoned transaction on
release, and replacement of a connection the server killed.

### What is deliberately not here

**No ORM**: no identity map, no unit of work, no relationships or
`selectinload`; a row mapper is a function you write once per model over
`sql::row`. **No TLS to the database**: a URL with `sslmode=require` is
refused rather than downgraded. **One thread**: the pool refuses at once
when exhausted, where QueuePool would wait. **Names are trusted, values
never are**: table, column, and label names enter the text unquoted, as
SQLAlchemy leaves lower-case names, and must come from the program;
every value travels out of band. **Floats are sent by their spelling**
(`sql::clause::number("1.5")`). **Not modelled:** `CASE`, `CAST`, window
functions, CTEs, `UNION`, aliases and self-joins, multi-row `VALUES`,
composite foreign keys, PostGIS, branching migrations, autogenerate.
`SASLprep` is not applied, so SCRAM credentials should be ASCII.

`src/pg` and `src/db` are `tuonelang-db`'s adapter, vendored
byte-identical at its commit `6d9971f`.

---

## `web` — FastAPI's request path

The backend is 107 FastAPI routes over Pydantic models. What a client of
it sees is decided by four things: which route a path and method reach,
what the models make of the input, what a refusal looks like, and what
the handler returns. The first three are the framework, and they are
this port: `web::route` resolves as Starlette does, `web::schema`
validates as Pydantic does in its default lax mode, and `web::errors`
renders FastAPI's 422 — the `{"detail":[{"type","loc","msg","input","ctx"}]}`
body the React frontend maps onto form fields — byte for byte.

### Status

| Layer | State |
|---|---|
| `web::json` — a JSON reader that keeps source spans, with CPython's error names and positions; a writer | ✅ proven |
| `web::coerce` — lax `int`/`float`/`bool` conversion, character counts, `email-validator`'s checks and reasons | ✅ proven against Pydantic 2.13 |
| `web::schema`, `web::errors` — models as data, validation of bodies and of query and path parameters, the 422 body | ✅ proven |
| `web::query`, `web::route` — query strings; ordered routes, path parameters, 404, 405 with `Allow`, the trailing-slash 307 | ✅ proven |
| `web::request`, `web::response` — the handler's view of a request; JSON, `detail`, and refusal responses | ✅ proven |
| `web::demo` — a FastAPI application reimplemented on the above | ✅ 107 of 107 captured responses reproduced, in specs and over a socket |

### The oracle is FastAPI itself

`examples/web_oracle.py` is a FastAPI app shaped like the backend — a
registration model with the constraints of
`JobApplicantRegistrationRequest`, a search with validated query
parameters, path parameters, routes whose order matters — and a list of
107 requests. Run in `shallowflaws`'s own virtualenv it records what
FastAPI 0.141, Pydantic 2.13, Starlette 1.6, and CPython 3.14 answered;
`src/web/fixture.tuo` is that recording. `web::demo` is the same app on
`web::*`, and its spec replays every request and compares status,
`Allow`, `Location`, and body. It was broken on purpose once to see the
spec fail. `examples/web.tuo` then serves `web::demo::handle` behind
`http::server` and replays all 107 down one kept-alive connection.

```bash
cd examples
../../shallowflaws/.venv/bin/python web_oracle.py   # writes oracle.json
python3 web_fixture.py && tuo fmt ../src/web/fixture.tuo   # rewrites the fixture
```

### What the specs pin that a comment cannot

**Invalid JSON fails where CPython says it fails.** FastAPI's 422 for a
malformed body carries `loc: ["body", N]` and CPython's message. The
reader is structured like `json.decoder`, so `{"email":"a@b.co",}` is
"Illegal trailing comma before end of object" at 17, `{"age":01}` is
"Expecting ',' delimiter" at 8 — the `0` parsed, the `1` did not belong —
and positions count characters, not bytes, so an `é` before the error is
one. Eighteen such cases are asserted.

**Lax mode is generous in exact ways.** `"30"`, `30.0`, and `true` are
all valid for an `int` field; `30.5` is `int_from_float`, `"thirty"` is
`int_parsing`, `[1]` is `int_type`. `"yes"`, `"On"`, `1`, and `1.0` are
`True`; `" yes "` and `2` are not. `"2.00"` is an int and `"2."` is not;
`"1_0"` is ten and `"1__0"` is an error. Every one of these was probed
against Pydantic first and is a spec line.

**An error echoes its input, exactly.** `"input":91.5`, `"input":-91`,
`"input":{"email":"jane@example.com","tags":[1,2]}` — compact, with the
number's own spelling, which is why the reader keeps spans rather than
floats. `ctx` is typed by the field: `{"le":90.0}` for a float,
`{"lt":150}` for an int, while the message says `90` either way.
Lengths count characters: seven `é` are too short for `min_length=8`,
eight are not.

**Email refusals give `email-validator`'s reason, in its order.** No
`@`-sign, nothing before it, nothing after it, invalid characters (listed,
sorted, a space shown as `SPACE`), the period rules, the hyphen rules, a
label over 63 characters, no period in the domain, a numeric top-level
domain, a reserved one. The domain is lowercased; the local part is not.

**Routing is Starlette's, where it is surprising too.** Order is the
only precedence, so `/jobs/search` must be registered before
`/jobs/{job_id}`. A parameter is matched after percent-decoding, so
`logo%20one.png` arrives as `logo one.png` and `a%2Fb` does not match at
all. `/jobs/5/` is a 307 to `/jobs/5` with the query kept, even when the
method would then be refused. `HEAD` is not implied by `GET`.

### What is deliberately not here

**Handlers are dispatched by the application**, with a `match` on the
slot `resolve` returns: v0's growable arrays cannot hold function values
(the finding `examples/router` documents), so a route table cannot carry
them. **Two departures from Starlette, both stated in `web::route`:**
`Allow` lists every method registered for the path rather than the first
route's, and the 307's `Location` is a path rather than an absolute URL.
**Three from Pydantic, stated in `web::coerce`:** integers beyond 64 bits
are refused, `nan` and `inf` are refused, and a float is rendered from
its source spelling rather than by shortest round-trip. **Not modelled:**
nested models, enums and literals, dates, `extra="forbid"`, custom
validators (a handler calls its own after `validate_body`), headers and
cookies as parameters, form bodies, dependency injection, OpenAPI,
middleware, CORS, WebSockets. Email addresses are the ASCII rules with
non-ASCII bytes allowed through: no IDNA, no display names, no quoted
local parts. The 107 routes themselves are the application, and they
wait on the query layer.

---

## `http` — the wire under everything

In production `shallowflaws` is uvicorn on port 8000 behind Caddy, which
terminates TLS and forwards plain HTTP/1.1 — so a plain HTTP/1.1 server is
exactly the production shape, and a plain client is the layer TLS will sit
on. This port is both, over one pure message layer: `http::message` frames
and parses, `http::url` takes URLs apart, `http::client` resolves names
through this crate's own `dns::resolver` and follows redirects, and
`http::server` accepts, reads, hands the request to a handler, and keeps
the connection alive for the next one.

### Status

| Layer | State |
|---|---|
| `http::message` — start lines, headers, RFC 9112 §6.3 body framing, chunked, building | ✅ proven against server bytes |
| `http::url` — `http://host[:port]/path?query`, percent-encoding, `urlencode` | ✅ proven |
| `http::client` — resolve, connect, one request, read to the parser's word, redirects | ✅ 11 live checks through DNS |
| `http::server` — accept, read, handle, keep-alive, 400/408/413 on its own | ✅ 18 loopback checks, served and fetched in one process |

### What the specs pin that a comment cannot

**Which of four framings applies.** RFC 9112 §6.3 decides a body's length
by an ordered list — no body for `HEAD`/1xx/204/304, then
`Transfer-Encoding`, then `Content-Length`, then "until close" for a
response and "none" for a request. `http::message::body_rule` is that list
and each step is spec'd, including the two that matter for security: a
request carrying **both** `Transfer-Encoding` and `Content-Length` is
invalid (the request-smuggling shape), and two `Content-Length` values that
disagree are invalid. The server answers both with `400` before any handler
runs; the loopback oracle sends the smuggling shape and checks.

**The parser says how much to read.** As with `redis::resp`,
`http::message::needed` is pure and returns `0`, `-1`, "until close", or a
lower bound on the bytes still missing — exact for a `Content-Length` body
and for each chunk. Both effect layers loop on that number and contain no
framing logic; a chunked Cloudflare page cut at byte 400 is spec'd to need
exactly 462 more.

**A header cannot be injected.** `http::message::header_line` refuses —
writes nothing for — a name that is not a token or a value containing
`\r` or `\n`, so a user-controlled string cannot end the header block or
add a `Set-Cookie` of its own. The spec asserts the empty result.

**Redirects change the method the way the RFC says.** `303` always becomes
`GET`; `301`/`302` do for `POST`; `307`/`308` never. A `Location` that is a
path is resolved against the origin; a relative one stops the chain with
the last response in hand. A redirect loop ends after
`max_redirects` with the last `302`, not a hang.

### The two oracles

`examples/http.tuo` listens on an ephemeral loopback port, forks a server
and a client with `std::sync::par_map`, and joins them: a 200 000-byte body
each way, a chunked response dechunked, `302` and `303` followed, two
pipelined requests on one kept-alive connection answered in order, a
`Connection: close` honoured, a malformed request line and the smuggling
shape both `400`. It needs no network and `run-tests.sh` runs it by
default. `examples/http_live.tuo` resolves `example.com` through
`dns::resolver`, fetches it, follows httpbin's redirect, posts JSON to it,
confirms an unresolvable name fails cleanly, and fetches `https://example.com/`
through the root store.

### What is deliberately not here

One request per client
connection — the server keeps connections alive, the client does not pool
them, and `http::message::message_end` is what a pool would loop on. One
connection at a time on the server; `par_map` could fork accepted
connections but cannot share a listener's state without an effect. No
HTTP/2, no `Expect: 100-continue`, no compression, no `Upgrade`. The
`router` and validation layers the roadmap lists next sit on top of
`http::server`'s handler, which receives the raw request and returns the
raw response.

### Compiler findings

One since fixed, one open (`docs/COMPILER-FINDING-3.md`: a `Str` borrowed
from an array element and returned dangles in native code while the
interpreter reads it correctly — never return such a borrow).

#### The first, since fixed

Writing the loopback oracle surfaced a code-generation refusal: a
temporary owned value in the right operand of `&&` or `||` failed MIR
verification natively while `tuo check` accepted it. The same bug was
found and fixed independently in tuonelang the same day; the reduction and
its resolution are in [`docs/COMPILER-FINDING.md`](docs/COMPILER-FINDING.md).

---

## `dns` — name resolution

The resolver ADR-0017 says belongs *in tuonelang* on the UDP primitives,
rather than in the runtime shim. It replaces `socket.getaddrinfo` — the name
resolution every HTTP client, database driver, and API call needs before it
can open a connection.

### Status

| Layer | State |
|---|---|
| `dns::wire` — big-endian codec | ✅ proven |
| `dns::name` — labels and compression pointers | ✅ proven, including the attacks |
| `dns::message` — header, flags, query building | ✅ proven |
| `dns::record` — answer walk, A records | ✅ proven |
| `dns::resolver` — the effect boundary | ✅ proven; ✅ resolves real names |

The live lookup was blocked until 2026-09-08 by a runtime bug this crate
found: `udp_bind` bound to loopback, which severs all outbound UDP. ADR-0017
was amended and the runtime fixed that day; the finding, its C-level
reduction, and the resolution are kept in
[`docs/RUNTIME-FINDING.md`](docs/RUNTIME-FINDING.md). A `tuo` binary built
before the fix still fails every lookup with `send failed`.

### Why DNS was the first port

It is small enough to finish, it needs nothing outside the v0 core, and it
is almost entirely *parsing untrusted bytes* — which is where colocated specs
earn their keep. A DNS resolver reads attacker-influenced input on every
single call, so its correctness properties are security properties.

### The three things the specs pin that a comment cannot

**1. Decompression terminates.** RFC 1035 §4.1.4 lets a name end in a pointer
to somewhere earlier in the message. A pointer that aims at itself, or at
another pointer aiming back, is the classic decompression denial of service.
`dns::name::decode` makes it structurally impossible rather than carefully
avoided: every pointer must aim **strictly backwards**, so each hop lands nearer
zero and a cycle cannot be constructed at all.

```tuo
then std::string::as_str(decode_pointer_cycle()) == "!";
```

That this spec *returns* is the proof. A resolver that loops here does not fail
the test — it never finishes it.

**2. A name's wire length is not its text length.** A pointer-terminated name
occupies two bytes however long the name it denotes, so a record walk that
advanced by the decoded text would desynchronise and misread every later
record.

```tuo
then compressed_len_at(13) == 6;    // not the 15 characters it decodes to
```

**3. RDLENGTH is attacker-chosen.** An `A` record claiming a length other than
4 is refused rather than read as whatever four bytes happen to follow it, and
one claiming more rdata than the datagram holds is refused rather than read
past the end.

```tuo
then std::string::as_str(lying_rdlength(65535)) == "!";
```

`truncated_at` runs *every prefix* of a real response through the whole parser.
None of them may trap, and the specs returning is what proves it.

### What the resolver checks

`dns::resolver::classify` is pure, so the security judgement is spec'd rather
than asserted:

| Check | Why |
|---|---|
| The message id matches the one sent | The forgery defence. An off-path attacker must guess it — and the ids come from `std::rt::random_byte`, never a counter. |
| `QR` is set | A query reflected back is not an answer. |
| `TC` is its own outcome | A truncated response is a *partial* one. Treating it as complete is how a resolver silently drops records — so it is reported, not ignored. |
| `NXDOMAIN` is distinct from failure | It is a definitive answer. Retrying it asks a question already settled. |

### Speed

`examples/dns_bench.tuo` and `examples/dns_bench.py` run the same workloads
on the same bytes. The reply is `www.apple.com A` as 1.1.1.1 answered it on
2026-10-03: three CNAMEs, then the A, with every name compressed. Each line
prints a check of its result: the query's hex, the outcome and address, or
the decoded name. Every check agrees. The Python side times dnspython 2.8.0,
which the backend carried until October 2026, and also a stdlib `struct`
codec that walks the message exactly as the port does. The second column
shows what Python itself costs, and the third what the library adds.
These are best-of-three times in nanoseconds per operation, with the port
and Python interleaved. The port was compiled with `tuo --release` from
tuonelang `5eec11b` (tuonelang#482, LLVM 23). Python is CPython 3.15.3, on arm64.

| Workload | Port | Python, stdlib codec | dnspython |
|---|---|---|---|
| build query `www.example.com A` | **156** | 568 | 16,354 |
| classify + first A, `www.apple.com` reply | **230** | 1,420 | 101,576 |
| decode a name, two pointer hops | **29** | 887 | 5,095 |
| live: lookup `example.com` via 1.1.1.1 | 7.5 ms | 7.6 ms | 7.9 ms |

The codec is 4 to 30 times faster than the same walk in Python, and 100 to
440 times faster than dnspython, which builds a full `Message` of `RRset`s
to read one address. None of that matters to a live lookup. The network
round trip is about 7.5 ms on every side. For reference, `getaddrinfo`
answers in about 150 µs from the system resolver's cache, a cache the port
does not have (see below).

### What is deliberately not here

`AAAA` and `CNAME` are parsed as types but not yet resolved to addresses;
`dns::record` reads `A` records only. There is no cache — a TTL is decoded but
nothing yet honours it. And there is no TCP fallback, so a truncated response
is reported rather than retried. Each is additive on what is here.

---

## Layout

```
src/dns/wire.tuo         byte order, with Option decoders for short datagrams
src/dns/name.tuo         labels, the 63/255 limits, compression pointers
src/dns/message.tuo      the 12-byte header and the packed flags word
src/dns/record.tuo       the answer walk and A-record extraction
src/dns/resolver.tuo     the effect boundary: sockets in, judgement pure
examples/resolve.tuo     the live oracle (needs UDP to port 53)
examples/dns_bench.tuo   the codec and a live lookup timed natively (--release)
examples/dns_bench.py    the same workloads with a stdlib codec and dnspython

src/argon2/word.tuo      64-bit words on a trapping Int; little-endian bytes
src/argon2/blake2b.tuo   BLAKE2b (RFC 7693), unkeyed, any digest length
src/argon2/hprime.tuo    the variable-length hash H' (RFC 9106 §3.3)
src/argon2/block.tuo     the 1024-byte block, GB, P, G, and the flat memory
src/argon2/index.tuo     which earlier block each new one references (§3.4)
src/argon2/hash.tuo      the Argon2 operation (§3.2) and its parameters
src/argon2/phc.tuo       the $argon2id$… string: encode, decode, verify
src/argon2/password.tuo  shallowflaws's hash_password / verify_password
examples/argon2.tuo      the native oracle (no network)
examples/argon2_bench.tuo the port timed natively (--release)
examples/argon2_bench.py  the same workloads with hashlib, argon2-cffi, and auth_utils.py

src/redis/resp.tuo       RESP2: encode a command, parse a reply, say what is missing
src/redis/command.tuo    the commands Celery and slowapi send, as bytes
src/redis/url.tuo        redis:// and rediss:// URLs
src/redis/client.tuo     the effect boundary: open, send, read one reply, close
examples/redis.tuo       the live oracle (needs the docker compose redis on 6380)

src/http/message.tuo     HTTP/1.1: start lines, headers, body framing, chunked, building
src/http/fixture.tuo     responses Cloudflare and gunicorn sent, byte for byte
src/http/url.tuo         http:// URLs, percent-encoding, urlencode
src/http/client.tuo      resolve through dns, connect, one request, redirects
src/http/server.tuo      accept, read under the parser's direction, handle, keep alive
examples/http.tuo        the loopback oracle: server and client in one process
examples/http_live.tuo   the live oracle: public servers through dns::resolver

src/web/json.tuo         a span-keeping JSON reader with CPython's errors; a writer
src/web/coerce.tuo       Pydantic's lax conversions; email-validator's checks
src/web/errors.tuo       FastAPI's 422 body
src/web/schema.tuo       request models as data; validation of bodies and parameters
src/web/query.tuo        query strings
src/web/route.tuo        the route table, resolved as Starlette resolves
src/web/request.tuo      a parsed request; is it JSON; the bearer token
src/web/response.tuo     JSON, detail, 422, 404/405/307, HEAD
src/web/fixture.tuo      107 responses captured from FastAPI (generated)
src/web/demo.tuo         the oracle's FastAPI app, reimplemented
examples/web.tuo         the socket oracle: web::demo behind http::server
examples/web_oracle.py   the FastAPI app and requests the fixture was captured from
examples/web_fixture.py  oracle.json to src/web/fixture.tuo

src/jinja/escape.tuo     MarkupSafe's escape
src/jinja/context.tuo    the context as JSON; the Markup paths
src/jinja/lexer.tuo      text, output, block, comment; the whitespace rules
src/jinja/expr.tuo       the expression evaluator
src/jinja/filters.tuo    currency, and a few built-ins
src/jinja/template.tuo   the renderer: if/elif/else, extends, block
src/jinja/fixture.tuo    30 templates and 100 renders by Jinja2 (generated)
src/jinja/demo.tuo       the same 100, rendered here
examples/jinja_oracle.py     the backend's email functions, recorded
examples/jinja_fixture.py    jinja_oracle.json to src/jinja/fixture.tuo

src/dotenv/parse.tuo     python-dotenv's grammar; dotenv_values with ${…}
src/dotenv/fixture.tuo   29 .env texts as python-dotenv read them (generated)
src/dotenv/demo.tuo      the same 29, read here
src/settings/schema.tuo  a BaseSettings class as data: kinds, defaults, aliases
src/settings/load.tuo    the sources, lax binding, extras; load_path
src/settings/fixture.tuo the backend's 93 fields and 33 instantiations (generated)
src/settings/demo.tuo    the same 33, loaded here
examples/settings.tuo    the native oracle: every case, and a .env read from disk
examples/settings-test/  the .env that oracle reads
examples/settings_oracle.py  python-dotenv and the backend's Settings, recorded
examples/settings_fixture.py settings_oracle.json to the two fixtures

src/inflate/huffman.tuo  canonical Huffman codes, as zlib's inflate_table accepts them
src/inflate/raw.tuo      RFC 1951, with zlib's errors in zlib's order
src/inflate/zlib.tuo     zlib.decompress: the RFC 1950 wrapper, Adler-32, CRC-32
src/inflate/fixture.tuo  82 streams and what zlib made of them (generated)
src/inflate/demo.tuo     the same 82, decompressed here; hex
src/zip/text.tuo         UTF-8 with CPython's errors, cp437, repr of str and bytes
src/zip/archive.tuo      zipfile: the end record, ZIP64, the directory, zf.read
src/zip/fixture.tuo      54 archives as zipfile opened and read them (generated)
src/zip/demo.tuo         the same 54, opened and read here
examples/inflate.tuo     the native oracle: every stream, the large ones from files
examples/zip.tuo         the native oracle: every archive
examples/zip-test/inflate/  the seven captured streams too large to hold inline
examples/zip_oracle.py   zlib and zipfile, recorded
examples/zip_fixture.py  zip_oracle.json to the two fixtures and the stream files

src/numpy/ieee.tuo       binary64/binary32 patterns, exact scaling, sqrt, rint, floor, ceil
src/numpy/dtype.tuo      bool, int64, float32, float64; promotion and NEP 50
src/numpy/ndarray.tuo    the array; reshape, expand_dims, squeeze, ravel, astype, arange
src/numpy/ufunc.tuo      broadcasting, elementwise operations, where, clip, round
src/numpy/reduce.tuo     sum and mean in numpy's order; max, min, argmax, argmin
src/numpy/sort.tuo       stable sort and argsort, take, take_along_axis
src/numpy/fixture.tuo    488 expressions and what numpy made of them (generated)
src/numpy/demo.tuo       the expression syntax, evaluated by the port
examples/numpy.tuo       the native oracle: every captured expression
examples/numpy_sqrt.tuo  sqrt against its digit-by-digit reference, 43 million roots
examples/numpy_bench.tuo the port timed natively (--release)
examples/numpy_bench.py  the same workloads with numpy, and matching.py with torch
examples/numpy_oracle.py numpy 2.5.3, recorded
examples/numpy_fixture.py numpy_oracle.json to src/numpy/fixture.tuo

src/celery/task.tuo      task states, outcomes, fixed and exponential backoff
src/celery/routing.tuo   the eight queues and task_routes, exact before glob
src/celery/broker.tuo    FIFO per queue, ETA gating, prefetch=1, acks_late
src/celery/registry.tuo  the 14 task names, each policy transcribed from its decorator
src/celery/beat.tuo      the 7-entry beat_schedule
src/celery/worker.tuo    reserve, run, ack or requeue; the drain report
src/celery/stats.tuo     per-queue and per-outcome snapshot, as JSON
src/celery/api.tuo       /health, /stats, /jobs over TCP, every wait bounded
src/celery/engine.tuo    the seeded workload, serial and on a thread pool
examples/celery.tuo      the native oracle: the pool must match the serial engine
examples/celery_serve.tuo the monitoring API on :8077

src/ratelimit/item.tuo   limits: parse_many, repr, key_for, the fixed window's arithmetic
src/ratelimit/memory.tuo MemoryStorage and the fixed window on it
src/ratelimit/redis.tuo  RedisStorage as a conversation: EVALSHA, NOSCRIPT, GET/TTL, DEL
src/ratelimit/limiter.tuo slowapi: the plan, the check, view_rate_limit, the 429, headers
src/ratelimit/fixture.tuo 63 strings, 9 scripts, 16 Redis calls, 103 requests (generated)
src/ratelimit/demo.tuo   the oracle's four FastAPI applications, reimplemented
src/ratelimit/client.tuo the effect boundary: the conversation and the check over a socket
examples/ratelimit.tuo   the native oracle: every captured case (no network)
examples/ratelimit_live.tuo  the live oracle (needs the docker compose redis on 6380)
examples/ratelimit_oracle.py limits and slowapi with a frozen clock, recorded
examples/ratelimit_fixture.py ratelimit_oracle.json to src/ratelimit/fixture.tuo

src/log/record.tuo       records, levels, getMessage, params as JSON
src/log/format.tuo       asctime and the two line formats
src/log/logger.tuo       the root threshold, emit to a descriptor, a journal
src/log/fixture.tuo      7 records as CPython formatted them (generated)
src/log/demo.tuo         the same 7, built here
src/sentry/dsn.tuo       the DSN, the endpoint, the auth header
src/sentry/scope.tuo     tags, user, breadcrumbs, the logging integration's crumb
src/sentry/event.tuo     message, exception, and logged events
src/sentry/envelope.tuo  the envelope
src/sentry/fixture.tuo   7 envelopes as sentry-sdk serialized them (generated)
src/sentry/demo.tuo      the same sequence, replayed
src/sentry/client.tuo    ids, the SNTP clock, the POST
examples/sentry.tuo      the loopback oracle: a Sentry-shaped receiver and the client
examples/sentry_oracle.py    CPython logging and sentry-sdk, recorded
examples/sentry_fixture.py   sentry_oracle.json to the two fixtures

src/s3/crc32.tuo         CRC-32, base64
src/s3/sigv4.tuo         AWS Signature Version 4: headers and presigned queries
src/s3/request.tuo       the seven calls as bytes; aws-chunked and whole-body uploads
src/s3/fixture.tuo       22 requests captured from boto3 (generated)
src/s3/demo.tuo          the same 22, built here
src/s3/xml.tuo           listings, delete results, errors
src/s3/client.tuo        the effect boundary: send, read, the SNTP clock
examples/s3.tuo          the live oracle (needs the docker compose MinIO on 9000)
examples/s3_oracle.py    boto3 with a frozen clock, recording what it sends
examples/s3_fixture.py   s3_oracle.json to src/s3/fixture.tuo

src/sql/table.tuo        tables as data; CREATE TABLE, indexes, drops
src/sql/clause.tuo       expressions as text with deferred parameters; render
src/sql/select.tuo       SELECT
src/sql/write.tuo        INSERT, UPDATE, DELETE
src/sql/migrate.tuo      Alembic's revision chain as a plan and as a script
src/sql/fixture.tuo      117 statements compiled by SQLAlchemy and Alembic (generated)
src/sql/demo.tuo         the same 117, built here
src/sql/scram.tuo        SCRAM-SHA-256, the client's messages
src/sql/url.tuo          postgresql+driver:// URLs
src/sql/row.tuo          one_or_none, first, cells by name
src/sql/session.tuo      login, execute with NULLs, nested transactions, migrate
src/sql/pool.tuo         a connection pool: pre-ping, reset on return
src/pg/, src/db/         tuonelang-db's PostgreSQL adapter, vendored
examples/sql.tuo         the live oracle, against a throwaway PostgreSQL
examples/sql_oracle.py   the SQLAlchemy statements the fixture is compiled from
examples/sql-test/       server.sh: create, start, and delete the test cluster

src/tls/handshake.tuo    the client's half of the handshake, as pure data; Trust
src/tls/client.tuo       the session: handshake over a socket, bytes over records
src/tls/clock.tuo        the time of day over SNTP
src/tls/fixture.tuo      RFC 8448's trace, and the test certificate and its key
examples/tls.tuo         the loopback oracle: this client against std::tls
examples/tls_openssl.tuo the interop oracle: this client against three openssl s_servers
examples/https_live.tuo  the live oracle: https:// to Stripe, Sentry, Cloudflare
examples/tls-test/       the test certificates and chains as PEM, for openssl s_server

src/x509/certificate.tuo the fields of a certificate a client needs, read strictly
src/x509/chain.tuo       flat certificate lists, and the walk to a root
src/x509/name.tuo        DNS name matching, wildcards as RFC 6125 allows
src/x509/time.tuo        UTCTime and GeneralizedTime to Unix seconds
src/x509/roots.tuo       19 roots from the Mozilla bundle
src/x509/fixture.tuo     three test PKIs and five captured public chains
src/ec/field.tuo         Barrett reduction, Knuth division, pow, invert
src/ec/curve.tuo         Jacobian group law, spec'd on a 19-point curve
src/ec/p256.tuo          NIST P-256
src/ec/p384.tuo          NIST P-384
src/ec/ecdsa.tuo         ECDSA verification, strict DER signatures
src/rsa/verify.tuo       PKCS#1 v1.5 and RSASSA-PSS verification
src/crypto/sha384.tuo    SHA-384 on std::sha512's parts
examples/x509.tuo        the native oracle: RFC 6979, the test PKIs, captured chains

docs/COMPILER-FINDING.md the && / || temporary native codegen refused (fixed upstream)
docs/COMPILER-FINDING-2.md a local shadowing a module path drops the function silently

docs/RUNTIME-FINDING.md  the udp_bind finding, and its resolution
docs/RUNTIME-FINDING-2.md there is no getenv; the environment is an argument
```

`src/std_bits.tuo`, `src/std_str.tuo`, `src/std_net.tuo`, `src/std_crypto.tuo`,
`src/std_ct.tuo`, `src/std_sync.tuo`, and — for the TLS client — `std_tls`,
`std_hkdf`, `std_chacha`, `std_x25519`, `std_ed25519`, `std_der`,
`std_sha512`, and `std_bignum`, and — for `settings::load::load_path` —
`std_fs` are **verbatim copies** of the catalog modules in
`crates/tuo-stdlib/src/std/`, vendored because v0 has no registry and passed
as compiler inputs — exactly as `examples/postgres-auth` documents. They are
byte-identical; edit the catalog, not these, and they are excluded from
`fmt --check` for that reason. `std_crypto` is here for SHA-256 (the
backend's pre-hash), Base64, hex, and the constant-time `verify`; `std_ct`
is what that `verify` is built on; `std_sync` is `par_map`, which the HTTP
loopback oracle forks its server and client with.
