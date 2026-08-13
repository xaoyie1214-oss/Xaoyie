# 数据整理工具

一个只使用 Python 标准库的 CSV/JSON 数据整理脚本，支持：

- 统一字段名（去除首尾空格并转为 `snake_case`）；
- 清理文本中的多余空白；
- 按一个或多个字段去重；
- 按指定字段排序；
- 删除完全空白的记录；
- 在 CSV 和 JSON 格式之间转换。

## 使用方法

需要 Python 3.9 或更高版本：

```bash
python3 organize_data.py input.csv output.json \
  --dedupe-by name phone \
  --sort-by name \
  --drop-empty
```

字段参数需要使用整理后的字段名。例如原字段 `Full Name` 应写为 `full_name`。

JSON 输入的顶层必须是对象数组：

```json
[
  {"name": " 张 三 ", "phone": "13800000000"},
  {"name": "张 三", "phone": "13800000000"}
]
```

运行后会保留第一条重复记录，并在终端显示输入和输出的记录数。

## 测试

```bash
python3 -m unittest -v
```
