# CSV转Markdown表格

将带表头的CSV文件转换为GitHub可显示的Markdown表格，方便把实验结果放进课程报告或README。

## 环境与依赖

- Python 3.12及以上，使用[uv](https://docs.astral.sh/uv/)管理项目。
- tabulate：生成Markdown表格，是本项目的核心第三方依赖。
- Typer：解析命令行参数。
- pyproject.toml声明依赖，uv.lock记录解析出的版本。

在本目录打开PowerShell或终端，安装锁定的依赖：

```sh
uv sync --locked
```

如果uv不在PATH中，本机也可以使用：

```powershell
& 'E:\专拓\ossdt-26-work\.tools\uv.exe' sync --locked
```

## 运行

直接查看转换结果：

```sh
uv run --locked csv2md examples/experiments.csv
```

生成新的Markdown文件：

```sh
uv run --locked csv2md examples/experiments.csv -o result.md
```

输出路径存在时拒绝覆盖，避免误改原文件；再次运行时请换一个输出文件名。
examples/experiments.csv是手写示例数据，其中“通过”“待复查”等值仅用于演示，不是实际实验结论。
examples/experiments.md保存该示例的转换结果，可直接打开检查。

## 输入与转换规则

- 输入为逗号分隔的UTF-8 CSV，也支持带BOM的UTF-8文件；第一条非空记录为表头。
- 表头名称不能为空，数据记录列数须与表头一致；完全空白的行忽略。
- 保留空单元格，以及001、1.00等文本形式，不将编号自动转换成数字。
- 单元格两端空白会去除。单元格中的逗号、双引号及换行按CSV引号规则读取。
- 竖线转换为HTML实体，引用字段中的换行转换为br标签；HTML及常见Markdown特殊字符转义后输出。
- 不修改输入；不覆盖已有输出。文件不存在、编码不合法、CSV格式错误等情况返回退出码2。
- 成功返回退出码0。读取和转换在本地完成，面向可完整读入内存的小型CSV。

## 检查代码

```sh
uv run --locked pytest
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked basedpyright
```

测试覆盖中文、UTF-8 BOM、前导零、空值、带逗号和换行的字段、竖线转义、表头和列数检查、错误输入以及防止覆盖文件。

## 课程对应

本项目用于HW3“uv与第三方软件包”，个人标识440967，与个人课程项目trace-diff分开。
当前课程大纲要求独立创建小项目、使用uv、调用至少一个第三方包并提供运行说明及仓库链接。
本目录为本地待检查版本；远程仓库链接待确认后建立并补充。

## 参考与许可

- [tabulate官方说明](https://pypi.org/project/tabulate/)：github表格格式和disable_numparse选项。
- [Typer官方文档](https://typer.tiangolo.com/)：命令行参数与测试。
- [Python csv文档](https://docs.python.org/3/library/csv.html)：CSV读取与引号规则。
- [课程大纲](https://github.com/USTB-SE-Course/OSSDT-26/blob/main/Syllabus.md)。

本项目代码采用MIT许可证，见LICENSE。第三方依赖由uv安装，各自保留原许可证。
