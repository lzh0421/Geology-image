"""Blank, deliberately incomplete templates. Never transfer simulated overlays into field data."""
from pathlib import Path
import json


def blanks(out, kinds):
    fields = {
        "well": (
            "depth,curve_1",
            dict(
                well=None,
                datum=None,
                unit=None,
                tracks=[
                    dict(
                        column="curve_1",
                        short=None,
                        name=None,
                        unit=None,
                        limits=[None, None],
                        scale="linear",
                    )
                ],
            ),
        ),
        "scatter": (
            "x,y,group",
            dict(xlabel=None, xunit=None, ylabel=None, yunit=None, groups={}, yscale="linear"),
        ),
        "map": (
            "x,y,value",
            dict(horizontal_unit="km", crs=None, north_up=None, field=None, unit=None),
        ),
        "slice": (
            "x,y,s0",
            dict(
                horizontal_unit="km",
                crs=None,
                north_up=None,
                field=None,
                unit=None,
                slice_mode=None,
                level_name=None,
                level_unit=None,
                levels=[None],
            ),
        ),
        "section": (
            "block,x,y,z0,z1",
            dict(
                horizontal_unit="km",
                depth_unit="m",
                datum=None,
                layers=[dict(name=None, lith=None)],
            ),
        ),
        "model": (
            "block,x,y,z0,z1",
            dict(
                horizontal_unit="km",
                depth_unit="m",
                datum=None,
                crs=None,
                north_up=None,
                layers=[dict(name=None, lith=None)],
            ),
        ),
        "seismic": (
            "x,y,value",
            dict(
                horizontal_unit="km", yname=None, yunit=None, polarity=None, field=None, unit=None
            ),
        ),
    }
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    result = []
    for kind in dict.fromkeys(kinds):
        header, options = fields[kind]
        f = out / (kind + ".json")
        g = f.with_suffix(".csv")
        g.write_text(header + "\n", encoding="utf8")
        spec = dict(
            schema=1, kind=kind, synthetic=False, data=g.name, source=None, caption=None, **options
        )
        f.write_text(json.dumps(spec, indent=2) + "\n", encoding="utf8")
        result.append(f)
    return result
