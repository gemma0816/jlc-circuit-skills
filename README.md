# JLC Circuit Skills

Codex 的 AI 电路设计与元器件采购工具集，支持嘉立创 EDA 专业版原理图设计、PCB 布局布线、DRC 检查、3D 预览、BOM 智能配单及采购成本优化。

| 想做什么 | 使用哪个技能 | 需要提供什么 |
| --- | --- | --- |
| 评估电路、绘制原理图、布局布线、查看 3D 或导出生产文件 | [AI 电路设计](ai-circuit-design/SKILL.md) | 需求或已有工程、输入输出、尺寸和工艺约束 |
| 核对选料、排查缺料、合并重复采购、估算整单支出 | [电路元件采购](circuit-parts-procurement/SKILL.md) | BOM、套数、采购渠道，按需提供配单页面或报价单 |

可以只安装其中一个，也可以用设计技能导出的 BOM 继续配单。

## 安装

**让 Codex 安装**　复制下面这句话发送给 Codex。只需要一个技能时，保留对应目录名即可。

```text
请用 $skill-installer 从 GitHub 仓库 gemma0816/jlc-circuit-skills 安装 ai-circuit-design 和 circuit-parts-procurement 两个目录。
```

**手动安装**　[下载源码 ZIP](https://github.com/gemma0816/jlc-circuit-skills/archive/refs/heads/main.zip) 并解压。将所需技能目录直接复制到 `$CODEX_HOME/skills`，保留其中的 `SKILL.md`、`agents` 和 `scripts`。未配置 `CODEX_HOME` 时，Windows 默认目录为 `%USERPROFILE%\.codex\skills`，macOS 和 Linux 为 `~/.codex/skills`。

重新启动 Codex，在新会话中输入 `$ai-circuit-design` 或 `$circuit-parts-procurement` 调用。若找不到技能，检查目录是否多套了一层仓库名。

## 在 Codex 中使用

把下面示例中的文件名和规格换成自己的。可以附上工程、数据手册或报价文件，也可以给出本地绝对路径。

### 1. 评估接口和供电

```text
$ai-circuit-design 我用 3S 锂电池带两台编码电机。请根据所附驱动板资料，
核对满电电压、同时启动电流和刹车回灌，列出逐针接线表与待确认参数。只评估，不改工程。
```

### 2. 设计或修改 PCB

操作工程前，启动嘉立创 EDA 专业版，按[官方 CLI 指南](https://prodocs.lceda.cn/cn/api/guide/cli.html)配置命令行，运行 `lceda-pro doctor` 确认端点连接。需要编辑 .eprj3 几何数据时可另装 [easyeda-eprj3](https://github.com/easyeda/easyeda-eprj3-skill)。

```text
$ai-circuit-design 以 robot.eprj3 为基础另存新版本，含插座外伸控制在 100 × 100 mm 内。
按附件中的负载表设计，优先选嘉立创贴片库有货的经济型元件，实装件都要有立创编号。
完成原理图、PCB 和铺铜，分别报告 ERC、DRC、未布线和模型干涉情况。
导出 Gerber、BOM、CPL，保留 3D 预览，列出工程与导出路径，不下单。
```

### 3. 核对在线配单

```text
$circuit-parts-procurement 对照 BOM.csv 和我打开的立创商城配单，按 5 套核对。
列出错料、缺料、重复起购和可合并位号，比较单板耗用、整单实付与合并后估价。
保留原配单，不改数量、不加购。
```

### 4. 比较自行采购与代贴

```text
$circuit-parts-procurement 用同一版 BOM.csv 和 CPL.csv，分别查询商城与嘉立创贴片库。
按 10 套列出库存、查询日期、交期和价格来源。单列插件、损耗及加工费用。
缺料时给出替代候选和需要复核的参数，不直接换料。
```

在线查询需要对应渠道的访问权限。商城现货和贴片库存分别核对。没有实时访问条件时，可提供带日期的报价单进行离线核对。

## 直接使用 Python 脚本

无需启动 EDA 或 Codex。使用 Python 3.9 及以上版本，仅依赖标准库。以下命令在解压后的仓库根目录执行，文件路径含空格时加引号。Windows 可将 `python` 换为 `py -3`。

### 核对生产文件

```sh
python ai-circuit-design/scripts/check_exports.py BOM.csv CPL.csv Gerber.zip
```

- BOM 需要 `Designator` 和 `Quantity` 列，CPL 需要 `Designator` 列，每行一个位号。
- 输出压缩包成员、两表位号数及差集。`BOM only` 表示仅物料表有的位号，`CPL only` 表示仅坐标表有的位号。先核对手插件、不装件和定位点的导出范围。
- 正常结束且位号一致时退出码为 0。位号不一致、输入格式错误或压缩包损坏时返回非零。脚本不会核验铜层几何、坐标方向或电气性能。

### 合并同料号的采购需求

```sh
python circuit-parts-procurement/scripts/group_bom.py BOM.csv purchase.csv --boards 5
```

- BOM 还需 `Supplier Part`（立创 C 编号）、`Manufacturer Part` 和 `Footprint`。可选列 `Manufacturer` 也参与一致性检查。先排除不装件。套数默认为 1，须为正整数。
- 输出新的 UTF-8 CSV，包含立创编号、厂商、厂商型号、封装、全部位号、单板数量、套数和毛需求。文件已存在时请换一个输出名，脚本不会覆盖。
- 例如，同一料号分别用于 R1、R4 和 R7，每套用 3 颗，5 套的毛需求为 15 颗。若已有 5 颗可用库存、无额外损耗，净需求为 10 颗。若商家要求 100 颗起购，则实际需买 100 颗。脚本只算到毛需求，库存、价格和起购规则由采购技能另行核对。

### 输入格式与常见问题

两条命令均支持 UTF-8 或带字节序标记的 UTF-16 文本，列分隔符为逗号或制表符。使用英文列名，保留大小写。以下为示意格式。

```csv
Designator,Quantity,Supplier Part,Manufacturer Part,Footprint
"R1,R4,R7",3,C17902,1206W4F1002T5E,1206
```

| 提示 | 处理方式 |
| --- | --- |
| `missing columns` | 检查表头和分隔符。Excel 工作簿须先另存为 CSV |
| `Check quantity` | 将位号范围展开，核对每行数量与实际位号个数 |
| `Invalid or repeated designator` | 检查重复位号或特殊字符。相同料号可以分行，同一位号只能出现一次 |
| `Conflicting specifications` | 对照数据手册核实同一编号对应的厂商、型号和封装，避免误合并 |

工程交付前还需复核制造规则、器件极性、载流能力和实际工况。社区项目，与嘉立创无官方隶属关系。

[MIT 许可证](LICENSE)
