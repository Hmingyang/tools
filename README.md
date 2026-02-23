# tools

Windows 文件按“年/月”自动归档脚本。

## 使用方法

```bash
python organize_files_by_date.py "D:/你的目录" --time-field modified
```

参数说明：

- `root`：要整理的根目录。
- `--time-field`：
  - `modified`（默认）：按修改时间归档；
  - `created`：按创建时间归档。
- `--dry-run`：只预览，不执行移动。

## 示例

先预览：

```bash
python organize_files_by_date.py "D:/Downloads" --dry-run
```

确认没问题后执行：

```bash
python organize_files_by_date.py "D:/Downloads"
```
