#!/usr/bin/env node
// 一条无声的 12 秒竖屏示例。图形全部由 Canvas 绘制。运行方法见 references/demo.md。
'use strict'
const fs = require('node:fs')
const path = require('node:path')
const { spawn, spawnSync } = require('node:child_process')
const { once } = require('node:events')
let lib
try { lib = require('@napi-rs/canvas') } catch {
  console.error('演示脚本需要 Node.js 和 @napi-rs/canvas，见 references/demo.md。')
  process.exit(1)
}
const { createCanvas, GlobalFonts } = lib
if (process.env.PAUSE_FONT) {
  if (!GlobalFonts.registerFromPath(process.env.PAUSE_FONT, 'PauseLocal'))
    throw Error('指定的 PAUSE_FONT 字体无法加载')
}
const families = new Set(GlobalFonts.families.map(f => f.family))
const fonts = ['PauseLocal','Noto Sans SC','PingFang SC','Microsoft YaHei',
  'Noto Sans CJK SC','Source Han Sans SC','WenQuanYi Zen Hei','SimHei']
const font = process.env.PAUSE_FONT ? 'PauseLocal' : fonts.find(f => families.has(f))
if (!font) throw Error('缺少中文字体。请将 PAUSE_FONT 设为本机的中文字体文件路径。')

