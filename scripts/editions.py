"""Collect HTTPS sources. Promote validated public editions with immutable payloads."""
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'web' / 'data'
CFG = json.loads((ROOT / 'config.json').read_text())

def check(valid,message):
    if not valid:
        raise ValueError(message)

def read(url):
    return subprocess.check_output(['curl','--fail','--silent','--show-error','--location',
        '--proto','=https','--proto-redir','=https','--retry','2','--max-time','150',url])

def encoded(obj):
    return (json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()

def hashof(data):
    return hashlib.sha256(data).hexdigest()

def write(path,data):
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        f.write(data)
    os.replace(f.name,path)

def publish(payload,source_hashes,keys,folder=DATA):
    archive=folder/'archive'
    archive.mkdir(parents=True,exist_ok=True)
    path=folder/'status.json'
    items=json.loads(path.read_bytes())['editions'] if path.exists() else []
    for e in items:
        check(hashof((folder/e['file']).read_bytes())==e['sha256'],'archived edition corrupted')
    if items:
        prior=json.loads((folder/items[-1]['file']).read_bytes())
        check(payload['asof']>=prior['asof'],'source date regressed')
        check(set(prior['regions'])<=set(payload['regions']),'region lost')
    check(len(keys)==len(set(keys)) and all(k in payload['regions']+payload.get('ages',[]) for k in keys),'check shortcuts')
    payload=dict(payload,shortcuts=keys)
    data=encoded(payload)
    stamp=dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')
    status=dict(checked_at=stamp,asof=payload['asof'],regions=len(payload['regions']),
                sha256=hashof(data),source_sha256=source_hashes)
    if not items or items[-1]['sha256']!=status['sha256']:
        name='archive/'+status['sha256']+'.json'
        if not (folder/name).exists():
            write(folder/name,data)
        check((folder/name).read_bytes()==data,'snapshot checksum mismatch')
        items.append(dict(status,file=name))
    write(path,encoded(dict(status,editions=items)))
    print(stamp,status['asof'],status['regions'],'regions in',len(items),'editions')
