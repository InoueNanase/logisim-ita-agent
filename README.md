# Logisim-ITA Agent

**让 AI 直接在 Logisim-ITA 里搭电路、跑仿真、出报告图。**

![Logisim-ITA Agent：说需求 → 自动搭建 → 拿 .circ、仿真结果和报告 PNG](docs/readme-hero.svg)

还在 Logisim 里一根根拖导线、截图贴实验报告？这个工具给 Logisim-ITA 加了一层 AI 操作接口：你（或你的 AI 助手）用 JSON-RPC 描述要建什么，它在同一个 JVM 里调用 Logisim-ITA 原生的组件库、布线模型和传播器，把 `.circ` 电路建出来、跑完仿真，再导出可以直接贴进实验报告的 PNG。

- **ITA 原生**：不是给 Logisim-evolution 写的插件再硬凑兼容，组件、布线、仿真全部走 Logisim-ITA 本体，导出的 `.circ` 用原版 Logisim-ITA 直接打开。
- **不只是生成文件**：能运行原生仿真、按测试向量逐项验证、导出各输入状态的报告图集，生成完当场知道对不对。
- **开箱有样例**：Windows 发行包 `outputs/` 里有半加器、带隧道和分线器的多路选择器、四位寄存器，以及它们的报告 PNG 和测试向量结果。

## Windows 启动

从 GitHub Releases 下载并解压 `logisim-agent-windows.zip`，或者克隆仓库后在仓库根目录运行。需要 Python 3.10+ 和 JDK 11+。本项目在 Windows 11、Python 3.13 和 JDK 21 上验收。可通过 `JAVA_HOME` 指定 JDK。首次启动编译 host，之后复用 `work/host-cache/`。

```powershell
.\logisim-agent.cmd capabilities
.\logisim-agent.cmd serve
```

CLI 以当前目录为工作区。用 `--workspace` 指定其他已存在的目录。运行时优先选用本地 Maven 构建的上游 JAR，其次使用发行包内置的 JAR，最后使用根目录的原版 `Logisim-ITA.exe`。有明确目标时可使用 `--core` 或 `LOGISIM_ITA_CORE` 选择 EXE/JAR。

## 生成和使用样例

```powershell
python examples/generate.py work/demo
.\logisim-agent.cmd render work/demo/half-adder.circ work/report.png --scale 3
.\logisim-agent.cmd render work/demo/half-adder.circ work/half-adder-states.zip --states examples/half-adder-states.json
.\logisim-agent.cmd vectors work/demo/register4.circ examples/register-vectors.json work/register-report.json
```

Windows ZIP 的 `outputs/` 包含半加器、四位寄存器、配有隧道和分线器的多路选择器、报告 PNG、状态图集和测试向量结果。用原版 Logisim-ITA 打开其中的 `.circ`。浏览器打开各状态目录的 `index.html` 可预览，直接复制独立 PNG 到实验报告。状态 ZIP 和目录使用新路径生成。

## 构建和验收

```powershell
powershell -ExecutionPolicy Bypass -File scripts/build-upstream.ps1
python tests/verify.py m0
python tests/verify.py m1
python tests/verify.py m2
python tests/verify.py m3
python tests/verify.py m4
python tests/verify.py m5
```

从仓库根目录运行验收。打包前用 `python examples/generate.py outputs` 在新目录中生成样例，再运行 `python scripts/package.py`。源码构建需要 Git 和 Maven。M4 像素回归需要 Pillow。CLI 和运行时无需第三方 Python 库。每次验收在 `work/reports/` 记录命令、实际结果和日志。

- [Agent API 与事务规则](docs/api.md)
- [兼容矩阵和排障](docs/compatibility.md)
- [Agent 操作提示词示例](docs/agent-prompt.md)
- [JSON Schema](schemas/rpc.schema.json)
- [上游来源及许可](NOTICE.md)
