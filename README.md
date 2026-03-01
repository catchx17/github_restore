# GitHub 批量恢复工具（适配 python-github-backup）

本脚本用于将 [python-github-backup](https://github.com/josegonzalez/python-github-backup) 生成的本地备份仓库，批量在 GitHub 上创建并以镜像方式推送。跨平台（Windows/Linux/macOS）可用，依赖 Python 标准库，无需额外安装工具。

## 特性
- 自动从令牌获取用户名，无需手动配置
- 批量创建仓库并 `git push --mirror` 推送
- `--dry-run` 预演模式，不实际推送，便于安全检查
- 支持环境变量与命令行参数双配置

## 备份目录要求（与 python-github-backup 输出兼容）
使用 python-github-backup 进行备份后，脚本会遍历备份根目录并识别如下路径模式：
```
<repo-name>/repository/.git
```
其中 `<repo-name>` 将作为在 GitHub 上创建的仓库名。

## 使用流程
1. 进行备份（使用 python-github-backup）
   - 安装：`pip install github-backup` 或 `pip install git+https://github.com/josegonzalez/python-github-backup.git#egg=github-backup`
   - 示例（备份指定用户的所有仓库克隆到输出目录）：
     ```
     github-backup -t <TOKEN> -o D:\backup --repositories
     ```
   - 说明：python-github-backup 需要 Python 3.10+ 与 Git 1.9+，可根据需要添加更多选项（如 wikis、issues 等）。

2. 执行恢复（使用本脚本）
   - 确保已安装 Python 3.10+ 并配置了 Git。

## 安装与运行
确保已安装 Python 3.10+ 且配置了 Git。

### 设置环境变量（PowerShell）
```powershell
$env:GITHUB_TOKEN="你的GitHub PAT"
$env:BACKUP_ROOT="D:\\path\\to\\backup"
$env:PRIVATE="0"       # 仅接受：1/0，1=私有，0=公开
$env:DRY_RUN="0"       # 仅接受：1/0，1=预演，0=执行
```

### 运行脚本
```powershell
python main.py --backup-root "D:\\path\\to\\backup"
```

可选参数：
- `--private` 是否创建私有仓库（仅接受：1/0，1=私有，0=公开）
- `--dry-run` 预演模式（仅接受：1/0，1=预演，0=执行）

示例：
```powershell
# 预演，不推送
python main.py --backup-root "D:\\backup" --dry-run 1

# 创建私有仓库并推送
python main.py --backup-root "D:\\backup" --private 1
```

## 安全与注意事项
- 脚本不在代码中保存令牌，请始终通过环境变量传入。
- 批量操作可能触发速率限制，建议分批或加入等待。
