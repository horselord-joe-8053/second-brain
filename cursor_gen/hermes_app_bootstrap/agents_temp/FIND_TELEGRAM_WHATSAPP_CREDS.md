<h1 id="doc-title" style="color:#0d47a1;font-size:1.5em;font-weight:700;border-bottom:2px solid #90caf9;padding-bottom:0.25em;margin-top:0">查找 Telegram / WhatsApp 凭证（给另一台已能收发消息的机器上的 Agent）</h1>

把本文件整份当作任务提示词执行。你所在的机器已经能跑通 Telegram 和 WhatsApp，因此这些凭证一定存在于你的环境里。目标机（James 的 kstock 笔记本）目前没有这些真实值。本文件不含任何真实密钥。

## Document outline

1. [任务](#task) — 你要完成的三件事。
2. [硬性规则](#rules) — 禁止打印密钥、禁止提交 git。
3. [要找的变量与文件](#keys) — 环境变量名和常见路径。
4. [搜索步骤](#search) — 按顺序检查。
5. [判定：真实值还是占位符](#judge) — 怎么分类。
6. [回传报告格式](#report) — 必须列出的字段。
7. [找到真实值之后](#handoff) — 复制到目标位置，或安全交还。
8. [目标机期望的落点](#targets) — kstock 笔记本上的路径。

---

<h2 id="task" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">1. 任务</h2>

1. **定位** 你这台机器上的 `TELEGRAM_BOT_TOKEN`、`TELEGRAM_ALLOWED_USERS`，以及 WhatsApp 配对 / QR / 会话相关凭证实际存放位置。检查 Hermes profile 的 env、任何 `.env`、配置目录，以及 second-brain 仓库树。
2. **报告** 每一个相关文件的**完整绝对路径**，以及该文件里的值是**真实值**还是**占位符**。不要朗读、打印、粘贴任何密钥内容。
3. **若找到真实值**：优先把它们写入目标机期望的共享位置；若你无法写到目标机磁盘，就用安全方式交还给 James，由他在目标机上写入。

---

<h2 id="rules" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">2. 硬性规则</h2>

- 报告里只允许出现：路径、变量名、`真实值` / `占位符` / `缺失`、文件是否存在。
- **禁止**把 token、用户 id 列表、电话号码、QR 内容、session 文件内容写进聊天、日志、markdown、git、issue。
- **禁止** `git add` / `git commit` 任何填好的 `.env` 或 WhatsApp session。
- **禁止**把 `~/.hermes/whatsapp/` 下的 session 目录复制到另一台机器或 AWS。WhatsApp 在新主机上应重新配对（`hermes whatsapp` 扫码）。你要报告 session **在哪**，不要搬运 session 文件。
- 同一个 `TELEGRAM_BOT_TOKEN` 同一时刻只能被一个 gateway 轮询。若要把 token 交给目标机，先确认 James 是否要做 cutover；未确认前不要停你这边的 gateway。
- 本任务是 James 本人授权：在**你自己的机器**上查找**他自己的**通道凭证，供他的另一台机器使用。

---

<h2 id="keys" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">3. 要找的变量与文件</h2>

<h3 id="env-keys" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">3.1 环境变量名</h3>

Telegram：

- `TELEGRAM_BOT_TOKEN`
- `TELEGRAM_ALLOWED_USERS`
- `TELEGRAM_HOME_CHANNEL`（可选）
- `TELEGRAM_HOME_CHANNEL_THREAD_ID`（可选）

WhatsApp：

- `WHATSAPP_ENABLED`
- `WHATSAPP_MODE`（常见值 `bot` 或 `self-chat`）
- `WHATSAPP_ALLOWED_USERS`
- `WHATSAPP_HOME_CHANNEL`
- `WHATSAPP_HOME_USER_ID`（可选）
- `WHATSAPP_HOME_CHANNEL_THREAD_ID`（可选）

WhatsApp 配对本身通常**不**以 env 里的 token 形式存在，而是本机会话目录。一并查找。

<h3 id="usual-paths" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">3.2 常见路径（按你机器上的实际 home / 仓库根替换）</h3>

Hermes：

- `~/.hermes/.env`
- `~/.hermes/config.yaml`
- `~/.hermes/profiles/*/.env`
- `~/.hermes/profiles/*/profile.yaml`
- `~/.hermes/profiles/*/config.yaml`
- `~/.hermes/whatsapp/`（含 `bridge.log`、session 子目录）
- `~/.hermes/profiles/*/whatsapp/`（若 profile 自带会话）

second-brain 仓库（仓库根可能叫 `second-brain` 或 `second_brain`）：

- `<repo>/.env`
- `<repo>/.env.local`
- `<repo>/.env.example`
- `<repo>/config/brain-stack.yaml`（gitignored，可能含 `secrets:`）
- `<repo>/config/brain-stack.example.yaml`
- `<repo>/cursor_gen/hermes_app_bootstrap/templates/env.example`
- `<repo>/harness/adapters/hermes/platforms.example.yaml`
- `<repo>/docs_manual_gen/SECOND_BRAIN_RUNBOOK.md`（§6：Telegram / WhatsApp 应在 `~/.hermes/.env`，由仓库 `.env` 同步）

也检查：当前 shell 的 `env` / `printenv` 是否已导出上述变量（只报告变量名是否已设置，不要打印值）；以及 `~/.zshrc`、`~/.bashrc`、`~/.zprofile` 里是否有 `export TELEGRAM_` / `export WHATSAPP_`（只报告文件路径和变量名）。

---

<h2 id="search" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">4. 搜索步骤</h2>

按顺序做。每一步只记录路径和“有没有非空赋值”，不要把文件内容贴出来。

1. 确认 Hermes 是否在跑：`hermes gateway status` 或查看进程。记下当前 profile 名。
2. 列出并检查：
   - `ls -la ~/.hermes ~/.hermes/profiles ~/.hermes/whatsapp`
   - 对每个 profile：`ls -la ~/.hermes/profiles/<name>`
3. 在这些目录里搜变量名（不要把匹配行的值打到终端给用户看；可用脚本只打印文件路径和“空 / 非空”）：
   - `~/.hermes`
   - second-brain 仓库根（含隐藏文件）
   - 若存在 `bootstrap_webapp/`，也搜一遍，但不要假设密钥一定在那里
4. 搜索命令示例（输出只保留路径）：

```bash
# 只打印命中的文件路径，不打印匹配内容
rg -l --hidden --glob '!.git/**' --glob '!node_modules/**' \
  'TELEGRAM_BOT_TOKEN|TELEGRAM_ALLOWED_USERS|WHATSAPP_ENABLED|WHATSAPP_ALLOWED_USERS|WHATSAPP_HOME_CHANNEL' \
  "$HOME/.hermes" \
  /path/to/second-brain
```

5. 对每个命中文件，用脚本判断每个键是缺失、空、占位符，还是非空真实值。示例（把路径换成实际文件；脚本不得 echo 值）：

```bash
python3 - <<'PY'
from pathlib import Path
keys = [
    "TELEGRAM_BOT_TOKEN", "TELEGRAM_ALLOWED_USERS", "TELEGRAM_HOME_CHANNEL",
    "WHATSAPP_ENABLED", "WHATSAPP_MODE", "WHATSAPP_ALLOWED_USERS",
    "WHATSAPP_HOME_CHANNEL", "WHATSAPP_HOME_USER_ID",
]
placeholders = {"", "changeme", "your-token", "xxx", "placeholder", "todo", "replace_me"}
for path in [
    Path.home() / ".hermes" / ".env",
    # 把你找到的其它文件追加到这里
]:
    if not path.exists():
        print(f"{path}: MISSING_FILE")
        continue
    found = {k: "absent" for k in keys}
    for line in path.read_text(errors="replace").splitlines():
        s = line.strip()
        if not s or s.startswith("#") or "=" not in s:
            continue
        k, _, v = s.partition("=")
        k, v = k.strip(), v.strip().strip('"').strip("'")
        if k in found:
            if v.lower() in placeholders or v.startswith("<") or v.endswith("..."):
                found[k] = "placeholder"
            else:
                found[k] = "real_nonempty"
    print(path)
    for k, status in found.items():
        if status != "absent":
            print(f"  {k}: {status}")
PY
```

6. WhatsApp 会话：检查 `~/.hermes/whatsapp/` 是否存在、是否有 session 文件、`bridge.log` 是否出现 `Logged out`。只报告目录是否存在、是否像已配对、日志是否显示已登出。不要打开或复制 session 二进制内容。
7. 模板文件（`.env.example`、`templates/env.example`、`*.example.yaml`）即使命中变量名，也标为**占位符**，除非你确认里面填了非示例的真实值。

---

<h2 id="judge" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">5. 判定：真实值还是占位符</h2>

| 情况 | 判定 |
|------|------|
| 键不存在，或文件不存在 | 缺失 |
| 值为空、注释掉的示例、`changeme`、文档里的假 id（如 `123456789`、`15551234567`） | 占位符 |
| `TELEGRAM_BOT_TOKEN` 非空，且形态像 `数字:字母数字串` | 真实值（只确认存在，不要打印） |
| `TELEGRAM_ALLOWED_USERS` 为非空数字 id（可逗号分隔） | 真实值 |
| `WHATSAPP_ALLOWED_USERS` 为 E.164 数字或 `*` | 真实值 |
| `~/.hermes/whatsapp/` 下有可用 session，且 gateway 能收 WhatsApp | 真实配对（报告路径，不复制 session） |

测试文件里的假值（例如 `1:token`、`12345`）一律标为**测试占位符**。

---

<h2 id="report" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">6. 回传报告格式</h2>

用下面的表回复。每个相关文件一行。不要附加密钥。

```text
机器: <hostname>
Hermes profile: <name 或 default>
Gateway: 运行中 / 已停止 / 未知

路径 | 涉及的键或会话 | 判定
-----|----------------|-----
/abs/path | TELEGRAM_BOT_TOKEN | 真实值 / 占位符 / 缺失
/abs/path | TELEGRAM_ALLOWED_USERS | ...
/abs/path | WHATSAPP_* | ...
/abs/path | whatsapp session 目录 | 已配对 / 已登出 / 缺失

未找到真实值的键: <列出变量名>
```

---

<h2 id="handoff" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">7. 找到真实值之后</h2>

只搬运 **env 键值**。不要搬运 WhatsApp session 目录。

<h3 id="copy-if-shared-fs" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">7.1 若你能写到目标机磁盘</h3>

把真实值写入下面两处（已有其它键则合并，不要覆盖掉目标机已有的 `GEMINI_API_KEY` / `OPENAI_API_KEY` / `BACKEND_*`）：

1. `~/.hermes/profiles/kstock/.env`（目标机用户 home 下）
2. 目标机 second-brain 仓库的 gitignored `.env`（runbook 写的是仓库根 `.env`；本机路径通常是 `/Users/jameswang9311/projects/second-brain/.env`）

同时，若目标机 runbook 要求，也可写入目标机 `~/.hermes/.env`。写入后 `chmod 600` 这些文件。

至少写入：

```text
TELEGRAM_BOT_TOKEN
TELEGRAM_ALLOWED_USERS
TELEGRAM_HOME_CHANNEL          # 若源机器有
WHATSAPP_ENABLED=true
WHATSAPP_MODE=bot              # 或源机器实际模式
WHATSAPP_ALLOWED_USERS
WHATSAPP_HOME_CHANNEL          # 若源机器有
WHATSAPP_HOME_USER_ID          # 若源机器有
```

<h3 id="secure-handoff" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">7.2 若你写不到目标机</h3>

不要把密钥发到普通聊天窗口。改用下面任一方式，并在报告里只写“已交还，未在聊天中展示”：

1. James 在场时，由他本人从你找到的源文件复制到目标机上述路径。
2. 用加密通道或本机密码管理器交给 James（例如他指定的 1Password / 本地加密文件）。
3. 若两台机器已有 SSH 且 James 明确允许：用 `scp` 传一个权限为 `600` 的临时 env 片段，写入目标机后立刻删除临时文件。传输过程不要 `cat` 到终端。

WhatsApp：告诉 James 在目标机执行 `hermes -p kstock whatsapp` 重新扫码配对。不要复制 session。

Cutover：在目标机启动带同一 `TELEGRAM_BOT_TOKEN` 的 gateway 之前，必须先停你这边的 gateway。未得到 James 确认前不要停。

---

<h2 id="targets" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">8. 目标机期望的落点</h2>

目标机是 James 的 kstock 笔记本。当前已知：

| 落点 | 用途 |
|------|------|
| `/Users/jameswang9311/.hermes/profiles/kstock/.env` | kstock Hermes profile 的通道与模型 env |
| `/Users/jameswang9311/projects/second-brain/.env` | runbook 指定的仓库 gitignored env（模板是同目录 `.env.example`） |
| `/Users/jameswang9311/.hermes/.env` | runbook §6：Telegram / WhatsApp 给默认 Hermes gateway 用 |

目标机上这些文件目前没有真实的 Telegram / WhatsApp 值。你的任务是在**你自己的机器**上找到它们，并按第 7 节交还。