const fps = 30, W = 1080, H = 1920, scale = W / 720
// 每行是首个成功帧和连续成功帧数，均为本轮的局部计数。
const windows = [[76,10],[78,6],[79,3]]
const duration = 120, length = duration * windows.length
const shots = windows.map(([hit, count], j) => {
  const start = duration * j
  return {i:0, j, start, hit:start+hit, last:start+hit+count-1, end:start+duration}
})
const plan = {fps, frames:length, intro:0, outro:length, eggs:[], shots}
const canvas = createCanvas(W,H), g = canvas.getContext('2d')
const ink='#272244', cream='#fff9e9', fur='#fff4d9', tabby='#f6a350', peach='#ff9383'
const sky='#9ee6fb', sun='#ffcf55', pi=Math.PI, tau=2*pi
const clamp=x=>Math.min(1,Math.max(0,x))
const smooth=x=>clamp(x)**2*(3-2*clamp(x))
function local(x,y,ang,fn,sx=1,sy=sx){
  g.save();g.translate(x,y);g.rotate(ang);g.scale(sx,sy);fn();g.restore()
}
function shape(fill,edge,width=6){
  if(fill){g.fillStyle=fill;g.fill()}
  if(edge){g.strokeStyle=edge;g.lineWidth=width;g.stroke()}
}
function oval(x,y,a,b,col,line,width,angle=0){
  g.beginPath();g.ellipse(x,y,a,b,angle,0,tau);shape(col,line,width)
}
function rect(x,y,w,h,r,col,line,width){
  g.beginPath();g.roundRect(x,y,w,h,r);shape(col,line,width)
}
function path2(d,col,line,width){g.beginPath()
  for (const q of d) {
    if(q.length===2)g.lineTo(...q)
    else if(q.length===4)g.quadraticCurveTo(...q)
    else if(q.length===6)g.bezierCurveTo(...q)
    else g.closePath()
  }
  shape(col,line,width)
}
function line(d,col,w=5){path2(d,null,col,w)}
function txt(t,x,y,size,col,maxw=660,stroke=0,edge=ink,angle=0){
  local(x,y,angle,()=>{
    g.font='900 '+size+'px "'+font+'", sans-serif'
    g.textBaseline='alphabetic';g.textAlign='left'
    const m=g.measureText(t),w=m.actualBoundingBoxRight+m.actualBoundingBoxLeft||m.width
    const tx=m.actualBoundingBoxLeft-w/2
    const ty=(m.actualBoundingBoxAscent-m.actualBoundingBoxDescent)/2
    g.scale(Math.min(1,maxw/w),1)
    if(stroke){g.lineWidth=stroke;g.strokeStyle=edge;g.strokeText(t,tx,ty)}
    g.fillStyle=col;g.fillText(t,tx,ty)
  })
}
function spark(x,y,r,color,angle=0){
  local(x,y,angle,()=>path2([[0,-r],[r*.1,-r*.13,r,0],[r*.1,r*.1,0,r],
    [-r*.11,r*.1,-r,0],[-r*.1,-r*.13,0,-r],[]],color,ink,3))
}
function cloud(x,y,z){
  local(x,y,0,()=>{
    path2([[-86,0],[-100,-36,-63,-55,-46,-45],[-44,-103,43,-114,50,-51],
      [108,-59,106,8,81,8],[-70,8],[-84,8,-86,0]],'#fffef1')
    line([[-72,18],[-10,18]],'#fffef1',7)
  },z)
}
function paw(x,y,z,col){
  local(x,y,-.25,()=>{
    path2([[-13,6],[-5,-6,5,-6,13,6],[20,16,4,16,0,13],[-9,16,-21,17,-13,6]],col)
    for(let j=-1;j<=1;j++)oval(j*12,-12+Math.abs(j)*4,4.7,6,col,undefined,0,j*.32)
  },z)
}
function background(t,r){
  const grad=g.createLinearGradient(0,0,0,1090)
  grad.addColorStop(0,'#73cdfd');grad.addColorStop(.59,sky);grad.addColorStop(1,'#fbf1b6')
  rect(0,0,720,1280,0,grad)
  for(let i=0;i<32;i++)for(let j=0;j<31;j++)
    oval(24*i+(j%2)*12,27*j,1.8,1.8,'#e4ffff6a')
  cloud(14+25*Math.sin(t),438,.95)
  cloud(681+31*Math.sin(.86*t),580,1.32)
  cloud(89+24*Math.cos(.51*t),692,.69)
  for(let i=0;i<2;i++){
    const c=i?'#6fc6ad':'#9fe2aa'
    const x0=-72+(i?13:0)+14*Math.sin(t*.55)
    for(let n=0;n<10;n++)oval(x0+104*n,867-54*Math.cos(n*1.25)+92*i,91,124,c)
  }
  for(const [x,y] of [[83,814],[153,844],[632,843],[596,799]]){
    local(x,y,.14*Math.sin(t*3+x),()=>{
      for(let n=0;n<5;n++)oval(11*Math.cos(tau*n/5),11*Math.sin(tau*n/5),8,8,cream)
      oval(0,0,7,7,sun)
    })
  }
  rect(0,910,720,370,0,'#ffdc89')
  for(let n=0;n<720;n+=66)rect(n,910,33,370,0,'#fff1bd80')
  for(let n=911;n<1280;n+=66)rect(0,n,720,33,0,'#fff1bd72')
  rect(-10,885,740,46,0,'#efa15c',ink,6)
  rect(-10,870,740,37,12,'#ffdf9e',ink,6)
  line([[29,883],[164,883]],'#fff6d0',5);line([[489,883],[603,883]],'#fff6d0',5)
  const angle=-.04
  local(360,176,angle,()=>{
    txt('给小猫戴帽子',0,6,90,ink,581,24,ink)
    txt('给小猫戴帽子',0,0,90,cream,581,17,ink)
    txt('给小猫戴帽子',0,0,90,cream,581,2,cream)
  })
  spark(67,124,17,sun,.06);spark(651,220,18,sun,.12)
  rect(158,255,404,70,34,ink)
  rect(158,249,404,70,34,'#fff4cf',ink,5)
  txt('戴正就按暂停',360,283,39,ink,315,1,ink)
  for(let s of [-1,1])paw(360+167*s,284,.79,'#e68742')
  local(360,80,0,()=>{
    for(let a=0;a<3;a++){
      const x=(a-1)*47
      if(a===r)rect(x-17,-6,34,12,6,ink)
      else oval(x,0,6,6,a<r?ink:cream)
    }
  })
}
function kitten(t,m){
  const {j,score,win}=m
  const wobble=2.3*Math.sin(t*3)
  const r=smooth((score-2)/10)*smooth((40-score)/14)
  const look=win?0:(score<0?-1:1)*(j===1?-1:1)
  // 尾巴从身体后方绕回。头部顶点固定在 (360,600)。
  local(462,875,0,()=>{
    const tip=144+15*Math.sin(t*4)
    const d=[[0,5],[147,2,tip+33,-40,tip,-116]]
    line(d,ink,58);line(d,tabby,46)
    line([[tip,-115],[tip+4,-105]],cream,44)
    line([[tip+6,-78],[tip+6,-76]],'#c86b38',44)
  })
  oval(360,868+wobble,154,123,tabby,ink,7)
  oval(360,856,113,83,fur)
  for(const s of [-1,1])local(360,732,0,()=>{
    path2([[64,-86],[102,-134,160,-191,178,-186],[201,-183,210,-60,190,-25],[]],tabby,ink,8)
    path2([[110,-87],[150,-138,169,-148],[183,-122,180,-60],[]],'#ff9c91',ink,4)
  },s,1)
  oval(360,735,210,135,fur,ink,8)
  g.save();g.beginPath();g.ellipse(360,735,208,132,0,0,tau);g.clip()
  path2([[145,548],[350,550],[332,647,286,684,230,682],[123,695,136,774],[82,722]],tabby)
  path2([[382,587],[477,548,570,590],[571,685],[452,682,404,639,382,587]],tabby)
  for(let s of [-1,1]){
    for(let k=0;k<2;k++){
      const a=352+s*(194-k*6)
      line([[a+s*41,732+k*31],[a,730+k*30]],'#eaa35e',13)
    }
  }
  g.restore()
  oval(360,735,210,135,null,ink,8)
  for(let s of [-1,1]){
    const x=360+86*s
    oval(360+131*s,769,33,16,'#ffa794')
    for(let k=-1;k<=1;k++)line([[360+134*s+8*k,763],[360+130*s+8*k,773]],'#f5756e',3)
    if(win){
      line([[x-23,736],[x-3,705,x+23,736]],ink,10)
    }else if(score>2 && score<24 && j===0){
      line([[x+s*14,715],[x-s*13,731],[x+s*14,742]],ink,8)
    }else{
      const blink=Math.abs((t*1.12+.22)%2.20-1.18)<.064 && score<-15
      if(blink)line([[x-19,734],[x+19,734]],ink,8)
      else{
        oval(x,727,23,30,cream,ink,5)
        const ix=x+look*7,iy=727-6+4*r
        oval(ix,iy,17,22,ink)
        oval(ix-5,iy-8,6,7,'white')
        oval(ix+7,iy+5,3,3,'#95d7ff')
      }
    }
    for(let y of [741,761])line([[360+s*177,y],[360+s*230,y+(y===741?-12:8)]],ink,5)
    if(score>1&&score<22)line([[x-14,686-s*4],[x+13,686+s*4]],ink,6)
    else if(!win)line([[x-10,683],[x,677,x+10,682]],ink,5)
  }
  if(win){
    path2([[331,766],[390,766],[383,819,340,819,331,766]],ink,ink,5)
    oval(361,795,14,7,peach)
  }else if(score>2){
    oval(360,784,13+5*r,15+4*r,ink)
  }
  line([[322,756],[339,777,360,753],[381,777,398,756]],ink,6)
  path2([[350,744],[370,744],[360,755],[]],'#ec8a76',ink,5)
  if(win)for(let k=0;k<2;k++){
    spark(115,663+47*k,18-k*6,k?cream:sun,.26)
    spark(606,649+40*k,19-k*8,k?cream:sun,-.15)
  }
  if(score>3&&score<26)for(let d=0;d<3;d++){
    const f=clamp((score-4)/17),x=(j===1?1:-1)
    const px=360+x*(217+35*d+30*f),py=637-18*d-60*f+90*f*f
    local(px,py,x*.7,()=>oval(0,0,7*(1-f),17*(1-f),'#55acff',ink,2))
  }
  for(let s of [-1,1]){
    const x=360+s*117,y=884+wobble-(win?12:0)
    oval(x,y,55,32,fur,ink,6)
    for(let k=-1;k<=1;k+=2)line([[x+13*k,y+14],[x+15*k,y+27]],ink,4)
  }
}
function hat(t,m){
  const {j,win,score}=m
  const direction=j===1?-1:1
  let dx=0,dy=0,theta=0
  if(score<0){
    const remaining=-score, progress=(m.frame-shots[j].start)/(shots[j].hit-shots[j].start)
    const fall=clamp(remaining/20)
    const arc=progress*pi
    dx=-direction*(12 + 46*fall + 104*(1-progress) +
      [51*Math.sin(arc*2),-69*Math.sin(arc*2.1),68*Math.sin(arc*3.6)][j]*fall)
    dy=-9-fall*(87+13*Math.cos(arc*3.4+j)+
      (j===2?15*Math.sin(arc*7):7*Math.cos(arc*2)))
    theta=direction*(-.054-.14*fall+.17*fall*Math.sin(t*5.5))
  }else if(score>0){
    const u=clamp((score-1)/23),p=smooth(u)
    dx=direction*(12+196*(1-Math.pow(1-u,1.3)))
    dy=-11-124*Math.sin(pi*clamp(u*1.53))+76*p
    theta=direction*(.10+p*1.1+.1*Math.sin(t*10)*p)
  }
  const x=360+dx,y=600+dy
  if(score<-6 && score>-57){
    for(let n=0;n<2;n++){
      const px=x-direction*(121+n*12),py=y-24-n*21
      line([[px,py],[px-direction*(21+10*Math.sin(t*10.2+n)),py-6]],cream,5)
    }
  }
  if(win){
    for(let k=0;k<10;k++){
      const a=pi+(k+.5)*pi/10
      const R=167+Math.sin(t*12+k)*7
      local(x+Math.cos(a)*R,y+Math.sin(a)*R-10,a,()=>rect(-8,-4,26,8,4,k%2?cream:sun,ink,2))
    }
  }
  local(x,y,theta,()=>{
    const base=['#ff962e','#ff6377','#7bd780'][j]
    const dark=['#e56d1b','#da3f62','#3dba80'][j]
    if(j===0){
      line([[0,-103],[2,-125,20,-136]],ink,12)
      path2([[6,-120],[-36,-163,-71,-128],[-41,-93,6,-120]],'#7dd268',ink,6)
    }
    if(j===2)for(let s of [-1,1]){
      oval(60*s,-96,33,32,base,ink,6)
      oval(60*s,-98,21,21,cream,ink,4);oval(60*s,-99,10,13,ink);oval(60*s-4,-104,3.5,4,'white')
    }
    path2([[-115,-23],[-110,-149,111,-149,115,-23],[]],base,ink,7)
    path2([[-107,-24],[31,-27,90,-58,89,-77],[107,-60,110,-24],[]],dark)
    if(j===1){
      path2([[-66,-97],[-54,-121,-17,-119],[0,-150,18,-118],[46,-121,66,-97],
        [29,-99],[4,-82],[0,-82],[-19,-102],[]],'#70c759',ink,5)
      for(let k=0;k<9;k++)oval(-74+(k%5)*37+Math.floor(k/5)*16,-49-Math.floor(k/5)*23,3.8,6,'#ffe694')
    }else if(j===2){
      for(let a of [-1,1])oval(a*19,-70,4,6,ink)
      line([[-35,-56],[-15,-42,0,-52],[19,-43,35,-56]],ink,5)
    }else{
      for(let k=0;k<5;k++)oval(47+19*Math.cos(k*1.8),-59+17*Math.sin(k*1.8),3,4,'#e27124')
      line([[-70,-61],[-59,-76,-36,-80]],'#ffec91',11)
    }
    rect(-124,-37,248,37,18,cream,ink,7)
    for(let k=-5;k<=5;k++)line([[k*21,-27],[k*21,-11]],'#f7cca0',5)
    rect(-124,-37,248,37,18,null,ink,7)
    // Align the center stud with the crown of the head.
    oval(0,-18,13,13,win?'#44dd9a':base,ink,4)
  })
  if(win && (x!==360||y!==600||theta!==0))throw Error('帽子没有戴正')
  return {x,y,theta}
}
function readout(m){
  const {ms,score,win,j}=m
  const col=win?'#43dc9e':(score<0?'#81d5ff':'#ff968a')
  rect(90,984,540,161,38,ink)
  rect(90,975,540,161,38,cream,ink,7)
  const lab=win?'戴正啦':(score<0?'早了':'晚了')
  rect(117,1015,165,79,39,col,ink,5)
  txt(lab,200,1053,41,ink,139,1,ink)
  txt(String(ms),406,1052,79,ink,196,2.2,ink)
  txt('毫秒',551,1066,35,ink,82,1,ink)
  rect(237,945,246,50,25,ink)
  txt('第 '+(j+1)+' 次   /   共 3 次',360,969,25,cream,212)
}
function draw(f){
  if(f<0||f>=length||!Number.isInteger(f))throw Error('帧号不在范围内')
  const j=Math.floor(f/duration),r=shots[j]
  const score=f-Math.max(r.hit,Math.min(r.last,f))
  const m={frame:f,i:0,j,score,ms:Math.round(Math.abs(score)*1000/fps),win:score===0,egg:null}
  g.setTransform(scale,0,0,scale,0,0)
  g.lineCap='round';g.lineJoin='round'
  background(f/fps,j);kitten(f/fps,m)
  const pose=hat(f/fps,m)
  readout(m)
  return {...m,hatX:Math.round(pose.x*10)/10,hatY:Math.round(pose.y*10)/10}
}
async function exportClip(out){
  const ff=process.env.FFMPEG||'ffmpeg'
  if(spawnSync(ff,['-version'],{stdio:'ignore'}).status!==0)
    throw Error('需要 ffmpeg，请先确认 ffmpeg -version 能运行。')
  if(fs.existsSync(out))throw Error('请另选一个尚不存在的输出文件夹。')
  fs.mkdirSync(out,{recursive:true})
  const movie=path.join(out,'cat-hats.mp4')
  const args=['-nostdin','-hide_banner','-v','error','-n','-f','rawvideo',
    '-s',W+'x'+H,'-pix_fmt','rgba','-r',String(fps),'-i','pipe:0','-an',
    '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
    '-c:v','libx264','-crf','16','-preset','fast','-r',String(fps),
    '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
    '-movflags','+faststart',movie]
  const enc=spawn(ff,args,{stdio:['pipe','ignore','inherit'],windowsHide:true})
  const end=once(enc,'close');let broken
  enc.stdin.on('error',e=>{broken=e})
  const rows=[]
  try{
    for(let f=0;f<length;f++){
      rows.push(draw(f))
      if(broken)throw broken
      // Detach the rendered pixels before drawing the next frame.
      const pixels=Buffer.from(canvas.data())
      if(!enc.stdin.write(pixels))await once(enc.stdin,'drain')
    }
    enc.stdin.end()
    const [code]=await end
    if(code!==0)throw Error('视频编码失败，退出码 '+code)
    fs.writeFileSync(path.join(out,'clock.json'),JSON.stringify(plan,null,2)+'\n')
    fs.writeFileSync(path.join(out,'actual.json'),JSON.stringify(rows)+'\n')
    console.log('完成 '+length+' 帧，'+length/fps+' 秒。'+movie)
  }finally{
    if(enc.exitCode===null)enc.kill()
  }
}
module.exports={plan,draw,canvas}
if(require.main===module){
  exportClip(path.resolve(process.argv[2]||'cat-hats-output')).catch(e=>{
    console.error(e.message);process.exitCode=1
  })
}
