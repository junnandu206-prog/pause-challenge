# 暂停挑战 · 钧男AI

老师推门进来前，能帮他把漫画藏好吗？盯住白针，进绿区就按暂停。每条有 5 轮，能停到 10 种不同结局。

[**免费下载完整学员包**](https://github.com/junnandu206-prog/pause-challenge/releases/latest/download/pause-challenge.zip)　·　[历次版本](https://github.com/junnandu206-prog/pause-challenge/releases)　·　[保留的 v1.0.0](https://github.com/junnandu206-prog/pause-challenge/releases/download/v1.0.0/pause-challenge.zip)

![教室里藏漫画、夜市里藏鱼、飞船接流星三种像素场景](docs/preview.jpg)

| 点片名看 8 秒原片 | 暂停目标 | 练习方向 |
|---|---|---|
| [老师来了！](https://raw.githubusercontent.com/junnandu206-prog/pause-challenge/main/docs/class.mp4) | 看准老师推门的时机，赶快藏好漫画 | 角色视线、道具与最后的反转 |
| [小猫偷鱼！](https://raw.githubusercontent.com/junnandu206-prog/pause-challenge/main/docs/fish.mp4) | 柴犬老板过来时，把鱼藏到柜台后面 | 滑门、手部、遮挡和表情 |
| [接住流星！](https://raw.githubusercontent.com/junnandu206-prog/pause-challenge/main/docs/star.mp4) | 星星落进篮子，立刻暂停 | 物体轨迹、前后层和接触 |

三条有声片均为 1080 × 1920、30 fps。另附 [给小猫戴帽子](https://raw.githubusercontent.com/junnandu206-prog/pause-challenge/main/docs/cat-hats.mp4) 旧版静音样片和原脚本。下载的 MP4 在播放器里随时可以暂停。它会连续播放，按下暂停时看到的是那一帧预先绘好的结果，视频不会读取你的操作。

## 第一次用

1. 下载上面的 **pause-challenge.zip**，在电脑上完整解压。双击「00_先玩再做.html」切换四条片，也可以直接打开 MP4。
2. 用 Codex 打开能看到 SKILL.md、assets、scripts、references 的文件夹。整个文件夹一起留着。
3. 把下面这句话发给 Codex。

> 读取当前文件夹的 SKILL.md，用《老师来了》的场景，给我做一条更容易停中的 10 秒有声版，5 轮 10 个结局。请实际运行，核对每轮能停中的画面，把 MP4 给我。

**要做下一期**，可以说「继续用这个 Skill，你自己选一个不同的生活题材。重画主角、动作与结局，做一条 8 秒竖屏片，检查后交付 MP4」。

已有三套场景能直接调整时长、帧率、难度和文案。新题材要由 Codex 设计并绘制新场景。效果和所需时间取决于题材、工具与电脑。没有额外的在线制片服务。

## 直接运行源代码

完整学员包从解压后的 pause-challenge 文件夹开始。克隆代码仓库后，在 [.agents/skills/pause-challenge](.agents/skills/pause-challenge) 内运行。若让 Codex 帮你安装，给它这个项目的地址和上面这条 Skill 路径，安装后可用 `$pause-challenge`。仅安装 Skill 时，样片和离线试看页在仓库 [docs](docs) 中。

推荐 Python 3.10 或更新版本、Pillow 9.2 及以上、中文粗体及有 libx264、AAC 的 FFmpeg 和 ffprobe。旧样片脚本另用 Node.js。直接观看样片无需安装制片依赖。

~~~sh
python -B scripts/arcade.py --check
python -B scripts/arcade.py --theme class --sketch
python -B scripts/arcade.py --theme class
python -B scripts/arcade.py --theme fish --seconds 10 --level easy
python -B scripts/arcade.py --theme star --level hard --fps 60 --silent
~~~

输出分开保存。除 MP4 外可查看实际命中画面 proof.html、逐帧数据 checked.csv 和解码核对结果 verified.json。绿色表示物件达标且指针进区。只在这个时间窗口显示 0 毫秒。播放器响应和平台转码仍可能影响实际操作。

## 继续学习

- [制作与排错](.agents/skills/pause-challenge/references/arcade.md)　·　[动手画新题](.agents/skills/pause-challenge/references/new-story.md)
- [单动作练习](.agents/skills/pause-challenge/references/short-cases.md)　·　[小猫戴帽子重做方法](.agents/skills/pause-challenge/references/demo.md)
- [多关与难度](.agents/skills/pause-challenge/references/multi-level.md)　·　[帧数与毫秒检查](.agents/skills/pause-challenge/references/clock.md)

三个场景均由本地代码绘制，附原创配乐与按动作时间生成的拟音。本机重做无需访问音乐服务。自动检查针对原始导出文件，交片前还要实际查看字形、动作和声音。
