"""Lossless packing of variable kerning and full web deliveries."""
from io import BytesIO
from struct import pack_into

import brotli
from fontTools.otlLib.optimize.gpos import compact, is_really_zero
from fontTools.ttLib.woff2 import WOFF2Reader


def pairs(lookup):
    # Expand non-empty cells to glyph pairs, including the variation
    # indices. Class zero on the right is empty in the source. First-side
    # coverage is disjoint, so splitting a table cannot change precedence.
    result = {}
    seen = set()
    for ext in lookup.SubTable:
        sub = getattr(ext, 'ExtSubTable', ext)
        if sub.LookupType != 2 or sub.Format != 2:
            continue
        assert seen.isdisjoint(sub.Coverage.glyphs)
        seen.update(sub.Coverage.glyphs)
        right = {}
        for name, index in sub.ClassDef2.classDefs.items():
            right.setdefault(index, []).append(name)
        for first in sub.Coverage.glyphs:
            index = sub.ClassDef1.classDefs.get(first, 0)
            row = sub.Class1Record[index].Class2Record
            assert is_really_zero(row[0])
            for j, cell in enumerate(row):
                if not is_really_zero(cell):
                    for second in right[j]:
                        result[first, second] = cell.Value1, cell.Value2
    return result


def kerning(font):
    lookups = font['GPOS'].table.LookupList.Lookup
    before = [pairs(lookup) for lookup in lookups]
    compact(font, level=9)
    for prev, lookup in zip(before, lookups, strict=True):
        assert pairs(lookup) == prev


def repack(path):
    # The full font exceeds Brotli's default 4 MiB window. Keep FontTools'
    # directory and transforms, changing only the stream and length fields.
    data = path.read_bytes()
    stream = BytesIO(data)
    reader = WOFF2Reader(stream)
    assert not reader.metaLength and not reader.privLength
    payload = reader.transformBuffer.getvalue()
    compressed = brotli.compress(payload, mode=brotli.MODE_FONT, lgwin=24)
    start = stream.tell() - reader.totalCompressedSize
    out = bytearray(data[:start]) + compressed
    out.extend(bytes(-len(out) % 4))
    if len(out) < len(data):
        pack_into('>I', out, 8, len(out))
        pack_into('>I', out, 20, len(compressed))
        assert WOFF2Reader(BytesIO(out)).transformBuffer.getvalue() == payload
        path.write_bytes(out)
