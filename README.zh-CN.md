# OPlague

<p align="center"><strong>用于检查 Windows 设备、驱动程序和驱动包的工作台。</strong></p>
<p align="center">[English (US)](README.md) · [Українська](README.uk.md) · [简体中文](README.zh-CN.md) · [Русский](README.ru.md)</p>

<p align="center"><img src="docs/uiux/oplague-ecosystem-workbench-preview.svg" alt="OPlague Workbench concept preview" width="100%"></p>

[Project Atlas](https://cdn.jsdelivr.net/gh/Ivan-VHS/OPlague@main/PROJECT_ATLAS.html) · [Machine-readable manifest](project-atlas/atlas.json) · [Atlas builder](tools/project_atlas.py)

## 项目概览

OPlague 是一个以证据为导向的 Windows 工作台，用于检查设备、驱动程序包和相关系统元数据。它将清单、驱动包证据、兼容性审查和范围受限的变更规划整合到同一工作流程中。默认采用只读发现；任何受支持的系统修改都必须具有明确目标和用户批准边界。

## 核心能力

- 检查 Windows 设备和驱动程序包元数据。
- 审查提供的驱动包签名、目录、硬件 ID 和操作系统版本证据。
- 为受支持的设备操作制定范围受限的变更计划。
- 保持 OPL 与 OPLAG 语言/工具界面的职责区分。
- 通过 Reaper 驱动证据 work order 集成，且不修改驱动程序。

## 审查流程

谨慎的审查应记录设备标识符、Windows 版本、驱动包身份、签名和目录证据，以及正在评估的具体问题。必须区分“缺少证据”和“检查失败”：目录或属性不可用，并不等同于签名验证失败。请将检查报告、拟议操作、用户批准和修改后的观察结果分别记录，以便还原整个操作。

1. 收集只读清单并记录目标身份。
2. 检查驱动包、目录、签名、硬件 ID 和操作系统证据。
3. 将兼容性评估视为有限结论，而不是无条件保证。
4. 在执行任何受支持的修改前，展示拟议操作并取得明确批准。
5. 验证最终状态并保留可审计记录。

## 架构与信任边界

工作台将设备发现、驱动包证据、兼容性评估和执行过程分离。证据会注明来源与适用范围；元数据匹配并不等于驱动程序安全或兼容认证。Reaper 集成消费提供的证据并返回分析结果，不接管 Windows Driver Store，也不会绕过 OPlague 原生安全检查。

可信的设备工作流必须在修改主机之前就能够清楚解释。先进行清单检查，再审查证据，显示所选目标和拟执行操作，征求确认，只执行受支持的操作，最后验证结果。操作人员应能在检查完成后直接停止，而不改变机器状态。缺失属性、无法访问的驱动包和不支持的设备类别应作为明确的数据缺口呈现，而不是通过假设补齐。

## 项目检查

~~~sh
make check
~~~

请在受支持的开发环境中运行检查。`make` 目标是项目验证入口，并不意味着所有 Windows 设备操作都能在非 Windows 主机上执行。

## 安全与运行限制

清单功能默认只读。受支持的设备或 Driver Store 修改需要提升权限的 Windows 会话、明确选择目标、用户确认以及修改后的验证。本项目不保证任意驱动包都兼容所有 Windows 版本和设备修订。只有在审查计划并准备恢复途径后，才运行会改变系统的工作流。

成功查询到元数据只是证据的一部分，并不能证明某个驱动包适用于所有设备修订、Windows 版本、固件状态或安全策略。应保留证据的原始来源，并记录采集时间和方法。

## 验证原则

- 区分证据不可用与检查失败。
- 记录 Windows 版本、设备标识符、驱动包版本和工具版本。
- 仅在文档明确要求时，才使用提升权限的会话。
- 将检查、批准、执行和修改后验证区分为独立步骤。

## 参与贡献

保持 pull request 范围明确；必要时提供确切的 Windows 版本、设备类别、可复现输入和测试结果。为解析和策略决策添加回归测试。不要在公开 issue 中附上私有驱动包、硬件序列号、访问令牌或未经脱敏的诊断包。不要把元数据匹配描述为带签名的兼容性认证。

## 文档导航

[文档](docs/) · [架构](docs/ARCHITECTURE.md) · [安全](SECURITY.md) · [Reaper 驱动证据集成](reaper-ops/driver_evidence.rpr) · [集成契约](reaper-ops/README.md) · [发行版本](https://github.com/Ivan-VHS/OPlague/releases) · [许可证](LICENSE) · [许可与协作](LICENSING_AND_COLLABORATION.md)

---

<p align="center"><sub>OPlague · Windows device and driver inspection · Four-language documentation</sub></p>
