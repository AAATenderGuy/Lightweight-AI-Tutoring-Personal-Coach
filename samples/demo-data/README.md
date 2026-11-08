# 演示数据（已脱敏）

给「clone 下来就想看到有班级、有作业、有成绩的界面」的人用。主仓库的 `data/` 已经不入版本库，
这是从一份真实使用过的数据集里整理出来的可公开副本。

## 里面有什么

| 内容 | 数量 |
| --- | --- |
| 班级 | 4（生物 ×2、数学 ×2） |
| 学生 | 3 |
| 作业 | 4（随堂测验 ×3、课后作业 ×1） |
| 测验 | 7 套，每套 4 题 |
| 资料 | 1 份（含分块，可直接检索） |
| 课堂 | 2 个 |

## 账号

| 角色 | 账号 | 密码 |
| --- | --- | --- |
| 教师 | `demo` | `demo1234` |
| 学生 | 学号 `2024001` / `2024002` / `2024003` | `demo1234` |

> 学生登录时如果提示需要邀请码，用班级列表里的 6 位邀请码（如 `5XNTA4`）。
>
> 公网部署时教师密码可能被改过：默认保持 `demo1234`，若设了 `EDU_DEMO_PASSWORD` 或 `EDU_RANDOMIZE_DEMO=1`，
> 实际密码在服务器的 `deploy/credentials.txt`（slim 为 `.demo-credentials`）。
> 提交材料里的账号密码必须与之一致，详见 [部署文档 4.5](../../docs/DEPLOYMENT.md#45-演示账号与公网部署)。

## 怎么用

首次启动前，把数据铺到 `data/`：

```bash
cp -r samples/demo-data/* data/
python -m server.main
```

或者不污染 `data/`，直接把数据目录指过来：

```bash
EDU_DATA_DIR=$(pwd)/samples/demo-data python -m server.main
```

服务启动时会把 JSON 自动导入 `data/edu.sqlite3`（设 `EDU_AUTO_IMPORT=0` 可关闭）。
想重来一遍：停服务、删 `data/edu.sqlite3`、重新拷贝即可。

## 已经做过的脱敏

- 删掉 `settings.json`（含模型 Key）、`secret.key`（令牌签名密钥）、`sessions.json`（教师会话）
- 学生姓名与学号替换为示例值，密码统一重置为 `demo1234`
- 班级名里的 `123`、作业主题里的「不知道」等测试残留改成正常措辞
- 所有班级 / 作业的 `teacher_id` 归一到一个 `demo` 账号，登录后能看到全部班级

原来那两个教师账号的密码哈希、以及真实学生的姓名学号，都不在这个目录里。
