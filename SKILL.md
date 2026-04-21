---
name: epeditor
description: EnergyPlus 批量调参、模拟与结果读取工具。支持参数搜索、批量编辑、并行模拟和结果分析。
---

# Epeditor Skill

本技能提供了 `epeditor` 库的完整环境和使用指南。`epeditor` 是一个基于 `eppy` 和 `db_eplusout_reader` 的 Python 库，专门用于 EnergyPlus 的批量调参、并行模拟和结果读取。

## 核心能力

1. **参数搜索**：通过关键词快速定位 IDF 中的 Class、Object 或 Field。
2. **生成参数表**：定义参数修改规则（如 linspace, uniform），生成并导出参数组合（CSV）。
3. **批量编辑 IDF**：读取参数表，批量生成修改后的 IDF 文件。
4. **自动运行模拟**：对生成的 IDF 文件进行本地并行模拟。
5. **读取模拟结果**：从模拟结果中提取指定的变量，进行统计分析并导出。

## 环境准备

### 1. 安装 Python 依赖
运行以下命令安装 `eppy` 等必要依赖，并将内嵌的 `epeditor` 源码注册到 Python 路径：
```bash
sudo python3 /home/ubuntu/skills/epeditor/scripts/install.py
```

### 2. 安装 EnergyPlus 引擎
本技能不包含 EnergyPlus 引擎。在 Linux 环境下，请按以下步骤安装（以 V8.9 为例）：
```bash
# 下载安装包
wget https://github.com/NREL/EnergyPlus/releases/download/v8.9.0/EnergyPlus-8.9.0-40101eaafd-Linux-x86_64.sh -O ep89.sh
chmod +x ep89.sh
# 安装到 /usr/local 并创建软链接
sudo ./ep89.sh --prefix=/usr/local --exclude-subdir
# 验证安装
energyplus --version
```
*注意：`epeditor` 已针对 Linux 环境进行了优化，会自动从 PATH 中寻找 `energyplus` 可执行文件。*

## 关键工作流

### 1. 搜索参数
如果你不确定某个参数的确切名称，可以使用搜索脚本：
```bash
python3 /home/ubuntu/skills/epeditor/scripts/search_parameters.py baseline.idf "People"
```

### 2. 敏感性分析示例
以下是一个完整的敏感性分析脚本逻辑：
```python
import epeditor as ed
import numpy as np

# 1. 加载模型
model = ed.IDFModel('baseline.idf')

# 2. 定义参数修改 (例如人员密度)
# 使用 eval 定位：'Class>Name>Field'
editor = ed.IDFEditor.eval(model, 'People>Zone1>Number of People')
# 设定 5 个 case: [原值的 90%, 95%, 100%, 105%, 110%]
original_val = editor.obj[editor.field]
editor.apply_generator(ed.generator.enumerate, [[original_val * r for r in [0.9, 0.95, 1.0, 1.05, 1.1]]])

# 3. 批量生成并模拟
geditor = ed.IDFGroupEditor.group([editor])
model.write(geditor, 'sim_results')
model.simulation(epw='weather.epw', process_count=4)

# 4. 读取结果 (例如 Annual Sensible Cooling Load)
# 注意：变量名需与 SQL 中一致，例如 "DistrictCooling:Facility" (无空格)
var = ed.Variable('', "DistrictCooling:Facility", "J") 
# 建议使用 Monthly 频率并手动求和，以兼容未输出 Annual 结果的情况
result = model.group_result(var, calculator=np.sum, frequency=ed.utils.Monthly)
# 导出结果
result.to_csv('sensitivity_report.csv')
```

## 注意事项
- **跨平台**：内嵌源码已修复 Windows 专属依赖（`win32process`）和路径硬编码（`C:\\`）问题。
- **IDD 支持**：内嵌支持 V8.9 和 V22.2。若需其他版本，请将对应 IDD 放入 `setup/epeditor/idd/` 目录。
