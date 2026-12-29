#!/usr/bin/env python3
"""Inspect actual media metadata; return nonzero for mismatched expectations."""
import argparse,json,subprocess
from fractions import Fraction
from pathlib import Path

def compare(meta,width=None,height=None,duration=None,fps=None):
    videos=[s for s in meta.get('streams',[]) if s.get('codec_type')=='video' and not s.get('disposition',{}).get('attached_pic')]
    if not videos: return {'errors':['No video stream']}
    v=videos[0]
    rate=float(Fraction(v.get('avg_frame_rate','0/1'))) if v.get('avg_frame_rate') not in (None,'0/0','N/A') else 0
    try: seconds=float(v.get('duration') or meta.get('format',{}).get('duration'))
    except (TypeError,ValueError): seconds=None
    out={'width':v.get('width'),'height':v.get('height'),'fps':rate,'duration':seconds,'codec':v.get('codec_name'),'audio':any(s.get('codec_type')=='audio' for s in meta['streams']),'errors':[]}
    for k,expected,tol in [('width',width,0),('height',height,0),('fps',fps,.05),('duration',duration,max(.1,2/rate) if rate else .1)]:
        if expected is not None and (out[k] is None or abs(out[k]-expected)>tol):out['errors'].append(f'{k}: expected {expected}, got {out[k]}')
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('video',type=Path);p.add_argument('--width',type=int);p.add_argument('--height',type=int);p.add_argument('--duration',type=float);p.add_argument('--fps',type=float);a=p.parse_args()
    meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(a.video.resolve())]));r=compare(meta,a.width,a.height,a.duration,a.fps);print(json.dumps(r,indent=2));raise SystemExit(bool(r['errors']))
if __name__=='__main__':main()
