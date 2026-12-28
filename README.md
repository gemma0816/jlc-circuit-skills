# JLC Circuit Skills

两个可独立安装的中文 Codex 技能，覆盖嘉立创 EDA 专业版设计和立创元件采购。社区项目，与嘉立创无官方隶属关系。

| 技能 | 适用任务 | 离线脚本 |
| --- | --- | --- |
| [AI 电路设计](ai-circuit-design/SKILL.md) | 供电和接口评估、原理图、PCB、DRC、3D 预览与生产文件交付 | 核对 BOM 和 CPL 位号，检查 Gerber ZIP 完整性 |
| [电路元件采购](circuit-parts-procurement/SKILL.md) | 核对在线配单、贴片库存、替代料、起购量与实际支出 | 合并同一立创编号的需求，保留全部位号 |

## 安装

可向 Codex 发送下面的请求，也可以下载本仓库，将所需技能文件夹复制到 `$CODEX_HOME/skills`（默认 `~/.codex/skills`），在新会话中调用。已有同名技能时请先比较内容。

> 请用 $skill-installer 从 GitHub 仓库 gemma0816/jlc-circuit-skills 安装 ai-circuit-design 和 circuit-parts-procurement 两个目录。

## 用法

**设计示例**

> $ai-circuit-design 检查我的 3S 电池和两路电机驱动板能否配合使用。按满电电压、同时启动和制动回灌评估，列出缺失参数，先不要改工程。

**采购示例**

> $circuit-parts-procurement 按 5 套核对我打开的立创配单与 BOM。合并重复起购，分别列出单板耗用成本和整单支出，只读核对。

## 环境与限制

- 操作工程需要嘉立创 EDA 专业版及可连接的 [lceda-pro CLI](https://prodocs.lceda.cn/cn/api/guide/cli.html)。可选配 [easyeda-eprj3](https://github.com/easyeda/easyeda-eprj3-skill)，本仓库不含该第三方技能。
- 在线核价需要可访问的目标渠道。商城库存和贴片库存分别查询。离线脚本仅使用 Python 3.9+ 标准库，不上传数据。具体输入、命令和适用范围见各目录的 SKILL.md。
- 当前版本未经运行测试。位号一致、压缩包可读和 DRC 通过均不能证明电路性能或生产可行性。生产前须复核实际器件、制造文件及样板测试结果。

[MIT 许可证](LICENSE)
