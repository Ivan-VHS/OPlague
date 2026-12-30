# OPlague

<p align="center"><strong>WINDOWS 设备情报 / 驱动证据</strong></p>
<p align="center">[English (US)](README.md) · [Українська](README.uk.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md)</p>
<p align="center"><sub>SOVEREIGN EDITION 2027</sub></p>

## 1. 🜏 本体契约

OPlague 是受控的 Windows 设备操作界面：在考虑受支持的系统修改之前，先把主机状态和驱动包证据整理为可审查的决策。

## 2. ⚔️ 主权宣言

文档化流程在 Windows 本机运行。只读清单不需要云账户。Windows API、驱动、提升权限和驱动包来源仍依赖主机；主权意味着明确授权，不是零依赖宣言。

## 3. 🩸 血契规范

- 默认采用只读设备清单。
- 缺失证据绝不静默变成失败结论或批准。
- 每项受支持修改都必须指定目标并经过明确批准。
- 修改后验证实际状态。
- 元数据匹配不等于驱动兼容认证。

## 4. 🔮 Ω 阶段路线图

当前：设备/驱动包清单和证据审查。下一阶段：更严格的来源追踪、受限变更计划和操作后审计。Ω：建立从发现、批准、受支持操作到恢复的可验证生命周期记录，不绕过 Windows 策略或 Driver Store。

## 5. ⚙️ 自举链

Windows 主机和已安装系统接口。`make check` 验证项目；它不会模拟所有设备操作，也不会自行安装驱动。

~~~sh
make check
~~~

## 6. 🛡️ 威胁模型矩阵

| 驱动包伪造 | 记录包身份、目录/签名证据、hardware IDs 和 Windows 版本。 | 不宣称对任意包提供全面认证。 |
| 权限滥用 / 静默修改 | 默认只读；修改前明确目标并取得批准。 | 提升权限执行仍属于 Windows 安全边界。 |
| 设备状态过期 | 操作后重新查询并验证状态；保留操作证据。 | 不可用属性必须保持未知。 |

## 7. 📐 一致性向量

一致性路径包括 `make check`，以及在 Windows 主机上审查清单、证据来源、审批流程和操作后状态。项目检查通过不代表支持所有设备类别。

~~~sh
make check
~~~

这些命令定义验证路径，并非通用通过率承诺。请针对精确 commit 查看 CI。

## 8. 🗣️ 错误方言

同时保留设备 ID、包身份、属性来源、Windows 版本、操作和 OS error。若实现未公开 OPL/OPLAG 数字错误注册表，不要编造代码。区分元数据不可用、验证失败、策略拒绝和执行失败。

保留子系统、操作、输入上下文、原生错误详情和可执行恢复建议。仅在项目实际定义时使用稳定代码；不虚构错误注册表。

## 9. 🧬 ABI / 类型代数

设备清单和驱动证据采用结构化记录。Reaper work order 接口为 `reaper-ops/driver_evidence.rpr`。包身份、hardware IDs、操作系统版本、签名/目录证据和操作结果是独立字段，不是单一兼容布尔值。

## 10. ⏳ 时间锚点

- **Anchor date:** 2026-12-28
- **Baseline commit:** `80773c27e3ad96618e04041a57f23f4df589ce57`
- **Git tree object:** `3d252ba80c8a6823948266f9335921106c02adb9`
- **Digest semantics:** native Git object ID, not SHA-3 or a release signature.

Commit 和 tree ID 标识本次 README 改版的精确基线快照。它们是原生 Git 对象 ID，不是虚构的 SHA-3 摘要，也不代表已签名发行版。

## 11. 🎭 美学原型

Dark Architect / Device Console：硬朗的 Windows 诊断、表格化证据、克制的危险强调，以及明确的只读/特权状态。没有虚假的认证徽章。

## 12. 🔄 生态共生

OPlague 向 Reaper 传递驱动证据 work order 进行分析。OPlague 负责其支持范围内的 Windows 设备操作；Reaper 不会静默安装或替换驱动。

## 13. 🪦 反模式墓园

不允许静默安装驱动。不盲目替换 Driver Store。不自动提升权限。不提供通用兼容徽章。不把证据缺失视为签名失败。不通过只读审计路径修改驱动。

## 14. 📜 许可证即契约

Apache License 2.0。保留 LICENSE 和第三方声明。再分发和专利条款以实际 Apache-2.0 文本为准；README 不增加限制。

## 15. ✍️ 作者签名

仓库所有者 / 维护者标识：`Ivan-VHS`。本文不声明个人 GPG 指纹。请通过 GitHub 元数据核验 commit 签名。

**Maintainer seal:** Ivan-VHS · OPlague · Sovereign Edition 2027

---

<p align="center"><sub>Cold clarity. Explicit boundaries. Verifiable claims.</sub></p>
