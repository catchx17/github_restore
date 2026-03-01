import os
import sys
import json
import argparse
import subprocess
import urllib.request
import urllib.error

GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN")
BACKUP_ROOT = os.environ.get("BACKUP_ROOT") or os.getcwd()
PRIVATE_DEFAULT = (os.environ.get("PRIVATE") == "1")
DRY_RUN_DEFAULT = (os.environ.get("DRY_RUN") == "1")

def parse_bool(s):
    v = str(s).strip()
    if v == "1":
        return True
    if v == "0":
        return False
    raise argparse.ArgumentTypeError("只接受 1 或 0")

def api_request(method, url, token, data=None):
    headers = {
        "Accept": "application/vnd.github+json",
        "Authorization": f"token {token}",
        "User-Agent": "github-restore-tool"
    }
    body = None
    if data is not None:
        body = json.dumps(data).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req) as resp:
            status = resp.getcode()
            payload = resp.read()
            return status, json.loads(payload.decode("utf-8")) if payload else None
    except urllib.error.HTTPError as e:
        payload = e.read()
        try:
            parsed = json.loads(payload.decode("utf-8")) if payload else None
        except Exception:
            parsed = None
        return e.code, parsed
    except urllib.error.URLError:
        return None, None

def get_github_user(token):
    status, data = api_request("GET", "https://api.github.com/user", token)
    if status == 200 and data and "login" in data:
        return data["login"]
    return None

def create_github_repo(repo_name, token, private=False):
    print(f"正在创建仓库：{repo_name}")
    status, data = api_request("POST", "https://api.github.com/user/repos", token, {"name": repo_name, "private": private})
    if status in (200, 201):
        print(f"仓库创建完成：{repo_name}")
        return True
    if status == 422:
        print(f"仓库已存在：{repo_name}")
        return True
    print(f"仓库创建失败：{repo_name}")
    return False

def push_repo(repo_path, owner, repo_name, token, dry_run=False):
    os.chdir(repo_path)
    subprocess.run(f'git config --global --add safe.directory "{repo_path}"', shell=True, capture_output=True)
    push_url = f"https://{owner}:{token}@github.com/{owner}/{repo_name}.git"
    cmd = f'git push --mirror "{push_url}"'
    print(f"开始恢复：{repo_name}")
    if dry_run:
        print(f"跳过推送（dry-run）：{repo_name}\n")
        return True
    result = subprocess.run(cmd, shell=True)
    if result.returncode == 0:
        print(f"恢复成功：{repo_name}\n")
        return True
    print(f"恢复失败：{repo_name}\n")
    return False

def find_all_repositories(backup_root):
    repos = []
    for root, dirs, files in os.walk(backup_root):
        if os.path.basename(root) == "repository" and ".git" in dirs:
            repo_name = os.path.basename(os.path.dirname(root))
            repo_path = root
            repos.append((repo_name, repo_path))
    return repos

def main():
    parser = argparse.ArgumentParser(prog="github-restore", add_help=True)
    parser.add_argument("--backup-root", default=BACKUP_ROOT)
    parser.add_argument("--private", type=parse_bool, default=PRIVATE_DEFAULT)
    parser.add_argument("--dry-run", type=parse_bool, default=DRY_RUN_DEFAULT)
    args = parser.parse_args()

    token = GITHUB_TOKEN
    if not token:
        print("❌ 未检测到环境变量 GITHUB_TOKEN")
        sys.exit(1)

    owner = get_github_user(token)
    if not owner:
        print("❌ 无法获取 GitHub 用户信息")
        sys.exit(1)

    print("=" * 60)
    print("  GitHub 批量恢复工具（适配你的备份目录）")
    print("=" * 60)

    repos = find_all_repositories(args.backup_root)
    if not repos:
        print("❌ 未找到任何仓库，请检查备份路径")
        sys.exit(1)

    print(f"共找到 {len(repos)} 个仓库\n")
    for repo_name, repo_path in repos:
        create_github_repo(repo_name, token, private=args.private)
        push_repo(repo_path, owner, repo_name, token, dry_run=args.dry_run)

    print("=" * 60)
    print("所有仓库恢复完成！")
    print("=" * 60)

if __name__ == "__main__":
    main()
