"""Records of DraculasCastle.esp that `GameAssets castle` does not export yet, read straight from the staged plugin.

Read-only, data only: message boxes (MESG text and button labels), quest stages and objective texts (QUST), and the
placed references whose scripts (VMAD) include a given script. The plugin is the staged copy of
`dotnet run --project src/DraculasCastleFix -- stage` (work/original/DraculasCastle.esp); a missing copy is an error.

FormIDs are returned as the 6-digit id the docs and the images show (load-order byte masked off).
"""
import struct
import zlib
from functools import cache
from pathlib import Path

import data

PLUGIN = data.ROOT / "work" / "original" / data.PLUGIN
COMPRESSED = 0x00040000


def _subrecords(body):
    out, i, big = [], 0, None
    while i < len(body):
        sig, size = body[i:i + 4].decode("ascii"), struct.unpack_from("<H", body, i + 4)[0]
        i += 6
        if sig == "XXXX":
            big = struct.unpack_from("<I", body, i)[0]
            i += 4
            continue
        if big is not None:
            size, big = big, None
        out.append((sig, body[i:i + size]))
        i += size
    return out


def _records(buf, start, end):
    pos = start
    while pos < end:
        sig = buf[pos:pos + 4]
        size = struct.unpack_from("<I", buf, pos + 4)[0]
        if sig == b"GRUP":
            yield from _records(buf, pos + 24, pos + size)
            pos += size
            continue
        flags, form_id = struct.unpack_from("<II", buf, pos + 8)
        body = buf[pos + 24:pos + 24 + size]
        if flags & COMPRESSED:
            body = zlib.decompress(body[4:])
        yield sig.decode("ascii"), form_id, _subrecords(body)
        pos += 24 + size


def _zstring(raw):
    return raw.rstrip(b"\0").decode("cp1252")


def _fid(form_id):
    return f"{form_id & 0xFFFFFF:06X}"


@cache
def _plugin():
    path = Path(PLUGIN)
    if not path.exists():
        raise FileNotFoundError(f"{path} missing: stage it (dotnet run --project src/DraculasCastleFix -- stage)")
    buf = path.read_bytes()
    data.expect(buf[:4] == b"TES4", f"{path}: not a plugin")
    header_size = struct.unpack_from("<I", buf, 4)[0]
    flags = struct.unpack_from("<I", buf, 8)[0]
    data.expect(not flags & 0x80, f"{path}: localized plugin, strings are not in the file")
    return list(_records(buf, 24 + header_size, len(buf)))


def _edid(subs):
    return next((_zstring(d) for s, d in subs if s == "EDID"), None)


def _record(sig, editor_id):
    found = [(fid, subs) for s, fid, subs in _plugin() if s == sig and _edid(subs) == editor_id]
    data.expect(len(found) == 1, f"{sig} {editor_id}: {len(found)} in {data.PLUGIN}, expected one")
    return found[0]


def message(editor_id):
    """{'formId', 'text', 'buttons'} of a MESG record: its text (DESC) and button labels (ITXT), in order."""
    fid, subs = _record("MESG", editor_id)
    return {"formId": _fid(fid), "text": next(_zstring(d) for s, d in subs if s == "DESC"),
            "buttons": [_zstring(d) for s, d in subs if s == "ITXT"]}


def objectives(editor_id):
    """{objective index: display text} of a quest."""
    _, subs = _record("QUST", editor_id)
    out, index = {}, None
    for sig, raw in subs:
        if sig == "QOBJ":
            index = struct.unpack_from("<H", raw)[0]
        elif sig == "NNAM" and index is not None:
            out[index] = _zstring(raw)
            index = None
    return out


def stages(editor_id):
    """Stage indices of a quest, in plugin order."""
    _, subs = _record("QUST", editor_id)
    return [struct.unpack_from("<H", raw)[0] for sig, raw in subs if sig == "INDX"]


def refs_with_script(script):
    """[(reference id, base id)] of the placed actors and objects whose VMAD lists `script`, in plugin order."""
    needle = struct.pack("<H", len(script)) + script.encode("ascii")
    out = []
    for sig, fid, subs in _plugin():
        if sig in ("ACHR", "REFR"):
            vmad = next((d for s, d in subs if s == "VMAD"), b"")
            if needle in vmad:
                base = next(d for s, d in subs if s == "NAME")
                out.append((_fid(fid), _fid(struct.unpack("<I", base)[0])))
    return out
