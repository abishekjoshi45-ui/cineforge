import importlib.util,json,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def load(skill,script):
    spec=importlib.util.spec_from_file_location(skill+'_'+script,ROOT/'skills'/skill/'scripts'/(script+'.py'))
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module

import numpy as np
board=load('storyboard-planner','validate')
render=load('cinematic-3d','render')
qc=load('render-quality-check','check')
class StoryboardTests(unittest.TestCase):
    def sample(self):return json.loads((ROOT/'skills/storyboard-planner/assets/storyboard.json').read_text())
    def test_example(self):self.assertEqual(board.validate(self.sample()),[])
    def test_gap(self):
        d=self.sample();d['shots'][1]['start']=3.2;self.assertTrue(board.validate(d))
    def test_unknown_character(self):
        d=self.sample();d['shots'][0]['characters']=['missing'];self.assertTrue(board.validate(d))
    def test_bad_end(self):
        d=self.sample();d['shots'][-1]['end']=5;self.assertTrue(board.validate(d))
    def test_bad_manifest(self):self.assertTrue(board.validate([]))
class RenderTests(unittest.TestCase):
    def config(self):return json.loads((ROOT/'skills/cinematic-3d/assets/bridge.json').read_text())
    def test_camera_projection(self):
        p=render.project([[0,0,0]],np.array([0,-5,1]),np.array([0,0,0]),360,640)
        self.assertTrue(np.allclose(p[0][0],[180,320]))
    def test_frame_motion(self):
        c=render.validate(self.config());a=render.render_frame(c,0);b=render.render_frame(c,1)
        self.assertEqual(a.size,(360,640));self.assertNotEqual(a.tobytes(),b.tobytes())
    def test_bad_resolution(self):
        c=self.config();c['width']=361
        with self.assertRaises(ValueError):render.validate(c)
    def test_export_smoke(self):
        with tempfile.TemporaryDirectory() as t:
            t=Path(t);c=self.config();c.update(width=144,height=256,fps=8,duration=.5);(t/'scene.json').write_text(json.dumps(c))
            subprocess.run([sys.executable,str(ROOT/'skills/cinematic-3d/scripts/render.py'),str(t/'scene.json'),str(t/'out.mp4')],check=True)
            meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(t/'out.mp4')]))
            self.assertEqual(qc.compare(meta,144,256,.5,8)['errors'],[])
class QCTests(unittest.TestCase):
    def test_missing_stream(self):self.assertTrue(qc.compare({'streams':[]})['errors'])
    def test_real_example(self):
        meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(ROOT/'examples/bridge-preview.mp4')]))
        self.assertFalse(qc.compare(meta,360,640,5,24)['errors']);self.assertTrue(qc.compare(meta,width=1080)['errors'])
