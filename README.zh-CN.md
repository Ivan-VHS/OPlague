# OPlague

![OPlague — Ivan-VHS portfolio hero](docs/uiux/hero.svg)

**IVAN-VHS / IMPERIAL NOIR & GLASS.** 本项目属于采用统一视觉外壳的工程作品集；OPlague 的只读边界、证据模型与技术限制仍为首要准则。[作品集品牌规范](https://github.com/Ivan-VHS/Reaper/blob/main/docs/IVAN_VHS_PORTFOLIO_BRAND_STANDARD_V1.md)。

**只读硬件清单与驱动包分析工具。**

OPlague 收集本地设备信息，检查选定的驱动包文件，并生成带有来源记录的证据报告。其检查流程保持只读：不会安装、加载或修改驱动。

[![CI](https://github.com/Ivan-VHS/OPlague/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/OPlague/actions/workflows/ci.yml)
[![Desktop build](https://github.com/Ivan-VHS/OPlague/actions/workflows/desktop-build.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/OPlague/actions/workflows/desktop-build.yml)
[![CodeQL](https://github.com/Ivan-VHS/OPlague/actions/workflows/codeql.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/OPlague/actions/workflows/codeql.yml)

## 主要工作流

- 检查 Windows Plug-and-Play 设备身份、状态和制造商信息。
- 有界解析 INF、ZIP 和 UDRV 输入。
- 比较规范化 hardware ID，并生成供人工复核的候选项。
- 检查选定的 Authenticode 签名元数据。
- 将有序检查证据保存为本地 JSON 记录。
- 校验并运行受限的 OPL 检查计划。

## 能力与边界

| 组件 | 当前职责 | 不能证明 |
|---|---|---|
| 设备清单 | Windows PnP 元数据 | 驱动健康状态 |
| 驱动包检查 | 路径、条目、大小、哈希和元数据限制 | 没有恶意软件或绝对安全 |
| 签名检查 | 签名、发布者和时间戳元数据 | 已签名驱动一定安全 |
| Hardware-ID 匹配 | 精确的规范化标识符 | 完整设备兼容性 |
| UDRV v1 | 版本化清单和文件完整性元数据 | 安装或加载驱动 |
| OPL v1 | 类型化、有界、工作区受限的检查计划 | 任意主机代码执行 |
| Evidence Case v1 | 本地 JSON 记录与追加式 hash chain | 数字签名或不可否认性 |
| Rust desktop | 基于 Slint 的设备清单界面 | 与所有 Python 检查能力完全等价 |

实时 Plug-and-Play 收集仅支持 Windows。离线文件和保存报告分析可在受支持的主机上运行。导入文件始终视为不可信输入，并受到 parser 与资源限制。

OPlague 不安装、删除、启用、禁用或修改驱动；不刷写固件；不执行驱动包 payload，也不加载被检查的 DLL。Hash 用于识别字节，不等于发布者签名。

## 运行 Python 工作台

需要 Python 3.10+。

~~~sh
python oplague_app.py
~~~

检查 UDRV 包并输出 JSON：

~~~sh
python tools/udrv_inspector.py path/to/package.udrv --json
~~~

校验并运行 OPL 示例：

~~~sh
python -m oplague.lang check examples/config-audit.opl
python -m oplague.lang run examples/config-audit.opl
~~~

运行 Python 测试：

~~~sh
python -m unittest discover -s tests -v
~~~

## 构建 Rust workspace

需要 Rust 1.85+ 和 Cargo。

~~~sh
cargo build --workspace
cargo test --workspace
cargo run -p oplague-desktop
~~~

Workspace 使用 Rust edition 2024，并在 workspace crates 中禁止 unsafe Rust。Slint 桌面目标是独立应用界面，不会让 Windows 专属设备收集变得跨平台。

## 证据审查

在作出结论前检查输入来源、parser 警告、未知字段和资源限制结果。Hardware ID 匹配只是待审查候选，不是兼容性结论。Hash chain 提供记录完整性关联，不是数字签名。

## 文档与许可证

- [架构](docs/ARCHITECTURE.md)
- [功能矩阵](docs/FEATURES.md)
- [UDRV v1 格式](docs/UDRV_FORMAT_V1.md)
- [OPL 语言](docs/OPL_LANGUAGE_V1.md)
- [Evidence Case v1](docs/OPLAGUE_EVIDENCE_CASE_V1.md)
- [安全策略](SECURITY.md)
- [贡献指南](CONTRIBUTING.md)

许可证：[Apache-2.0](LICENSE)。

## 新手资源

- [入门指南](GETTING_STARTED.zh-CN.md)
- [常见问题](FAQ.zh-CN.md)
