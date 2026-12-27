# 五轮短剧怎么做

## 选动作

| 主题 | 参数 | 要盯住的动作 | 最后一幕 |
|---|---|---|---|
| 老师来了 | class | 合起漫画换回课本 | 老师也在追更 |
| 小猫偷鱼 | fish | 鱼完全藏进柜台后面 | 老板手里也有一条 |
| 接住流星 | star | 星星落进飞船的篮子 | 月亮接走落空的星星 |

学员完整解压后，在和 SKILL.md 同层的文件夹运行。安装为 Skill 后，在自己的项目里把下面的脚本路径换成已安装脚本的绝对路径。所有输出进入当前工作目录的新子目录。下文 python 在 macOS、Linux 上可换成 python3，在 Windows 可换成 py -3。不要把演示包本身作为输出目录。

## 检查电脑

推荐 Python 3.10 或更新版本、Pillow 9.2 以上、能在命令行调用的 ffmpeg 和 ffprobe、支持中文的粗体。FFmpeg 需有 libx264、AAC。五轮版无需 Node、外部绘图接口和付费素材。播放成片不需要这些制作工具。

~~~sh
python -B scripts/arcade.py --check
~~~

Pillow 缺失时先用已有虚拟环境，或在学员项目中新建一个独立环境。安装需要网络，不改系统 Python。下面用 Windows 举例，在 macOS 和 Linux 把 .venv/Scripts/python.exe 改成 .venv/bin/python。

~~~sh
python -m venv .venv
.venv/Scripts/python.exe -m pip install "Pillow>=9.2"
.venv/Scripts/python.exe -B scripts/arcade.py --check
~~~

编码器缺失时检查 ffmpeg -version 和 ffprobe -version。使用 FFmpeg 项目提供的下载入口或机器现有的软件包管理器安装，确认两个命令都可被找到。若自动检测不到中文字体，加 --font "中文粗体字体文件的完整路径"。不在包内分发系统字体。字体或编码器版本不同，字距或文件大小可有差别。

## 直接生成

~~~sh
python -B scripts/arcade.py --theme class
python -B scripts/arcade.py --theme fish --seconds 10 --level easy
python -B scripts/arcade.py --theme star --level hard --fps 60
~~~

- --sketch 先画 5 行 × 3 列的对照图，依次为接近、命中、错过。看过后去掉该参数，输出另一个新目录。
- --out "我的新作品" 指定尚不存在的目录。省略时使用不同的编号目录。--silent 明确导出静音版。默认制作配乐、拟音和逐帧 HTML。
- --seconds 选择 8 至 20 的整数。--fps 选 30 或 60。--level 选 easy、normal、hard。30 fps 默认每轮有效 10、9、8、7、6 帧。60 fps 翻倍以保持时长。慢节奏练习优先用 10 秒加 easy。
- 按法不变只改字幕时，把 [教室情节](../assets/class.json)、[夜市情节](../assets/fish.json) 或 [星空情节](../assets/star.json) 复制到项目中，改完用 --config "新情节.json" 运行。每行依次为准备、成功、错过。标题至多 7 字，规则至多 17 字，每条结局至多 10 字。表情、道具和动作由 Python 绘制。新题需按 [原创换题](new-story.md) 改画面。

## 输出后做什么

1. 主文件是 class.mp4、fish.mp4 或 star.mp4。视频原速播放，按播放器原生暂停键截图。绿区是一个时间段，范围内显示 0 毫秒，范围外表示距最近命中边界的时间。
2. opening.png、hit.png 是首帧及首次命中。story.json 保存文字，clock.json 保存计划，actual.json 是渲染器每帧的状态。checked.csv 对照到帧。verified.json 汇总 MP4 解码检查。proof.html 显示各轮命中和紧邻的真实视频画面。
3. 自动检查涵盖画幅、帧数、呈现时间戳、白针、绿区和角标色。音轨检查涵盖有无、编码和长度。还要亲自看动作，听配乐与拟音有无遮挡，核对字形、镜头和结果。上传平台前选原文件，避免补帧或整体变速。没测过平台版本时不要承诺转码后能停在每一帧。
4. 需要单独复测已导出的文件，保留同目录 JSON，运行以下命令。

~~~sh
python -B scripts/verify_arcade.py "作品目录/class.mp4"
python -B scripts/pause_clock.py "作品目录/clock.json" --observed "作品目录/actual.json" --media "作品目录/class.mp4"
~~~

三个新主题使用各自的原创器乐片段。素材保存在 assets，拟音在本机逐帧合成。制作时不需要登录音频服务。
