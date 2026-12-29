#!/usr/bin/env python3
"""Validate the CineForge storyboard interchange format."""
import argparse, json, math
from pathlib import Path

def number(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)

def validate(data):
    errors=[]
    if not isinstance(data,dict): return ['Manifest must be an object']
    duration=data.get('duration')
    if not number(duration) or duration<=0: errors.append('duration must be positive')
    cast=data.get('characters',[])
    if not isinstance(cast,list): return errors+['characters must be a list']
    ids=set()
    for c in cast:
        if not isinstance(c,dict) or not isinstance(c.get('id'),str) or not c['id'].strip() or not isinstance(c.get('description'),str) or not c['description'].strip(): errors.append('Every character needs id and description'); continue
        if c['id'] in ids: errors.append('Duplicate character: '+c['id'])
        ids.add(c['id'])
    shots=data.get('shots')
    if not isinstance(shots,list) or not shots: return errors+['shots must be a nonempty list']
    last=0; seen=set()
    for i,s in enumerate(shots):
        prefix=f'Shot {i+1}: '
        if not isinstance(s,dict): errors.append(prefix+'must be an object'); continue
        ident=s.get('id')
        if not isinstance(ident,str) or not ident.strip() or ident in seen: errors.append(prefix+'id must be unique and nonempty')
        else: seen.add(ident)
        start,end=s.get('start'),s.get('end')
        if not number(start) or not number(end) or start<0 or end<=start: errors.append(prefix+'invalid timing')
        else:
            if abs(start-last)>1e-6: errors.append(prefix+'gap or overlap')
            last=end
        refs=s.get('characters',[])
        if not isinstance(refs,list) or any(not isinstance(r,str) or r not in ids for r in refs): errors.append(prefix+'unknown character reference')
        for key in ('camera','action'):
            if not isinstance(s.get(key),str) or not s[key].strip(): errors.append(prefix+key+' is required')
    if number(duration) and abs(last-duration)>1e-6: errors.append('Last shot must end at duration')
    return errors

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('manifest',type=Path);a=p.parse_args()
    try: errors=validate(json.loads(a.manifest.read_text()))
    except (OSError,ValueError) as e: p.error(str(e))
    if errors: p.error('; '.join(errors))
    print('Storyboard valid')
if __name__=='__main__': main()
