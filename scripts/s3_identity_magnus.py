"""Extract only published observation keys from the archived MAGNUS v1 HTML."""
import hashlib
from html import unescape
from pathlib import Path
import re
import sys

import yaml


def table(text, anchor):
    start = f'<figure id="{anchor}"'
    if text.count(start) != 1:
        raise ValueError("missing or duplicate table")
    fragment = text.split(start)[1].split("</figure>")[0]
    for row in re.findall(r"<tr\b.*?</tr>", fragment, re.S):
        cells = re.findall(r"<td\b.*?>(.*?)</td>", row, re.S)
        if cells:
            yield [" ".join(unescape(re.sub("<.*?>", "", c)).split()) for c in cells]


def keys(payload):
    text = payload.decode()
    fields, programmes = {}, {}
    field = ""
    for name, cube, *_ in table(text, "S2.T1"):
        field = name.upper() or field
        if not cube:  # continuation of the previous row's proposal list
            continue
        if not field or not cube.startswith("ADP.") or cube in fields:
            raise ValueError("ambiguous cube")
        fields[cube] = field
    for name, _, _, camera, band, proposal, _ in table(text, "S3.T2"):
        if camera == "ACS/WFC" and band == "F814W":
            if not name or not proposal.isdigit():
                raise ValueError("missing Hubble programme")
            programmes.setdefault(name.upper(), set()).add(proposal)
    if not fields or not programmes or programmes.keys() - set(fields.values()):
        raise ValueError("table alignment")
    return dict(html_sha256=hashlib.sha256(payload).hexdigest(), cubes=fields,
                acs_f814w={k: sorted(v) for k, v in programmes.items()})


if __name__ == "__main__":
    data = keys(Path(sys.argv[1]).read_bytes())
    if len(sys.argv) == 3:
        if data != yaml.safe_load(Path(sys.argv[2]).read_text())["magnus"]:
            raise ValueError("publication changed")
        print("MAGNUS HTML and observation keys match")
    else:
        print(yaml.safe_dump(dict(magnus=data), sort_keys=False), end="")
