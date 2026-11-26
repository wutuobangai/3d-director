# 3d-director

> 最后核查：2026-11-26。这次改了素材下载脚本：Kenney 素材的自动下载入口变了，脚本改成用手动下载的官方素材包。脚本语法检查通过；没有重新跑 Blender 渲染，Blender 5.x 下的效果没有重新验。

> 阿浩整理的 3D 动画导演资料与 Blender 脚本，先看[中文说明](https://github.com/wutuobangai/3d-director/blob/main/README.zh-CN.md)；更多 AI 实战做法在[资料站](https://cal.wutuobangai.com)。

**把一句话讲成一段低多边形 3D 动画：搭一座小城，让包裹代表任务，用镜头带人看懂系统怎么运转。**

[English](README.md) · [给 Agent 看的说明](SKILL.md) · [从需求到成片的例子](references/workflow.md)

## 先看效果

![金色傍晚：路线揭示、包裹跟随和到站反馈](docs/demo.gif)

实渲演示：960 像素宽、3 秒、无声；同一包裹沿路线前进，到站后亮绿灯并停留。

## 它能帮你干什么

- 搭一个风格统一的小城，或者给你已有的 GLB 模型拍一段转台展示。
- 安排推进、环绕、跟随镜头，选择清晨、金色傍晚、夜晚或雪景光照。
- 先出小尺寸预览和抽帧总图，看清问题再花时间渲染全片。
- 一次输出视频、逐帧图片、打包的 Blender 工程、带镜头/帧号/时间标签的 4×3 总图和渲染耗时记录。

小城脚本已经带建筑、道路、树、移动包裹，以及“路线揭示 → 跟随 → 到站反馈”三个镜头；进屏幕模式另带匹配转场。传送带、定制故事、字幕和声音还需要制作。[完整例子](references/workflow.md)演示了怎么复用现有函数，做出“任务沿传送带处理”的短片。

## 需要准备什么

- **Blender 5.x**：真正负责搭场景和渲染的软件。
- **ffmpeg**：把逐帧图片合成视频，需要包含 `libx264`；`ffprobe` 用来读视频参数。
- **Python 3、Bash**；如果下载免费素材，还需要 **curl**。
- 能运行本地命令的 **Claude Code 或 Codex**。
- **Meshy 可选**：只有你决定生成额外模型时才需要账号和积分。

命令行能找到 `blender` 就可以；Mac 也会检查 Blender 的常见安装位置。装在别处时，用 `BLENDER_BIN` 指定程序位置；另有 `FFMPEG_BIN`、`FFPROBE_BIN` 和 `PYTHON_BIN` 可配置。Windows 需要提供 Bash 的环境，并配置好程序路径。
详细参考里有 Blender 5.2 的做法，使用其他 5.x 小版本时要核对支持情况。

## 安装：选你正在用的工具

在下载好的仓库根目录运行。复制的是说明、脚本、参考资料和许可，不会把你的渲染工程一起装进去。没识别到新 Skill 时，重新开一个会话。

Claude Code：

```bash
mkdir -p ~/.claude/skills/skill-3d-director
cp -R SKILL.md scripts references LICENSE ~/.claude/skills/skill-3d-director/
```

Codex：

```bash
mkdir -p ~/.codex/skills/skill-3d-director
cp -R SKILL.md scripts references LICENSE ~/.codex/skills/skill-3d-director/
```

安装目录和 Skill 内部名字都叫 `skill-3d-director`，保持一致，符合 [Agent Skills 规范](https://agentskills.io/specification)。如果已经装过，先保留你自己改过的内容，再决定是否覆盖。

装好后可以直接说：“用 skill-3d-director，把自动化系统讲成一座小城，任务是传送带上的包裹。先给我看预览，不要付费生成。”

## 快速开始：三条命令

在仓库根目录或安装后的 Skill 目录运行。每次换一个新的输出目录，避免覆盖之前的片子。

```bash
# 1. 下载免费的 CC0 素材；只用基础几何体时可以跳过。
# Kenney 下载入口已改，先跳过；默认用基础几何体出预览。素材可稍后从官网手动下载。

# 2. 先渲染 2 秒小尺寸预览，同时生成抽帧总图。
bash scripts/render.sh town --palette pastel --preset golden --camera follow-path --resolution 640x360 --frames 48 --fps 24 --samples 16 --output-dir renders/preview-v001

# 3. 看过预览视频和总图、确认可以后，再渲染 10 秒高清片。
bash scripts/render.sh town --palette pastel --preset golden --camera follow-path --resolution 1920x1080 --frames 240 --fps 24 --samples 64 --output-dir renders/final-v001
```

**第二条跑完先停一下，看图、看片。** 总图在 `renders/preview-v001/contact-sheet.jpg`，视频是同目录的 `render.mp4`，用你常用的播放器打开。
这个入门预览会把包裹的路线压进 2 秒，不能用来判断最后 10 秒版本的节奏。想按成片原速度抽取每个镜头的 2 秒预览，照[完整流程](references/workflow.md)做。
总图会自动补拍转场和到站事件的相邻帧，额外页面和顺序见 `contact-sheet-map.json`。PNG 使用 AgX 后的 sRGB 显示编码，MP4 明确转换为有限范围 BT.709；`video-metadata.json` 保存实际视频读回的帧数、时长和色彩标签。
全片出来后也要看它自己的总图和连续播放，再按[验收清单](references/acceptance-checklist.md)检查。默认输出没有配音、音乐和字幕。

## Meshy 会花积分，先说清再生成

已有模型够用，就不需要开 Meshy。要生成时，先报“几个模型、预览和精修各多少积分、合计多少、最多花多少”，核对当时的价格并得到同意，再运行。
`--dry-run` 只给估算，不发请求。密钥通过环境变量 `MESHY_API_KEY` 提供，不把值写进命令、文件或聊天。`--max-credits` 检查的是脚本估算，不是服务商的扣费硬上限。具体用法见 [SKILL.md](SKILL.md)。

## 素材能商用吗

这里的代码和文档用 **MIT**，见 [LICENSE](LICENSE)。
[Kenney 的游戏素材](https://kenney.nl/support)和 [Poly Haven 素材](https://polyhaven.com/license)用 **CC0**，允许商用。下载器会保留原来的许可说明，并生成 `assets/ASSET-LICENSES.txt`。它们的许可单独算，不会变成 MIT。
Meshy 生成物、另外找来的模型、字体、音乐和商标，要分别看各自的使用条件。

`.gitignore` 已排除工作目录、渲染输出、下载素材和环境变量文件；发布前仍要看实际准备上传的文件。已经被 Git 跟踪的文件，不会因为加了忽略规则就自动消失。

## 更多免费工具

由 **Happy AI** 出品。[Happy AI 免费知识库](https://wutuobangai.top/knowledge.html?utm_source=github&utm_medium=readme&utm_campaign=3d-director) · [更多工具](https://wutuobangai.top/index.html?utm_source=github&utm_medium=readme&utm_campaign=3d-director#tools) · [联系 Happy AI](https://wutuobangai.top/index.html?utm_source=github&utm_medium=readme&utm_campaign=3d-director#wechat)
