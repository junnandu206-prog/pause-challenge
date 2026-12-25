# 暂停挑战 · 钧男AI

给小猫戴帽子，你能停在 **0 毫秒** 吗？

[**免费下载完整包（ZIP）**](https://github.com/junnandu206-prog/pause-challenge/releases/latest/download/pause-challenge.zip)　·　[**看 12 秒原片（MP4）**](https://raw.githubusercontent.com/junnandu206-prog/pause-challenge/main/docs/cat-hats.mp4)　·　[版本记录](https://github.com/junnandu206-prog/pause-challenge/releases)

<img src="docs/demo.gif" width="234" alt="橘子帽落向小猫，戴正时小猫笑起来，错过后帽子滑到耳边">

上图是第一轮的压缩预览。打开 MP4，在帽檐刚好贴住头顶时按播放器的暂停键。三顶帽子里，青蛙帽最难。

这是我做暂停挑战视频用的 Codex Skill。你给一个题材，Codex 就能按这套方法设计动作、制作动画、检查哪些画面能停中。也可以让它自己想题。视频靠播放器暂停，画面上的早晚和毫秒数已经逐帧画好。

## 第一次用，跟着做三步

1. 下载上方的 **pause-challenge.zip**，在电脑上完整解压。可以先打开包里的小猫 MP4 试一把。
2. 用 Codex 打开解压后能看见 `SKILL.md`、`references`、`scripts` 的那一层文件夹。保留整个文件夹，里面的脚本要配合使用。
3. 复制这段话给 Codex，可以把熊猫换成你想到的东西。

> 请读取当前文件夹的 SKILL.md 和用到的参考文件。做一条「给熊猫戴墨镜」的原创暂停挑战，12 秒竖屏，3 次机会，越往后越难。镜框正好架在鼻梁上时显示 0 毫秒。逐帧检查后交付 MP4。

视频制作需要电脑有可用的绘图和编码工具。若 Codex 提示缺依赖，可以先发「请列出缺少的工具和用途，优先用本机已有的，在当前项目里完成」。小猫样片附了可运行的源代码，其他题材由 Codex 另做画面，成片会随工具和题材变化。

## 下一条怎么做

| 你想做什么 | 在同一个对话里接着发 |
| --- | --- |
| 没有灵感 | 用这个 Skill 自己想 5 个好玩的暂停挑战，写清按早了、按中了、按晚了分别发生什么，先不制作。 |
| 想直接做下一期 | 继续用这个 Skill，自己换个生活里的新题，换掉主角、动作和错过的后果，直接做成 12 秒竖屏 MP4。 |
| 想让家人也能玩 | 第一轮留半秒，后面两轮逐渐变难。让物体真的停在正确位置，再核对数字。 |
| 想做成长片 | 做一条 80 秒的毕业照暂停挑战，从戴正眼镜到全员看镜头，6 关，每关 3 次。先给我看每关设计。 |

## 经常用，可以装进 Codex

把下面整句复制到电脑上的 Codex。安装前需要能访问 GitHub。安装完成后重新启动 Codex，在自己的项目里用 `$pause-challenge` 调用。

~~~text
请用 $skill-installer 从 https://github.com/junnandu206-prog/pause-challenge/tree/main/.agents/skills/pause-challenge 安装 pause-challenge。若已有同名 Skill，请保留旧版，先告诉我。
~~~

如果你从 GitHub 的 Code 菜单下载了源码，Skill 在 [`.agents/skills/pause-challenge`](.agents/skills/pause-challenge)，示例视频在 [docs](docs)。直接下载页首的完整包更方便。

## 想看它是怎么做的

- [重做小猫样片并检查 25 张关键画面](.agents/skills/pause-challenge/references/demo.md)
- [12 秒的三种玩法](.agents/skills/pause-challenge/references/short-cases.md) · [怎么换题](.agents/skills/pause-challenge/references/ideas.md)
- [多关挑战、数字彩蛋和 80 秒示例](.agents/skills/pause-challenge/references/multi-level.md)
- [核对帧数、计时、画面与视频时间戳](.agents/skills/pause-challenge/references/clock.md)

本工具由 **钧男AI（Duunan）** 免费分享。欢迎拿它练习、创作自己的暂停挑战。发布前用自己的手机试看一次，平台转码和播放器操作可能影响实际能停在哪一帧。
