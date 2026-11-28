"""Download official external assets and verify SHA256; never ship them in source."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from engine.download import fetch

def sha256(path):
    with Path(path).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()

def install_asset(asset,root,cache_root=None):
    target=Path(root)/asset['path']
    if target.exists():
        if sha256(target)!=asset['sha256']:raise ValueError(f'Existing asset checksum mismatch; preserve/move it before retry: {target}')
        return 'verified_existing'
    target.parent.mkdir(parents=True,exist_ok=True)
    if cache_root is not None:
        cached=Path(cache_root)/asset['path']
        if cached.is_file():
            if sha256(cached)!=asset['sha256']:raise ValueError(f'Cache checksum mismatch: {cached}')
            shutil.copy2(cached,target)
            if sha256(target)!=asset['sha256']:raise ValueError('Copied asset checksum mismatch')
            return 'verified_cache_copy'
    fetch(asset['url'],target,workers=4,block=8*1024*1024,expected_sha256=asset['sha256'])
    return 'official_url_download'

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache-root',type=Path,help='optional read-only local data/weights cache; all bytes hashed before and after copying')
    parser.add_argument('--include-base',action='store_true',help='optional training base; unnecessary for inference')
    args=parser.parse_args(argv);records=[]
    for asset in json.loads((ROOT/'configs/weights.json').read_text()):
        if asset['optional_training_only'] and not args.include_base:continue
        method=install_asset(asset,ROOT/'data/weights',args.cache_root)
        record={**asset,'method':method,'bytes':(ROOT/'data/weights'/asset['path']).stat().st_size};records.append(record)
        print(json.dumps(record),flush=True)
    output=ROOT/'results/weight_verification.json';output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(records,indent=2)+'\n')
if __name__=='__main__':main()
