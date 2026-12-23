<h1 id="doc-title" style="color:#0d47a1;font-size:1.5em;font-weight:700;border-bottom:2px solid #90caf9;padding-bottom:0.25em;margin-top:0">Telegram / WhatsApp 凭证定位报告</h1>

**机器:** `Js-MacBook-Pro-3.local`（用户 `jjw8053`，home `/Users/jjw8053`）  
**Hermes profile:** `default`（本机无 `~/.hermes/profiles/`）  
**Gateway:** 运行中（launchd 托管；Telegram `connected`，WhatsApp `connected`）  
**本报告不含任何 token、用户 id、电话号码、QR 或 session 内容。**

## Document outline

1. [结论](#conclusion) — 真实值在哪，缺什么。
2. [回传表](#report) — 路径、键、判定。
3. [搜索过程](#search) — 查过哪些位置。
4. [交还](#handoff) — 写不到 kstock 磁盘时怎么做。
5. [未做事项](#not-done) — 未停 gateway、未复制 session、未提交 git。

---

<h2 id="conclusion" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">1. 结论</h2>

真实通道凭证在本机 **`/Users/jjw8053/.hermes/.env`**（权限 `600`）。WhatsApp 配对会话在 **`/Users/jjw8053/.hermes/whatsapp/session/`**，当前 gateway 显示已连接。

本机 **写不到** 目标机路径 `/Users/jameswang9311/...`。密钥未写入聊天，也未 `scp`。请 James 本人从源文件复制 env 键值到 kstock；WhatsApp 在目标机重新扫码，不要搬 session。

同一 `TELEGRAM_BOT_TOKEN` 此刻正被本机 gateway 使用。目标机启动同一 token 之前，必须先停本机 gateway。本次**未停**。

---

<h2 id="report" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">2. 回传表</h2>

```text
机器: Js-MacBook-Pro-3.local
Hermes profile: default
Gateway: 运行中

路径 | 涉及的键或会话 | 判定
-----|----------------|-----
/Users/jjw8053/.hermes/.env | TELEGRAM_BOT_TOKEN | 真实值
/Users/jjw8053/.hermes/.env | TELEGRAM_ALLOWED_USERS | 真实值
/Users/jjw8053/.hermes/.env | TELEGRAM_HOME_CHANNEL | 真实值
/Users/jjw8053/.hermes/.env | TELEGRAM_HOME_CHANNEL_THREAD_ID | 占位符（键在，值为空）
/Users/jjw8053/.hermes/.env | WHATSAPP_ENABLED | 真实值（true）
/Users/jjw8053/.hermes/.env | WHATSAPP_MODE | 真实值（bot）
/Users/jjw8053/.hermes/.env | WHATSAPP_ALLOWED_USERS | 真实值
/Users/jjw8053/.hermes/.env | WHATSAPP_HOME_CHANNEL | 真实值
/Users/jjw8053/.hermes/.env | WHATSAPP_HOME_USER_ID | 缺失
/Users/jjw8053/.hermes/.env | WHATSAPP_HOME_CHANNEL_THREAD_ID | 占位符（键在，值为空）
/Users/jjw8053/.hermes/config.yaml | telegram/whatsapp enabled + home_channel chat_id/user_id | 真实值（运行配置；token 不在此文件）
/Users/jjw8053/.hermes/whatsapp/ | whatsapp session 目录 | 已配对（session/ 与 creds.json 存在；近期 bridge 日志为 connected）
/Users/jjw8053/.hermes/whatsapp/bridge.log | 会话日志 | 存在；历史含 Logged out，最近标记为已连接
/Users/jjw8053/.hermes/profiles | profile env | 缺失（目录不存在）
/Users/jjw8053/projects/second_brain/.env | TELEGRAM_* / WHATSAPP_* | 缺失（文件在，但只有模型/检索键，无通道键）
/Users/jjw8053/projects/second_brain/.env.example | TELEGRAM_* / WHATSAPP_* | 缺失（未列出这些键名）
/Users/jjw8053/projects/second_brain/.env.local | 通道键 | 缺失（文件不存在）
/Users/jjw8053/projects/second_brain/config/brain-stack.yaml | 通道键 | 缺失（无这些键名）
/Users/jjw8053/projects/second_brain/config/brain-stack.example.yaml | 通道键 | 占位符/文档（无真实通道值）
/Users/jjw8053/projects/second_brain/cursor_gen/hermes_app_bootstrap/templates/env.example | TELEGRAM_* / WHATSAPP_* | 占位符
/Users/jjw8053/projects/second_brain/harness/adapters/hermes/platforms.example.yaml | telegram/whatsapp 示例结构 | 占位符
/Users/jjw8053/.hermes/hermes-agent/.env.example | 通道键名 | 占位符（Hermes 自带示例）
/Users/jjw8053/projects/second_brain/tests/test_merge_hermes_wiring.py | TELEGRAM_BOT_TOKEN 等 | 测试占位符
当前 shell printenv | TELEGRAM_* / WHATSAPP_* | 缺失（均未导出）
/Users/jjw8053/.bashrc 等 | export TELEGRAM_/WHATSAPP_ | 缺失

未找到真实值的键: WHATSAPP_HOME_USER_ID
空占位可选键: TELEGRAM_HOME_CHANNEL_THREAD_ID, WHATSAPP_HOME_CHANNEL_THREAD_ID
```

HTML 对照（同样不含密钥）：

<table>
<thead>
<tr style="background:#1565c0;color:white"><th>路径</th><th>键或会话</th><th>判定</th></tr>
</thead>
<tbody>
<tr><td style="background:#e3f2fd"><code>/Users/jjw8053/.hermes/.env</code></td><td>Telegram token / allowlist / home channel；WhatsApp enabled/mode/allowlist/home channel</td><td style="background:#e8f5e9">真实值</td></tr>
<tr><td style="background:#e3f2fd"><code>/Users/jjw8053/.hermes/config.yaml</code></td><td>telegram/whatsapp enabled；home_channel id</td><td style="background:#e8f5e9">真实值（非 token 源）</td></tr>
<tr><td style="background:#e3f2fd"><code>/Users/jjw8053/.hermes/whatsapp/session/</code></td><td>WhatsApp 本机会话</td><td style="background:#e8f5e9">已配对</td></tr>
<tr><td style="background:#e3f2fd"><code>/Users/jjw8053/projects/second_brain/.env</code></td><td>通道键</td><td style="background:#fff3e0">缺失</td></tr>
<tr><td style="background:#e3f2fd">bootstrap / harness 模板</td><td>通道键</td><td style="background:#fff3e0">占位符</td></tr>
<tr><td style="background:#e3f2fd"><code>WHATSAPP_HOME_USER_ID</code></td><td>可选键</td><td style="background:#ffebee">缺失</td></tr>
</tbody>
</table>

---

<h2 id="search" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">3. 搜索过程</h2>

1. `hermes gateway status`：launchd 托管，PID 存在，gateway 运行中。`gateway_state.json` 显示 profile `default`，telegram/whatsapp 均为 `connected`。
2. `~/.hermes/.env` 存在且为 `600`。无 `~/.hermes/profiles/`。
3. 在 `~/.hermes` 与仓库树中按变量名搜索。Hermes 源码、测试、文档也会命中变量名，那些不是凭证存放处。
4. 用脚本只输出“真实值 / 占位符 / 缺失”，不打印值。
5. WhatsApp：`~/.hermes/whatsapp/session/` 存在，`creds.json` 存在。未打开 session 内容，未复制该目录。
6. 目标机路径 `/Users/jameswang9311/.hermes/...` 与 `/Users/jameswang9311/projects/second-brain/.env` 在本机不存在。

仓库 runbook 写 Telegram / WhatsApp 应在 `~/.hermes/.env`。本机现状符合这一点；仓库根 `.env` 目前没有同步这些通道键。

`~/.hermes/backups/` 下有历史 `config.yaml` 备份。本次以正在使用的 `.env` + `config.yaml` + `whatsapp/session` 为准，未把备份当作交还源。

---

<h2 id="handoff" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">4. 交还</h2>

状态：**已定位，未在聊天中展示，未写入目标机。**

请 James 本人从 **`/Users/jjw8053/.hermes/.env`** 复制下列键到 kstock（合并，勿覆盖目标机已有模型 key）：

- `TELEGRAM_BOT_TOKEN`
- `TELEGRAM_ALLOWED_USERS`
- `TELEGRAM_HOME_CHANNEL`
- `WHATSAPP_ENABLED=true`
- `WHATSAPP_MODE=bot`
- `WHATSAPP_ALLOWED_USERS`
- `WHATSAPP_HOME_CHANNEL`

目标落点：

1. `/Users/jameswang9311/.hermes/profiles/kstock/.env`
2. `/Users/jameswang9311/projects/second-brain/.env`
3. 如 runbook 需要：`/Users/jameswang9311/.hermes/.env`

写入后 `chmod 600`。

WhatsApp：在目标机执行 `hermes -p kstock whatsapp` 重新扫码。不要复制 `/Users/jjw8053/.hermes/whatsapp/`。

Cutover：目标机用同一 Telegram token 启动 gateway 之前，先停本机 gateway。需 James 确认后再停。

---

<h2 id="not-done" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">5. 未做事项</h2>

- 未把任何密钥写入本报告、聊天或 git。
- 未 `git add` / `git commit` `.env` 或 session。
- 未复制 WhatsApp session。
- 未停止本机 gateway。
- 未向 kstock 路径写入（本机无该用户目录）。
