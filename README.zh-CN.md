# OPlague：设备与驱动管理工作台

![OPlague — Ivan-VHS portfolio hero](docs/uiux/hero.svg)

**IVAN-VHS / IMPERIAL NOIR & GLASS.** 作品集采用统一的视觉外壳；每个产品自身的用途、技术边界、成熟度与身份仍是首要准则。

**本地检查。保留来源。限制每一个解析器。让检查流程与设备变更保持分离。**

OPlague 是一个本地设备与驱动证据工作台。它以只读方式收集设备信息，在明确的资源限制内检查用户选定的驱动包和配置文件，并生成保留来源及不确定性的报告。

它是检查与证据收集工具，不是驱动安装器、维修工具、绝对兼容性判定器或终端防护产品。

[功能矩阵](docs/FEATURES.md) · [UDRV 格式](docs/UDRV_FORMAT_V1.md) · [OPL 语言](docs/OPL_LANGUAGE_V1.md) · [架构](docs/ARCHITECTURE.md) · [安全策略](SECURITY.md) · [文档索引](docs/README.md)

## 核心流程

1. **选择输入。** 明确指定要检查的本地设备来源、软件包或文件。
2. **在边界内检查。** 解析器限制路径、归档条目数、解压后大小和输入长度。
3. **规范化并比较。** 硬件标识符的精确匹配只能形成待复核候选，不代表兼容性证明。
4. **保留来源。** 报告记录来源、观测顺序、内容指纹和明确的未知值。
5. **行动前先复核。** OPlague 不会把检查结果转化为驱动安装或设备配置操作。

## 功能与成熟度

| 领域 | 当前状态 | 范围 |
|---|---|---|
| 只读设备清单、有界软件包检查、报告、候选图和遥测快照 | **DONE** | 仅检查与证据收集；实时 Plug-and-Play 清单仅支持 Windows |
| OPL v1 工作流语言 | **PARTIAL** | Lexer、parser、typed IR、PE 符号静态检查及有界只读主机运行时 |
| 可选原生诊断集成 | **PARTIAL** | 选择启用的集成组件；并非完整应用栈迁移 |
| OPQ 声明式检查计划语言 | **PROPOSAL** | 仅有设计提案，尚未实现 |

离线软件包和报告工作流面向 Windows、Linux 和 macOS。平台相关的实时设备清单与可移植文件检查明确分离。详细成熟度以[功能矩阵](docs/FEATURES.md)和[开发状态](docs/FEATURES.md)为准。

## 安全与信任模型

- **不执行驱动。** OPlague 不加载、安装、更新或执行驱动包和 DLL。
- **不修改设备。** 清单与检查不会更改设备配置、固件或驱动状态。
- **有界解析。** 在执行高成本处理前限制归档遍历、路径、文件大小和输入数量。
- **候选不等于结论。** 硬件 ID 匹配不是兼容性或安全认证。
- **明确来源。** Digest 用于识别内容，并不验证发布者身份。哈希链 case file 可显露篡改，但不是数字签名。
- **未知值保持未知。** 不可用的遥测不会被虚构值或猜测值替代。
- **默认本地运行。** 可选集成需要明确配置；检查流程不会暗中上传本地清单。

## 开始使用与验证

根据[功能矩阵](docs/FEATURES.md)和[架构](docs/ARCHITECTURE.md)选择当前平台支持的工作流。运行当前离线单元测试与解析器测试：

```sh
python -m unittest discover -s tests -v
```

修改解析器、模式、匹配或遥测之前请阅读 [CONTRIBUTING.md](CONTRIBUTING.md)。漏洞报告请遵循 [SECURITY.md](SECURITY.md)。

## OPlague 检查工作台界面

下图是仓库中保存的工作台界面截图。SVG 是补充界面预览，不替代实际应用截图。

![OPlague 工作台 UI 截图](assets/screenshots/oplague-workbench.png)

![OPlague 工作台界面预览](assets/oplague-workbench-preview.svg)

## 文档导航

| 主题 | 规范入口 |
|---|---|
| 已交付功能与成熟度 | [功能矩阵](docs/FEATURES.md) · [开发状态](docs/FEATURES.md) |
| 系统边界与模块职责 | [架构](docs/ARCHITECTURE.md) |
| 驱动包交换格式 | [UDRV v1](docs/UDRV_FORMAT_V1.md) |
| OPL 语法与语义 | [OPL v1 语言规范](docs/OPL_LANGUAGE_V1.md) |
| 数学与证据契约 | [数学索引](math/README.md) |
| 已记录的工程决策 | [ADR](docs/adr/README.md) |

OPlague 采用 [Apache-2.0 License](LICENSE)。分发依赖项时必须保留第三方声明和署名。

**先有证据，再做行动。候选不是结论。**
