#!/usr/bin/env python3
"""Build a single offline QA page from the decoded movie. No uploads or browser tools."""
import argparse
import base64
import hashlib
import html
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from pause_clock import load_json, validate_plan, check_media, milliseconds

def samples(s, eggs):
    start = s["hit"]
    last = s["last"]
    return sorted({start - e for e in eggs} | set(range(start - 1, last + 2)))

def describe(f, s, fps, eggs):
    delta = f - s["hit"] if f < s["hit"] else f - s["last"] if f > s["last"] else 0
    if not delta:
        return "命中", "0 毫秒", "win"
    early = delta < 0
    label = ("早" if early else "晚") + " " + str(abs(delta)) + " 帧"
    return label, str(abs(milliseconds(delta, fps))) + " 毫秒", ("egg" if -delta in eggs else "edge")

def select_filter(indices):
    # Adjacent source frame runs are collapsed into ranges.
    result = []
    start = prev = indices[0]
    for f in indices[1:] + [None]:
        if f is not None and f == prev + 1:
            prev = f
            continue
        result.append(f"eq(n,{start})" if start == prev else f"between(n,{start},{prev})")
        start = prev = f
    return "select='" + "+".join(result) + "'"

def extract(movie, directory, indices, width, ffmpeg):
    flt = select_filter(indices) + f",scale={width}:-2:flags=lanczos,setsar=1"
    path = directory / "frames.filter"
    path.write_text(flt, encoding="ascii")
    cmd = [ffmpeg, "-nostdin", "-v", "error", "-xerror", "-i", str(movie), "-map", "0:v:0",
           "-an", "-filter_script:v", str(path), "-fps_mode", "passthrough", "-q:v", "3",
           "-start_number", "0", str(directory / "frame%06d.jpg")]
    subprocess.run(cmd, check=True)
    files = sorted(directory.glob("frame*.jpg"))
    if len(files) != len(indices):
        raise ValueError(f"抽帧数量异常，预期 {len(indices)}，实际 {len(files)}")
    return dict(zip(indices, files))

STYLE = """
*{box-sizing:border-box}body{margin:0;background:#0a1223;color:#eaf2ff;font-family:system-ui,"Microsoft YaHei",sans-serif}
main{max-width:1290px;padding:36px 25px 90px;margin:auto}
h1{margin:10px 0;font-size:clamp(24px,4vw,44px);letter-spacing:-.04em}p{color:#b8c8df;font-size:15px;line-height:1.7}
small,.dim{color:#8fa6c9;font-variant-numeric:tabular-nums}.meta{color:#ffcf59;letter-spacing:.05em}
nav{display:flex;gap:9px;align-items:center;position:sticky;top:0;background:#0a1223ef;z-index:3;padding:10px 0;flex-wrap:wrap}
button,a{font:inherit;color:#d6e5f7;background:#182842;border:1px solid #30425f;border-radius:16px;text-decoration:none;padding:5px 14px;cursor:pointer;font-size:14px}
button:hover,a:hover,button.on{color:#051627;background:#69efd1;border-color:#69efd1}
h2{scroll-margin-top:112px;margin:40px 0 9px}section{border-top:1px solid #273751;margin:12px 0 20px}h3{font-size:16px;display:flex;align-items:center;gap:14px}
.row{display:flex;gap:12px;flex-wrap:wrap;padding:0 0 6px}
figure{width:clamp(140px,15vw,185px);margin:0;background:#111f37;border:1px solid #2e4468;border-radius:14px;overflow:hidden;cursor:zoom-in}
img{width:100%;display:block}.win{border-color:#41c79e}.win b{color:#54edbd}.egg b{color:#ffcb5f}
figcaption{padding:8px 10px 12px;font-size:14px}figcaption span{display:block;font-size:12px;margin-top:3px}figcaption small{display:block;margin-top:6px}
dialog{background:#0a1223;color:white;border:none;border-radius:12px;max-width:94vw;padding:12px;text-align:center}dialog img{height:auto;width:auto;max-width:86vw;max-height:78vh;margin:auto}
dialog::backdrop{background:#020613da}dialog p{margin:5px 0}dialog button{margin:1px 4px}
.hide{display:none}footer{font-size:12px;overflow-wrap:anywhere;margin-top:35px;color:#91a6c5}
@media(max-width:600px){main{padding:22px 12px 50px}figure{width:calc(50% - 6px)}button,a{font-size:13px;padding:5px 10px}nav{gap:5px}}
"""
JS = """
const all=[...document.querySelectorAll("figure")],dia=document.querySelector("dialog")
let current=0,visible=all.filter(el=>!el.classList.contains('hide'))
function show(i){current=(i+visible.length)%visible.length
 const fig=visible[current]
 dia.querySelector("img").src=fig.querySelector("img").src
 dia.querySelector("p").textContent=fig.getAttribute("aria-label")
 if(!dia.open)dia.showModal()}
all.forEach(f=>{f.onclick=()=>show(visible.indexOf(f));f.onkeydown=e=>{if(e.key==="Enter")f.click()}})
document.querySelectorAll("[data-filter]").forEach(b=>b.onclick=()=>{
 document.querySelectorAll("[data-filter]").forEach(p=>p.classList.toggle("on",p===b))
 const k=b.dataset.filter;all.forEach(el=>el.classList.toggle("hide",k!=="all"&&!el.classList.contains(k)))
 visible=all.filter(el=>!el.classList.contains("hide"))})
document.onkeydown=e=>{if(!dia.open)return
 if(e.key==="ArrowRight")show(current+1)
 if(e.key==="ArrowLeft")show(current-1)}
document.querySelector("#left").onclick=()=>show(current-1)
document.querySelector("#right").onclick=()=>show(current+1)
document.querySelector("#close").onclick=()=>dia.close()
dia.onclick=e=>{if(e.target===dia)dia.close()}
"""

