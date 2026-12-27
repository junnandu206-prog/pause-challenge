# 重做一遍《给小猫戴帽子》

只想玩一下，直接打开下载包里的「cat-hats.mp4」（1.0 包名为「示例_给小猫戴帽子.mp4」）。第一轮是橘子帽，第二轮是草莓帽，最后一轮是青蛙帽。帽檐贴正、数字变成 0 毫秒时按暂停。播放器本身负责暂停，视频没有读取你的点击。

## 让 Codex 帮你运行

在 Codex 打开能看到 SKILL.md 的文件夹，然后发这一句。

> 读 SKILL.md 和 references/demo.md。先检查本机环境，在新的输出目录里运行 scripts/cat_hats.cjs 重做一遍小猫戴帽子，用两个 Python 脚本复核。缺少工具时先告诉我缺什么，保留原来的样片。

如果通过 GitHub 安装了 Skill，可直接说「用 $pause-challenge 重新渲染配套的小猫戴帽子样片，在当前项目里验证它」。需要装依赖时，可以先把 Skill 目录拷到项目中，在副本里操作。

## 自己运行（可选）

从能看见 `SKILL.md` 的目录开始。在 GitHub 源码里，路径为 `.agents/skills/pause-challenge`。只播放样片不用安装以下工具。重新渲染示例需要 Node.js 18 或更高版本、npm、支持 libx264 的 FFmpeg 和本机中文字体。校验需要 Python 3.8 或更高版本和 ffprobe。

~~~sh
node --version
npm --version
ffmpeg -version
ffprobe -version
python --version
~~~

在干净的工作副本中安装本地绘图依赖，然后渲染。首次安装要联网。Windows PowerShell 若禁止运行 npm.ps1，把命令开头的 npm 换成 npm.cmd。

~~~sh
npm install --prefix . --no-save --no-package-lock --ignore-scripts @napi-rs/canvas@0.1.100
node scripts/cat_hats.cjs demo
~~~

输出目录 `demo` 应当尚不存在。重做时可换成 `demo2`，并把下面的路径一同改掉。输出的 `cat-hats.mp4` 是 1080 × 1920 的无声竖屏视频。`clock.json` 记录计划，`actual.json` 逐帧记录渲染时用到的数字、状态和帽子位置。

~~~sh
python -B scripts/pause_clock.py demo/clock.json --observed demo/actual.json --media demo/cat-hats.mp4 --csv demo/checked.csv
python -B scripts/pause_proof.py demo/clock.json demo/cat-hats.mp4 demo/proof.html
~~~

Windows 可以用 `py -3` 代替 `python`，macOS 或 Linux 可用 `python3`。看不到汉字时，检查本机是否装有微软雅黑、苹方或思源黑体等中文字体。也可将环境变量 `PAUSE_FONT` 设为可用的中文字体文件路径。字体和编码器不同，输出文件的细节和体积会有差别。

## 怎样确认三轮都能玩

这条片一共 360 帧，每秒 30 帧，帧号从 0 开始。每次机会占 120 帧。下面两个边界都算成功。

| 帽子 | 命中帧 | 持续时间 | 前后各一帧 |
| --- | --- | --- | --- |
| 橘子 | 76–85 | 10 帧，约 0.33 秒 | 75、86 |
| 草莓 | 198–203 | 6 帧，0.20 秒 | 197、204 |
| 青蛙 | 319–321 | 3 帧，0.10 秒 | 318、322 |

打开 `demo/proof.html`，选「全部」看 25 张图。每轮早一帧时帽子还没贴住，晚一帧时已经歪了，两个时刻都差 33 毫秒。中间的 19 张成功画面要逐一看帽檐、表情、文字和颜色。检查脚本的说明见 [逐帧时钟检查](clock.md)。

想降低难度，可以让 Codex 把 `windows` 中的连续成功帧数改为 15、10、6，保留每轮前后的反应时间，重新渲染并检查。换题时重新设计角色和动作。这个例子演示的是一条固定主题的完整制作流程。
