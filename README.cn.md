<div align="center">

[English](README.md) | [한국어](README.ko.md) | [中文](README.cn.md)

<img src="assets/readme/banner.jpg" width="100%" alt="WIGTN Plugins：一个插件，7 个智能体，从创意到通过验证的提交。/prd、/screen-spec、并行 /implement、/auto-commit">

**一个插件。7 个智能体。从创意到通过验证的提交。**

![Version](https://img.shields.io/badge/v0.1.37-Unified_Plugin-FF6B6B?style=for-the-badge)
![Agents](https://img.shields.io/badge/7-Agents-5A67D8?style=for-the-badge)
![Commands](https://img.shields.io/badge/5-Commands-38B2AC?style=for-the-badge)
![Skills](https://img.shields.io/badge/13-Skills-00D4AA?style=for-the-badge)

[![GitHub Stars](https://img.shields.io/github/stars/wigtn/wigtn-plugins?style=flat-square)](https://github.com/wigtn/wigtn-plugins/stargazers)
[![License](https://img.shields.io/badge/license-Apache_2.0-blue?style=flat-square)](LICENSE)
[![Contributors](https://img.shields.io/github/contributors/wigtn/wigtn-plugins?style=flat-square)](https://github.com/wigtn/wigtn-plugins/graphs/contributors)
[![Last Commit](https://img.shields.io/github/last-commit/wigtn/wigtn-plugins?style=flat-square)](https://github.com/wigtn/wigtn-plugins/commits/main)

</div>

---

## 为什么选择 WIGTN Plugins？

**没有这个插件：**
打开 Claude Code → 写一个模糊的提示 → 得到通用代码 → 花 30 分钟修复 → 重复。

**使用 WIGTN Plugins：**
运行 `/prd` → 获得结构化契约 → 按需生成界面规格 → 实现 → 仅在配置的检查通过后提交。

---

## 它做什么

WIGTN Plugins 是一个 Claude Code 插件，由 7 个专业智能体负责需求、架构、实现和审查。它只并行执行相互独立的任务，并将同一份契约从 PRD 贯穿到提交。

对 WIGTN 成员，它还维护一个团队知识 Wiki：在 WIGTN 仓库中学到的内容会被收集，并在之后的工作中作为上下文返回（[详情](#团队知识-wiki)）。

```
/prd "基于 OAuth 的 SaaS 仪表盘"  →  基于契约生成 PRD + 任务计划
/screen-spec dashboard             →  (有 UI 时) IA + 流程 + 屏幕规格 + 可点击 HTML 线框图
/implement --parallel              →  后端 + 前端 + AI + 运维团队同时构建
/auto-commit                       →  findings 汇总 + 客观检查 + 提交
```

---

## 快速开始

```bash
# 安装
/plugin marketplace add wigtn/wigtn-plugins
/plugin install wigtn-plugins@wigtn-plugins

# 体验 — 这就是完整的工作流
/prd 现代设计的 AI 创业公司落地页
/implement ai-landing
/auto-commit
```

就这样。插件会处理 PRD 生成、4 类质量分析、架构与设计决策、并行构建、代码审查和提交。

---

## 流水线

<img src="assets/readme/pipeline-flow.jpg" width="100%" alt="端到端流水线：/prd（上下文、规模等级、四个对抗视角）→ /screen-spec（IA、用户流程、低保真线框 HTML）→ /implement --parallel（Backend、Frontend、AI Server、Ops 团队共享 SHARED_CONTEXT）→ /auto-commit（有证据的发现、客观检查、PR）">

| 步骤 | 内容 | 何时停止 |
|---|---|---|
| `/prd` | 收集项目上下文，询问规模和输出位置，编写 PRD 与 PLAN 台账。`prd-reviewer` 从四个视角（完整性、可行性、安全、一致性）审查 | 仍有 Critical 项 |
| `/screen-spec` | 仅当 PRD 含前端页面时：IA、用户流程、页面规格、线框图、交接文档 | 缺少状态矩阵或用户流程 |
| `/implement` | 判断工作规模（quick-fix / feature / greenfield），制定计划，写代码前请你确认。只有两个以上团队的工作量大、相互独立且不改同一文件时才并行，否则在一个上下文中按顺序完成。只有测试无法覆盖，或涉及认证、支付、数据时才启动单独的验证者 | 你没有确认 |
| `/auto-commit` | 带文件、行号、严重度和证据的 findings → 汇总（critical ≥1 为 FAIL，major ≥1 或 minor ≥5 为 WARN）→ 钩子运行 typecheck/lint → 提交与 PR | 汇总 FAIL 或检查失败 |

各团队通过代码、`SHARED_CONTEXT` 和 PLAN 台账共享契约，值得长期保留的决定写入 `MEMORY.md`。

---

## 命令

| 命令 | 功能 |
|------|------|
| `/prd <功能>` | 根据功能创意生成 PRD + 分阶段任务计划。固定九个章节（Overview、Goals、User Scenarios、Metrics / KPIs、Features & Requirements、Technical Requirements、Timeline、Q&A、References），可选韩语或英语。先询问文档放在哪里：Confluence 页面（已连接 Confluence MCP 时）、用于 Google Docs 的 .docx，或 Markdown。韩语文档在交付前会做一次措辞润色 |
| `/screen-spec <功能>` | 可选 UI 阶段：IA + 用户流程 + 屏幕规格 + 可点击 HTML 线框图 + Dev Handoff。灰度 + 语义色 lo-fi 线框图（风格决策在 `/implement` 阶段） |
| `/implement <功能>` | 自动并行模式检测，进行设计 + 构建（如存在 screen-spec 产物则作为输入使用） |
| `/auto-commit` | 有证据支持的 findings → 确定性汇总 → 客观检查 → 提交 + PR |
| `/review-pr <PR>` | 在终端审查 GitHub PR：diff 分析、severity findings、行内评论 |

---

## 团队知识 Wiki

面向 WIGTN 成员。除非你自己配置 Wiki，插件不会在 `github.com/wigtn/` 仓库之外收集任何内容。

| 时机 | 做什么 |
|------|--------|
| 每次回复结束 | 把会话改写成一篇关于“学到了什么”（而非“做了什么”）的短文，经四步门禁过滤密钥、个人信息和客户标识后，推送到 `wigtn/wigtn-team-wiki`（私有）的 `per-user/<用户>/` |
| 每次提问 | 把最多 3 篇相关笔记（标题 + 一行摘要）加入上下文 |
| 会话开始 | 拉取团队成员的新笔记，并推送上次会话未能推送的提交 |

- 每篇笔记从固定图例（AI, MLOps, Back-End, Front-End, DevOps, DataBase, Design-Pattern, SRE, Algorithm, Math, Research）中选一个领域，并带几个标签。Wiki 据此生成 `INDEX.md` 以及领域、项目、标签页面，可用 `openwiki visualize` 以图的形式查看。
- 参与需要 Wiki 仓库的写权限和 GitHub 的 git 凭据。设置文件中的 `exclude` 和 `enabled: false` 始终优先。设置文件的查找顺序见 `knowledge-wiki` 技能。
- 策略：[`contracts/INGEST-POLICY.md`](plugins/wigtn-plugins/contracts/INGEST-POLICY.md)。配置与诊断：[`skills/knowledge-wiki/SKILL.md`](plugins/wigtn-plugins/skills/knowledge-wiki/SKILL.md)。

---

<img src="assets/readme/agent-memory-tiers.jpg" width="100%" alt="智能体分层：协调者（team-build-coordinator）、开发者（frontend-developer、backend-architect、mobile-developer、ai-agent）、质量与护栏（code-reviewer、prd-reviewer），均连接到三层共享记忆：MEMORY.md、SHARED_CONTEXT、PLAN 台账">

<details>
<summary><b>智能体（7 个）</b> — 点击展开</summary>

### 协调器

| 智能体 | 角色 |
|--------|------|
| `team-build-coordinator` | 并行分配后端、前端、AI、运维团队 |

### 开发者

| 智能体 | 角色 |
|--------|------|
| `frontend-developer` | React 19、Next.js 16+、项目自身的设计系统 |
| `backend-architect` | API 设计、数据库架构、后端模式 |
| `mobile-developer` | React Native / Expo、原生模块 |
| `ai-agent` | WhisperX STT、OpenAI/Anthropic 集成 |

### 质量

| 智能体 | 角色 |
|--------|------|
| `code-reviewer` | 有证据的 findings 与确定性的 PASS/WARN/FAIL 汇总，供 `/auto-commit` 和 `/review-pr` 使用 |
| `prd-reviewer` | 在完整性、可行性、安全性、一致性中发现缺口 |

</details>

<details>
<summary><b>技能（13 个）</b> — 点击展开</summary>

| 技能 | 提供内容 |
|------|---------|
| `code-review-levels` | 深度审查（Level 3：调用链、边界情况、并发）和架构审查（Level 4：依赖方向、边界、规模） |
| `frontend-design` | 原样内置的 Anthropic 设计技能（Apache-2.0）。项目没有设计系统、你也没有提供设计稿时，`/implement` 用它设计新页面 |
| `wigtn-writing` | 去除韩语和英语文本中的 AI 腔。编写界面文案、文档和演示时，其他技能也遵循这套规则 |
| `architecture-diagram` | 生成可提交的手绘风格架构/流程图 SVG + PNG（Excalidraw / Mermaid handDrawn 风格：粗糙轮廓、柔和的排线填充、手写标题；也支持简洁风格）。先在真实浏览器中测量文字尺寸再用 ELK 布局，文字不会被截断；字体内嵌于 SVG；出现溢出或重叠时布局检查会报错 |
| `demo-video` | 用 Remotion 制作产品/系统演示视频。先确定时长上限和分辨率，一份脚本同时生成字幕和（可选）TTS 语音；录制前逐条对照代码和结果文件核实脚本中的说法与数字；真实录屏放入 capture slot（空 slot 渲染占位图）；先按清单检查静帧再整体渲染，并用 ffprobe 测量输出。提供论文演示用 `paper-demo` 和介绍用 `showcase` 两种配置 |
| `knowledge-wiki` | 团队知识 Wiki 的配置、策略查看、诊断和手动积累。收集与回忆由钩子自动完成，此技能用于检查和调整 |
| `paper-scout` | 获取最近的 arXiv 论文，附上 Hugging Face Daily Papers 的点赞数作为热度信号，跳过已展示过的论文，并按关注领域配置（`~/.config/wigtn/paper-scout/profile.md`，没有则用 `references/profile.md`）筛选后用韩语整理。按需深入阅读单篇论文的 TeX 源码和图片。尚未接入 Semantic Scholar 和 OpenReview |
| `paper-workflow-figure` | 将论文的架构/工作流图（Figure 1）制作为由 Python 脚本生成的 TikZ 矢量图，包含图示元素、彩色预览、印刷尺寸的灰度校样和设计审查循环。需要支持 TikZ 的 `pdflatex` 和 poppler（`pdftoppm`）；`scripts/ensure_tex.sh` 负责检查并显示或执行安装命令；缺少时会停止，而不是改用位图 |
| `screen-spec` | 从 PRD 生成 5 种 UI 产物 — IA、用户流程、屏幕规格、可点击 Wireframe HTML、Dev Handoff。灰度 + 语义色 lo-fi 线框图（风格在 `/implement` 决定）。由 `/screen-spec` 调用 |
| `team-memory-protocol` | 并行构建中跨智能体共享上下文（SHARED_CONTEXT）管理 |
| `wigtn-artifact` | 将文档型页面制作为 claude.ai artifact，并在同一地址上逐层打磨（结构 → 间距与文字 → 颜色 → 细节）。先询问格式（一页摘要、长篇指南、数据介绍、状态看板）；整理研究的页面不再询问，直接使用研究报告格式：标题下每项研究一个标签页，目录随标签页变化，每项研究包含 Story（Loophole → Approach → Finding）、研究问题、论文全部 figure 及说明、技术细节、附出处的结果、Unique Insight、Bottlenecks 与 Scalability。之后用宽松的行高、字距和段距、Pretendard 正文字体与 WIGTN 颜色变量组装仅浅色主题的起始文件。带左侧目录的页面在目录顶部放置 WIGTN 标志（使用团队本地的标志文件，没有时改用 CSS 文字标志），研究报告的 Overview 卡片为每项研究显示进度条。图示由 JSON 输入经 ELK 布局生成，出现重叠、绕行连线或未标记的循环时会中止 |
| `wigtn-html` | 把演讲材料做成在浏览器中翻页的单个 `.html` 文件，用来代替 .pptx。固定 1280×720 舞台上的 16:9 幻灯片会随窗口缩放，支持键盘和滑动翻页、分步显示、标签页、点击节点只保留相连连线的图示、嵌入网页截图的证据栏、条形对比、大数字行、目录和演讲者备注，通过浏览器打印可得到每页一张幻灯片的 PDF。叙事规则来自 `wigtn-ppt`，字体与颜色变量来自 `wigtn-artifact`。Pretendard 仅保留用到的字形并与图片一起内嵌，可离线打开，通过邮件发送也不会损坏。也可以把滚动阅读的文档导出为单个文件 |
| `wigtn-ppt` | 从故事出发生成可编辑的 .pptx 演讲或汇报材料：先确定一句话论点和阶段地图（目录），再为每页确定论断式标题、副标题、证据、关键数字和出处。构建前由检查器拦截主题式标题、无出处的数字、前面没有反方论据的提案、溢出的文字和韩文空格错误。固定网格上的 16 种布局（标题 28pt、副标题 16pt、正文 14pt 以上），原生图表、可在 PowerPoint 中转换为形状的 SVG、演讲者备注，并用 LibreOffice 渲染检查。提供 WIGTN Light/Dark 与中性主题，也可使用主题文件；仍支持 HTML 输出。模板打包一类演示文稿的规则（页面框架、主题、骨架、推荐布局、语气规则、示例）：`talk`（默认）和 `briefing`（结论先行，每页有眉标、论断式标题、☞ 结论、出处与状态），另附新模板起始文件和由参考演示文稿制作模板的指南。结构与流程图默认使用 `architecture-diagram`，复用论文图时选择 `paper-workflow-figure` |

</details>

<details>
<summary><b>钩子（6 个）</b> — 点击展开</summary>

| 钩子 | 触发器 | 功能 |
|------|--------|------|
| 危险命令拦截 | `Bash` PreToolUse | 拦截 `rm -rf /`、`git push --force`、`git reset --hard`、`DROP TABLE` |
| 提交质量门禁 | `Bash` PreToolUse（`git commit`） | 运行 `hooks/gate.sh`：没有近期门禁 PASS 的 `/auto-commit` 提交会被拦截；`.wigtn/checks.sh`（typecheck/lint）失败时拦截提交 |
| 门禁状态检查 | SessionStart | 无法解析门禁脚本路径时（提交将不经检查通过）向用户和 Claude 发出警告 |
| 知识 Wiki 积累 | Stop（异步） | 经策略门禁将会话中学到的内容积累到团队 Wiki。`github.com/wigtn/` 仓库的工作无论目录位置都进入 `wigtn-team-wiki`，其他仓库仅在已配置时 |
| 知识 Wiki 回忆 | UserPromptSubmit | 将最多 3 条相关 Wiki 笔记（标题 + 一行摘要，不超过 1,200 字）加入上下文。只读取本仓库写入的 Wiki，因此被 exclude 的仓库不会收到 |
| 知识 Wiki 同步 | SessionStart（异步） | 拉取团队成员的新笔记，并推送上次会话未能推送的提交。首次运行时 clone Wiki |

</details>

---

## 场景

<details>
<summary><b>从零开始的全栈 SaaS</b></summary>

```bash
/prd 带看板和团队协作的项目管理工具
# → 4 视角分析："缺失：实时同步、角色权限"

/implement --parallel project-management
# 后端：API 端点、Prisma 模型、认证中间件
# 前端：看板、团队视图、仪表盘
# 运维：Dockerfile、GitHub Actions CI/CD

/auto-commit
# findings 汇总 PASS + 客观检查通过 → 自动提交
```

</details>

<details>
<summary><b>React Native 移动应用</b></summary>

```bash
/prd 带运动记录、进度图表、Apple Health 同步的健身追踪器

/implement fitness-tracker
# Expo Router + Zustand + MMKV + React Query
# 生物认证、触觉反馈、离线同步
```

</details>

<details>
<summary><b>设计驱动的落地页</b></summary>

```bash
/prd 现代设计的 AI 创业公司落地页

/implement ai-landing
# 尚无设计系统 → frontend-design 从产品主题拟定方案，由你确认
# Hero、Features、Pricing、CTA — 应用已确认的设计方案
```

</details>

<details>
<summary><b>后端 API + AI 功能</b></summary>

```bash
/prd 带 WhisperX STT 和 LLM 摘要的转录服务

/implement --parallel transcription-service
# 后端 → API + DB + 认证
# AI → WhisperX + OpenAI/Anthropic 模式
# 前端 → 上传 UI + 转录查看器
```

</details>

---

## 技术栈

| 领域 | 技术 |
|------|------|
| 前端 | React 19、Next.js 16+、Tailwind CSS、Radix UI |
| 后端 | NestJS、Express、FastAPI、Prisma、Drizzle |
| 移动端 | React Native 0.73+、Expo SDK 52+ |
| AI | WhisperX、OpenAI GPT、Anthropic Claude |
| DevOps | Docker、Kubernetes、GitHub Actions |
| 设计 | Anthropic `frontend-design` 技能（内置）、HIG、MD3 |

---

## 贡献

目录结构、约定和版本管理见 [CONTRIBUTING.md](CONTRIBUTING.md)。提交 PR 前运行与 CI 相同的检查：

```bash
python3 .github/scripts/validate_plugin.py      # manifests, counts, version
python3 .github/scripts/check_contracts.py      # prompt contracts, hooks schema
python3 .github/scripts/test_knowledge_wiki.py  # knowledge-wiki boundaries (no model calls)
python3 .github/scripts/test_brand.py           # logo lookup and trimming
bash .github/scripts/test_gate.sh && bash .github/scripts/test_danger_hook.sh && bash .github/scripts/test_context_scripts.sh
```

---

## 许可证

Apache License 2.0 — 参阅 [LICENSE](LICENSE)。

---

<div align="center">

**Built by [WIGTN](https://wigtn.com)**

一支来自韩国的独立 AI 团队，为客户构建产品，并公开所学。

</div>
