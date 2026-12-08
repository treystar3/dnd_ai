"""(f903) A reply sent while a declared request body is unread first reads that body and throws it away, so the reply is not
lost when the connection closes; ui/gui/server.py and ui/gui/phone_http.py call it."""
import time

DRAIN, WAIT, CHUNK = 1 << 20, 2.0, 65536          # transport limits, not game numbers: at most 1 MiB and 2 s drained for one reply


def declared(headers) -> int | None:
    """The body's declared length: 0 when none is declared, None when it cannot be known (a Transfer-Encoding, two lengths, a
    length that is not a whole number written in ASCII digits, or one too long for int())."""
    if headers.get("Transfer-Encoding"):
        return None
    lengths = headers.get_all("Content-Length") or []
    if not lengths:
        return 0
    text = lengths[0].strip() if len(lengths) == 1 else ""
    if not (text.isascii() and text.isdigit()):
        return None
    try:
        return int(text)
    except ValueError:
        return None


def settle(handler, left: int | None) -> None:
    """Before a reply sent while `left` bytes of the body are unread: read and throw them away (not when their number is unknown
    or over DRAIN), within WAIT seconds in all and each read within the socket's own timeout, and close the connection after."""
    handler.close_connection = True
    if not left or left > DRAIN:
        return
    sock = handler.connection
    before = sock.gettimeout()
    end = time.monotonic() + WAIT
    try:
        while left > 0:
            remaining = end - time.monotonic()
            if remaining <= 0:
                break
            sock.settimeout(min(remaining, before) if before else remaining)
            got = handler.rfile.read1(min(CHUNK, left))
            if not got:
                break
            left -= len(got)
    except (OSError, ValueError):
        pass
    finally:
        try:
            sock.settimeout(before)
        except OSError:
            pass
