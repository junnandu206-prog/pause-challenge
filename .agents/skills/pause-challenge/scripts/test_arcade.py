"""Quick behavior checks. Run python -B -m unittest discover -s scripts."""
import unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import arcade, pause_clock
try:
    import display,verify_arcade
except ImportError:
    display=None
class Cases(unittest.TestCase):
    def test_all_clocks(self):
        for sec in [8,9,10,12,15,20]:
            for rate in [30,60]:
                for mode in ['easy','normal','hard']:
                    plan=arcade.make_plan(sec,rate,mode)
                    got=set()
                    for line in pause_clock.frame_rows(plan):
                        st=arcade.state(plan,line['frame'])
                        self.assertEqual((st.kind,st.ms,st.score),(line['phase'],line['ms'],line['score']))
                        if st.code:got.add(st.code)
                        self.assertTrue(0<=st.p<=1)
                        if display:
                            s=st.shot
                            pos,lo,hi=display.layout(st.n,s['start'],s['hit'],s['last'],s['end'])
                            self.assertEqual(lo<=pos<=hi,st.kind=='win')
                    self.assertEqual(got,set(range(1,11)))
    def test_bad_args(self):
        for data in [(7,30),(10,24),(21,30)]:
            with self.assertRaises(ValueError):arcade.make_plan(*data)
        cfg=arcade.load_json(arcade.ROOT/'assets'/'star.json')
        cfg['title']='太长的标题放不进画面'
        with self.assertRaises(ValueError):arcade.validate_cfg(cfg)
        cfg['title']='新片'
        cfg['rounds'][0]=['少了一格','成功']
        with self.assertRaises(ValueError):arcade.validate_cfg(cfg)
    @unittest.skipIf(display is None,'Pillow 未安装')
    def test_actual_pixels(self):
        import hashlib
        plan=arcade.make_plan()
        try: font=display.font_path()
        except OSError:self.skipTest('无中文字体')
        for theme in ('fish','class','star'):
            movie=arcade.Movie(arcade.load_json(arcade.ROOT/'assets'/(theme+'.json')),plan,font)
            tiles=set()
            for s in plan['shots']:
                for n in (s['hit']-1,s['hit'],s['last'],s['last']+1):
                    im,r=movie.draw(n)
                    self.assertEqual(im.size,(1080,1920))
                    band=im.crop((0,1248,1080,1424))
                    self.assertLessEqual(verify_arcade.scan(band,s,r),2)
                    if n==s['hit']:
                        changed=band.copy()
                        display.Pen(changed).box(r['needle']-10,112,r['needle']+10,161,'#000000')
                        with self.assertRaises(ValueError):verify_arcade.scan(changed,s,r)
                    if n in (s['hit'],s['last']+1):
                        tiles.add(hashlib.sha256(im.crop((0,320,1080,1176)).tobytes()).hexdigest())
            self.assertEqual(len(tiles),10)
    @unittest.skipIf(display is None,'Pillow 未安装')
    def test_independent_art(self):
        from PIL import Image
        cfg=arcade.load_json(arcade.ROOT/'assets'/'class.json')
        try:fp=display.font_path()
        except OSError:self.skipTest('无中文字体')
        def independent(s):
            return Image.new('RGB',(270,214),(s.r,150 if s.kind=='win' else 6,s.ms%255))
        plan=arcade.make_plan()
        movie=arcade.Movie(cfg,plan,fp,independent)
        im,r=movie.draw(plan['shots'][3]['hit'])
        self.assertEqual(im.getpixel((100,352)),(3,150,0))
        self.assertEqual(r['ending'],7)
if __name__=='__main__':unittest.main()
