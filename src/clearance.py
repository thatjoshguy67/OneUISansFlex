"""Add measured pair clearances to the 1.111 positioning store."""
import json
from itertools import product
from pathlib import Path

from fontTools.otlLib.builder import buildPairPosGlyphs, buildValue
from fontTools.varLib.builder import buildVarData, buildVarDevTable, buildVarRegion

from positioning import lookup


def apply_spacing(font, filename='clearance.json', widths=(100,80,125)):
    # Rows hold additional design units in this order, optical size fastest.
    # Each cell covers the full grade range. Keep GRAD out of the lookup.
    axes = {'wght': (400, 100, 900), 'wdth': widths,
            'ital': (0, 1), 'ROND': (0, 100), 'opsz': (18, 8, 144)}
    grid = list(product(*axes.values()))
    table = font['GDEF'].table.VarStore
    regions = table.VarRegionList
    indices = []
    tags = [a.axisTag for a in font['fvar'].axes]
    for location in grid[1:]:
        support = {}
        for tag, v in zip(axes, location):
            default = axes[tag][0]
            if v != default:
                if tag == 'wdth' and widths == (100,60,125,151) and v > default:
                    # The Classic wide master peaks halfway along the
                    # positive avar segment. 151 starts growing there.
                    support[tag] = (0,.5,1) if v == 125 else (.5,1,1)
                else:
                    support[tag] = (-1, -1, 0) if v < default else (0, 1, 1)
        indices.append(len(regions.Region))
        regions.Region.append(buildVarRegion(support, tags))
    regions.RegionCount = len(regions.Region)

    values = json.loads(Path(__file__).with_name(filename).read_text())
    pairs, devices = {}, {}
    for key, row in values.items():
        assert len(row) == len(grid) and min(row) >= 0
        # Tensor differences convert absolute samples to additive deltas.
        delta = dict(zip(grid, row))
        for j, (default, *_) in enumerate(axes.values()):
            for loc in grid:
                if loc[j] != default:
                    delta[loc] -= delta[loc[:j] + (default,) + loc[j+1:]]
        item = tuple(delta[loc] for loc in grid[1:])
        index = (len(table.VarData) << 16) | devices.setdefault(item, len(devices))
        value = buildValue(dict(XAdvance=row[0], XAdvDevice=buildVarDevTable(index)))
        pairs[tuple(key.split())] = value, None
    table.VarData.append(buildVarData(indices, list(devices)))
    table.VarDataCount = len(table.VarData)
    index = lookup(font, buildPairPosGlyphs(pairs, font.getReverseGlyphMap()), flags=8)
    for record in font['GPOS'].table.FeatureList.FeatureRecord:
        if record.FeatureTag == 'kern':
            record.Feature.LookupListIndex.append(index)
            record.Feature.LookupCount = len(record.Feature.LookupListIndex)
