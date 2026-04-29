# 🔧 CSV报表合并/拆分工具 (csv_tool)

一个简洁高效的命令行CSV文件合并与拆分工具，基于Python和pandas构建。

## ✨ 功能特性

- **CSV合并** — 将多个CSV文件合并为一个，自动按列名对齐（列不一致时自动补齐）
- **按列值拆分** — 根据指定列的唯一值将CSV拆分为多个文件
- **按行数拆分** — 将大CSV文件按固定行数拆分为多个小文件
- **文件信息查看** — 快速预览CSV文件的结构、数据类型和统计信息
- **灵活配置** — 支持自定义编码、分隔符等参数

## 📦 安装

```bash
# 克隆项目
git clone https://github.com/<your-username>/testCsv.git
cd testCsv

# 安装依赖
pip install -r requirements.txt
```

## 🚀 使用方法

### 1. 合并CSV文件

将多个CSV文件合并为一个，支持列名自动对齐：

```bash
# 合并指定文件
python csv_tool.py merge -i file1.csv file2.csv -o merged.csv

# 使用通配符合并目录下所有CSV
python csv_tool.py merge -i examples/employees_*.csv -o merged_employees.csv
```

**示例输出：**
```
📂 准备合并 2 个文件:
  ✅ examples/employees_01.csv (5 行, 4 列)
  ✅ examples/employees_02.csv (4 行, 5 列)

✅ 合并完成: merged_employees.csv (9 行, 5 列)
   列名: 姓名, 部门, 职位, 薪资, 入职日期
```

### 2. 按列值拆分

根据某列的值将文件拆分为多个小文件：

```bash
# 按"部门"列拆分员工数据
python csv_tool.py split-col -i examples/employees_01.csv -c 部门 -o output/

# 按"地区"列拆分销售数据
python csv_tool.py split-col -i examples/sales_data.csv -c 地区 -o output/
```

### 3. 按行数拆分

将大文件按固定行数拆分：

```bash
# 每5行拆分一个文件
python csv_tool.py split-rows -i examples/sales_data.csv -n 5 -o output/
```

### 4. 查看文件信息

快速了解CSV文件的结构和内容概况：

```bash
python csv_tool.py info -i examples/sales_data.csv
```

**示例输出：**
```
📊 文件信息: examples/sales_data.csv
   行数: 12
   列数: 5
   列名: 日期, 产品, 销售额, 数量, 地区

   各列数据类型:
     日期: object (唯一值: 6, 空值: 0)
     产品: object (唯一值: 3, 空值: 0)
     销售额: int64 (唯一值: 12, 空值: 0)
     数量: int64 (唯一值: 11, 空值: 0)
     地区: object (唯一值: 3, 空值: 0)

   前5行预览:
         日期   产品  销售额  数量  地区
   2024-01-01  产品A   5000   50  华北
   2024-01-01  产品B   8000   30  华东
   ...
```

## ⚙️ 通用参数

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--encoding` | 文件编码 | `utf-8` |
| `--sep` | CSV分隔符 | `,` |

**示例：处理GBK编码、Tab分隔的文件**

```bash
python csv_tool.py merge -i data/*.csv -o out.csv --encoding gbk --sep "\t"
```

## 📁 项目结构

```
testCsv/
├── csv_tool.py          # 主工具脚本
├── requirements.txt     # Python依赖
├── README.md            # 本说明文件
└── examples/            # 示例数据
    ├── employees_01.csv # 员工数据 (4列)
    ├── employees_02.csv # 员工数据 (5列，多一列入职日期)
    └── sales_data.csv   # 销售数据 (12行)
```

## 📋 依赖

- Python 3.8+
- pandas >= 1.5.0

## 📄 License

MIT License
