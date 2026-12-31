import json,base64,numpy as np
def cargar(f='/home/claude/w/prado/escena.jsonl'):
    r=dict(geo={},out=[],tex={},mon=None)
    for l in open(f):
        o=json.loads(l);k=o.pop('k')
        if k=='mon':r['mon']=o['v']
        elif k=='out':r['out'].append(o)
        else:r[k][o['id']]=o
    return r
