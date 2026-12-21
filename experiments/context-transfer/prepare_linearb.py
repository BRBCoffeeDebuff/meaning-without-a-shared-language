"""Rebuild tablet incidence from the pinned public Linear B transcription CSV."""
from collections import Counter, defaultdict
from pathlib import Path
import argparse, hashlib, json, re, unicodedata, urllib.request

COMMIT = "50099082190f2b0b98ad5e15fc35cfed51161587"
URL = f"https://raw.githubusercontent.com/InsiderPhD/Linear-B-Dataset/{COMMIT}/tablet-sets/tablets.csv"
SHA = "0a1e6acaabf73b8232fab89e95fc64024202027f4681f20cf71d2084cd2da0ea"

# Transcription aliases mapped to the standard ideogram inventory. Letters f/m
# distinguish independently encoded sign forms. Exclude unsexed OVIS/CAP etc.
ALIASES = {
    "VIR":"100", "MUL":"102", "EQU":"105", "EQUf":"105F", "EQUm":"105M",
    "OVISf":"106F", "OVISm":"106M", "CAPf":"107F", "CAPm":"107M",
    "SUSf":"108F", "SUSm":"108M", "BOSf":"109F", "BOSm":"109M",
    "GRA":"120", "HORD":"121", "OLIV":"122", "AROM":"123", "CYP":"125",
    "OLE":"130", "VIN":"131", "AES":"140", "AUR":"141", "LANA":"145",
    "CORN":"151", "TELA":"159", "TUN":"162", "ARM":"163", "LUNA":"173",
    "ARB":"176", "GAL":"191", "ALV":"225", "HAS":"230", "SAG":"231",
    "PUG":"233", "BIG":"240", "CUR":"241", "CAPS":"242", "ROTA":"243"
}
# Unicode names-list cross references explicitly mark these syllables as
# functioning as ideograms as well. Retain in context but exclude as gold.
DUAL = {"ju","mu","ni","qi","sa","au","ra3"}

def inventory():
    keys, roles, numbers = {}, {}, {}
    for cp in range(0x10000, 0x10100):
        name = unicodedata.name(chr(cp), "")
        m = re.fullmatch(r"LINEAR B (SYLLABLE|SYMBOL|IDEOGRAM|MONOGRAM) (?:VESSEL )?B(\d+[FM]?)(?: (.+))?", name)
        if not m:
            continue
        kind, number, label = m.groups()
        code = hex(cp)
        number = number.lstrip("0")
        numbers[number] = code
        keys["*" + number.lower()] = code
        if "VESSEL" in name:
            keys["*" + number + "VAS"] = code
        if kind == "SYLLABLE":
            keys[label.lower()] = code
            if label.lower() not in DUAL:
                roles[code] = 0
        if kind == "IDEOGRAM":
            roles[code] = 1
    for alias, number in ALIASES.items():
        code = numbers[number]
        assert roles[code] == 1
        keys[alias] = code
    return keys, roles

def parse(b, out):
    assert hashlib.sha256(b).hexdigest() == SHA, "source changed"
    records = b.decode("utf-8").splitlines()
    assert records[0] == 'identifier;location;series;inscription;original'
    originals = defaultdict(set)
    for line in records[1:]:
        ident, site, series, stripped, original = line.split(";", 4)
        originals[ident.strip()].add(original.strip())
    # A site and number sometimes have multiple series assignments. Omit all
    # collisions. Joins across entries cannot be fully resolved here.
    numbered = {k:(k.split()[0],re.search(r"\d+", k).group()) for k in originals if re.search(r"\d+", k)}
    keys, roles = inventory()
    count = Counter(numbered.values())
    stats, inc = Counter(), []
    stats.update({"input_rows":len(records)-1, "unique_identifiers":len(originals)})
    for ident, versions in sorted(originals.items()):
        if ident not in numbered:
            stats["no_number"] += 1
            continue
        if len(versions) != 1 or count[numbered[ident]] != 1:
            stats["conflict_or_repeated_site_number"] += 1
            continue
        s = next(iter(versions))
        if re.search(r"\b[A-Z][a-z]{3,}|\b(?:see|there|side|and|fragment|publication|also|the|tablet|reclassified|typo|storage|from|joined)\b", s):
            stats["possible_commentary"] += 1
            continue
        # Drop line IDs such as .a and .1a. Match only complete tokens.
        # Parenthesized readings are included, unknown signs are skipped.
        s = re.sub(r"(?<!\w)\.(?:\d+[a-zA-Z]*|[a-zA-Z])\b", " ", s)
        tokens = re.findall(r"(?<![\w*])(?:\*\d+[a-zA-Z]*|[a-zA-Z]+\d*)(?!\w)", s)
        vals = Counter(keys[k] for k in tokens if k in keys)
        if not vals:
            stats["no_mapped_sign"] += 1
            continue
        inc.extend((ident, code, n) for code,n in sorted(vals.items()))
        stats["units"] += 1
    observed = Counter(code for unit,code,n in inc)
    site_counts = Counter(ident.split()[0] for ident in {r[0] for r in inc})
    summary = dict(stats, sign_types=len(observed), edges=len(inc), tokens=sum(n for _,_,n in inc),
                   sites=dict(sorted(site_counts.items())), sha256_source=SHA,
                   support={str(k):dict(Counter(str(roles[c]) for c,n in observed.items() if c in roles and n>=k))
                            for k in (1,2,3,5,10)})
    out.mkdir(parents=True, exist_ok=True)
    (out/"incidence.tsv").write_text("unit\tsign\tcount\n"+"".join(f"{u}\t{c}\t{n}\n" for u,c,n in inc),encoding="utf-8")
    (out/"roles.tsv").write_text("sign\trole\n"+"".join(f"{c}\t{roles[c]}\n" for c in sorted(observed) if c in roles),encoding="utf-8")
    (out/"audit.json").write_text(json.dumps(summary,indent=2)+"\n", encoding="utf-8")
    print(json.dumps(summary))

if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("output", type=Path)
    p.add_argument("--source", type=Path, help="local copy of tablets.csv")
    a=p.parse_args()
    source=a.source.read_bytes() if a.source else urllib.request.urlopen(URL, timeout=90).read()
    parse(source, a.output)
