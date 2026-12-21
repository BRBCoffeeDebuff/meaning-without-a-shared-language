"""Recreate the exact public inputs locally; do not redistribute third-party data."""
import argparse, hashlib, re, urllib.request
from pathlib import Path
P='72dabc1235f2a04897b29ca861796b07db1f36b1'
BASE=f'https://huggingface.co/datasets/tadad/twkm-maya-glyphs/resolve/{P}/data'
U='https://raw.githubusercontent.com/unicode-org/unicodetools/main/unicodetools/data/ucd/17.0.0/Unikemet.txt'
EXPECTED={
'graphs.parquet':'23a650101b97eb18cf3479c0b50e919e1c1d4ddd148f9a85e8c17b4bf0ee1647',
'signs.parquet':'eae8b41977ca299a5f7acc0274cfe76b5fd487ef69bf6b0f76b7af36de18a83f',
'decipherments.parquet':'00a4a40d9282003f5d72db38ce32f036223291e22ad758395ae60c12c935c2eb',
'egyptian-functions.tsv':'e3706302c133e033f06f781eba296e5f4ffcc21e721c1f15097d7c87f02686f1'}
def get(url):
    req=urllib.request.Request(url,headers={'User-Agent':'meaning-without-a-shared-language/reproducibility'})
    with urllib.request.urlopen(req) as f:return f.read()
def put(path,b):
    h=hashlib.sha256(b).hexdigest()
    if h!=EXPECTED[path.name]:raise ValueError(f'{path}: changed source ({h})')
    path.write_bytes(b)
def main():
    p=argparse.ArgumentParser();p.add_argument('output',type=Path);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
    for t in ('graphs','signs','decipherments'):
        put(a.output/(t+'.parquet'),get(f'{BASE}/{t}/train-00000-of-00001.parquet'))
    b=get(U);blob=hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
    if blob!='27e05e5248794d2a4881f698b88cae2569945209':raise ValueError('Unikemet Git blob changed')
    lines=[l for l in b.decode('utf-8').splitlines() if re.match(r'^U\+13[0-4][0-9A-F]{2}\tkEH_(Func|UniK|HG)\t',l)]
    put(a.output/'egyptian-functions.tsv', ('\n'.join(lines)+'\n').encode())
if __name__=='__main__':main()