def make_page(plan, movie, pictures, levels):
    fps = validate_plan(plan)
    shots = plan["shots"]
    escape = html.escape
    eggs = set(plan["eggs"])
    doc = ['<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
           '<title>暂停挑战 · 逐帧复核</title><style>', STYLE, '</style><main>',
           '<div class="meta">暂停挑战　/　成片复核</div>',
           '<h1>' + escape(movie.stem.replace("_"," · ")) + '</h1>',
           f'<p>{len(shots)} 次尝试　·　{plan["frames"]} 帧　·　{fps} fps　·　{len(pictures)} 张实帧</p>',
           '<p>图片从本地 MP4 解码。卡片下方是计划值，帧号从 0 开始。逐张比较画面、读数和动作，点图放大，用左右键换帧。</p>',
           '<nav><button data-filter="edge" class="on">边界与命中</button><button data-filter="all">全部</button>']
    if eggs:
        doc.append('<button data-filter="egg">数字彩蛋</button>')
    for i in range(shots[-1]["i"]+1):
        label = escape(levels[i] if levels else f'第 {i+1} 关')
        doc.append(f'<a href="#L{i}">{label}</a>')
    doc.append('</nav>')
    for s in shots:
        i,j = s["i"],s["j"]
        label = escape(levels[i] if levels else f'第 {i+1} 关')
        if j == 0:
            doc.append(f'<h2 id="L{i}">{label}</h2>')
        run = s["last"]-s["hit"]+1
        sec = s["hit"]/float(fps)
        doc.append(f'<section><h3>第 {j+1} 次 <small>第 {s["hit"]} 帧起　{run} 帧命中　{sec:.3f} 秒</small></h3><div class="row">')
        for f in samples(s, eggs):
            txt, ms, kind = describe(f,s,fps,eggs)
            edge = f in (s["hit"]-1,s["hit"],s["last"],s["last"]+1)
            flags = kind if kind != 'edge' else ''
            flags += ' edge' if edge else ' hide'
            if -1 == f-s["hit"] and 1 in eggs:
                flags += ' egg'
            data = base64.b64encode(pictures[f].read_bytes()).decode('ascii')
            lab = f'{label} · 第 {j+1} 次 · F{f} · {txt} · {ms}'
            doc.append(f'<figure tabindex="0" aria-label="{lab}" class="{flags}"><img loading="lazy" alt="{lab}" src="data:image/jpeg;base64,{data}"><figcaption><b>{txt}</b><span>{ms}</span><small>F{f}　{f/float(fps):.3f} s</small></figcaption></figure>')
        doc.append('</div></section>')
    with movie.open("rb") as fp:
        sha=hashlib.sha256()
        for block in iter(lambda:fp.read(1<<20),b''):
            sha.update(block)
    doc.append('<footer>已核对视频帧数、帧率及所有时间戳。画面判定需人工核对。<br>' + escape(movie.name) + '　SHA-256 ' + sha.hexdigest()+'</footer>')
    doc.append('</main><dialog><img alt="放大图"><p></p><button id="left">上一帧</button><button id="close">关闭</button><button id="right">下一帧</button></dialog><script>'+JS+'</script></html>')
    return ''.join(doc)

def main(argv=None):
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("plan",type=Path)
    ap.add_argument("movie",type=Path)
    ap.add_argument("out",type=Path,help="新的 .html 复核页")
    ap.add_argument("--levels",nargs="+",help="可选，各关名称按序给出")
    ap.add_argument("--width",type=int,default=360)
    ap.add_argument("--ffmpeg",default="ffmpeg")
    ap.add_argument("--ffprobe",default="ffprobe")
    args=ap.parse_args(argv)
    try:
        if args.out.suffix.lower() not in ('.htm','.html') or args.out.exists():
            raise ValueError('请提供尚不存在的 HTML 输出路径')
        if not 144 <= args.width <= 1920:
            raise ValueError('抽帧宽度请用 144 到 1920 之间的像素数')
        plan=load_json(args.plan)
        validate_plan(plan)
        check_media(plan,args.movie,args.ffprobe)
        if args.levels and len(args.levels)!=plan['shots'][-1]['i']+1:
            raise ValueError('关名数量与计划不一致')
        indices=[f for s in plan['shots'] for f in samples(s,plan['eggs'])]
        args.out.parent.mkdir(exist_ok=True,parents=True)
        with tempfile.TemporaryDirectory(dir=args.out.parent) as tmp:
            pictures=extract(args.movie.resolve(),Path(tmp),indices,args.width,args.ffmpeg)
            page=make_page(plan,args.movie,pictures,args.levels)
            with args.out.open('x',encoding='utf-8') as f:
                f.write(page)
        print(json.dumps(dict(file=str(args.out),images=len(indices),rounds=len(plan['shots'])),ensure_ascii=False))
        return 0
    except (ValueError,OSError,subprocess.CalledProcessError) as error:
        print(f'复核页生成失败，{error}',file=sys.stderr)
        return 1
if __name__=='__main__':
    sys.exit(main())
