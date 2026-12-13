# 高中物理互动课件库（鲁科版 2019）

面向课堂演示与学生自学的单文件 HTML 互动物理课件展示与下载站点（现代渐变玻璃风，零外部 CDN 依赖）。

- **在线访问（GitHub Pages）**：https://ryusei0618.github.io/physics-demos/
- **源码仓库**：https://github.com/Ryusei0618/physics-demos
- **原创署名与版权**：`Ryusei`（`© 2026 Ryusei 原创制作 · 仅供教学交流与学习使用`，相关常量配置在 `build_site.py` 顶部）

## 目录结构

```text
E:\DSH Data\物理课件网站\
├── build_site.py   # 同步源课件、清洗调试注释并生成 index.html 与 catalog.json
├── index.html      # 静态展示主页（内嵌 catalog JSON，兼容 file:// 与 GitHub Pages）
├── catalog.json    # 课件元数据清单备份（UTF-8 无 BOM）
├── .nojekyll       # GitHub Pages 禁用 Jekyll 处理标记
├── README.md       # 本说明文档
└── demos\          # 同步并剥离验收注释后的单文件 HTML 课件副本
```

## 构建与清洗逻辑说明

1. **只读源目录**：`/E:/DSH%20Data/物理课件`（`build_site.py` 仅读取其中的 `*.html`，不改动任何源文件）。
2. **调试注释双兼容剥离**：同步至 `demos/` 时，自动移除以下单/双标签形式的验收注释块并统一写入 UTF-8 无 BOM：
   - `<!-- DSH-REPORT:START ... DSH-REPORT:END -->` 与 `<!-- DSH-REPORT:START -->...<!-- DSH-REPORT:END -->`
   - `<!-- AGY-REPORT:START ... AGY-REPORT:END -->` 与 `<!-- AGY-REPORT:START -->...<!-- AGY-REPORT:END -->`
3. **教材归类与展示特性**：依据**鲁科版（2019 版，廖伯琴主编）**高中物理教材目录映射「必修一 / 必修二 / 必修三 / 选择性必修 / 通用专题」（例如《平抛运动》归入「必修二 · 第2章 抛体运动」），并提供课型主题配色、一句话演示亮点、教材模块与二级章节联动筛选，以及顶栏/页脚原创署名与 GitHub 主页入口。
4. **增量清理**：若源目录删除了旧课件，`build_site.py` 会自动清理 `demos/` 下对应的过期副本。

## 日常新增或更新课件流程（pwsh）

在 `/E:/DSH%20Data/物理课件` 新增或更新 `.html` 课件后，在 PowerShell 7（`pwsh`）中执行以下命令完成重新构建与推送：

```powershell
Set-Location "E:\DSH Data\物理课件网站"
& "C:\Users\PC\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe" -B build_site.py
& "E:\Zcode tools\Git\cmd\git.exe" add .
& "E:\Zcode tools\Git\cmd\git.exe" commit -m "update: sync physics demos"
& "E:\Zcode tools\Git\cmd\git.exe" push
```

> 若从本机直连 GitHub 推送，请在同一个 `pwsh` 会话中先设置代理环境变量：
> `$env:HTTP_PROXY="http://127.0.0.1:7890"; $env:HTTPS_PROXY="http://127.0.0.1:7890"`
