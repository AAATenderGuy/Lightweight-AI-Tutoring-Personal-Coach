#!/usr/bin/env python3
"""把 demo 教师账号的密码重置为指定值，不需要知道旧密码。

用在「部署脚本已经把 demo 密码改成随机值、凭据文件又找不到」的场景，
例如比赛提交前发现评委登不进教师端、看不到「可审计判分」。

用法（在项目根目录执行）：

    python scripts/reset_demo_password.py                        # 重置为 demo1234
    python scripts/reset_demo_password.py --password MyPass123   # 重置为指定值
    python scripts/reset_demo_password.py --check                # 只确认账号存在

必须使用与运行中服务**完全相同**的环境变量
（EDU_DATA_DIR / EDU_STORE / EDU_DB_PATH），否则改到的是另一份数据。
脚本会打印实际使用的数据目录与后端，执行前请核对。

Docker 部署：

    docker compose exec edu python scripts/reset_demo_password.py --password demo1234

systemd / 裸机部署（服务以 edu 用户运行，务必切到同一用户）：

    sudo -u edu env EDU_DATA_DIR=/opt/edu/data \
      python scripts/reset_demo_password.py --password demo1234

改完不需要重启（登录每次都读库）；若未生效再重启一次服务。
"""
from __future__ import annotations

import argparse
import secrets
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from server import store  # noqa: E402
from server.services import auth  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="重置 demo 教师账号密码")
    parser.add_argument(
        "--password",
        default="demo1234",
        help="新密码，6–72 位，只允许字母、数字与 . _ @ -（默认 demo1234）",
    )
    parser.add_argument("--check", action="store_true", help="只检查账号，不修改")
    args = parser.parse_args()

    password = args.password
    if len(password) < 6 or len(password) > 72:
        print("密码需 6–72 位。", file=sys.stderr)
        return 2
    if any(ch not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_.@-" for ch in password):
        print("密码只能含字母、数字与 . _ @ -，避免破坏部署脚本里拼的 JSON。", file=sys.stderr)
        return 2

    teacher = auth.find_by_username(auth.DEMO_USERNAME)
    if teacher is None:
        print("没有找到 demo 账号：请先启动一次服务，让它自动创建演示账号。", file=sys.stderr)
        return 1

    print(f"数据后端：{getattr(store, '_BACKEND', 'unknown')}")
    print(f"数据目录：{getattr(store, 'DATA_DIR', 'unknown')}")
    print(f"找到账号：demo（id={teacher.get('id')}）")

    if args.check:
        print("仅检查，未修改。")
        return 0

    salt = secrets.token_hex(16)
    teacher["salt"] = salt
    teacher["password_hash"] = auth._hash(password, salt)
    store.save_item("teachers", teacher)

    try:
        auth.login(auth.DEMO_USERNAME, password)
    except ValueError as exc:
        print(f"重置后登录校验失败：{exc}", file=sys.stderr)
        return 1

    print(f"已重置：teacher=demo / password={password}")
    print("提交表格里的教师密码请同步改成这个值；学生账号不受影响。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
