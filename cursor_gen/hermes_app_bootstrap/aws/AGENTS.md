# AGENTS.md — AWS headless

Hermes on Ubuntu over SSH. No Mac desktop.

## Document outline

1. [Limits](#limits) — what AWS cannot run.
2. [Install](#install) — CLI + systemd.
3. [Backend](#backend) — HTTP or wiki tunnel.
4. [Channels](#channels) — pair over SSH.
5. [Cutover from the Mac](#cutover) — stop laptop gateway first.

---

<h2 id="limits" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">1. Limits</h2>

- LLM Wiki **desktop** does not run on this AWS image in this kit (`HG-AWS-WIKI`).
- WhatsApp QR must be visible in the SSH terminal (wide TTY) or pairing must happen another way the human accepts.
- Do not copy the Mac WhatsApp session directory to AWS.

---

<h2 id="install" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">2. Install</h2>

```bash
curl -fsSL https://hermes-agent.nousresearch.com/install.sh | bash
export PATH="$HOME/.local/bin:$PATH"
hermes doctor || true
```

Gateway as a user service:

```bash
hermes -p "$HERMES_PROFILE" gateway install
hermes -p "$HERMES_PROFILE" gateway start
```

Need lingering if the SSH session must not kill the user systemd instance: `sudo loginctl enable-linger "$USER"`.

Node.js 18+ is required for the WhatsApp bridge and for `llm_wiki` MCP.

---

<h2 id="backend" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">3. Backend</h2>

Prefer `BACKEND_KIND=http_api` when the project API already runs on AWS or a reachable host.

Wiki backend from AWS only with a tunnel, for example on the Mac:

```bash
ssh -N -R 19828:127.0.0.1:19828 ubuntu@AWS_HOST
```

Then on AWS set `LLM_WIKI_API_BASE_URL=http://127.0.0.1:19828`. Keep token auth on. Treat the tunnel as a human-approved step.

---

<h2 id="channels" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">4. Channels</h2>

Same cutover rules as [`../channels/AGENTS.md`](../channels/AGENTS.md). Stop the **Mac** gateway before AWS starts polling the same Telegram token.

WhatsApp: `hermes -p "$HERMES_PROFILE" whatsapp` in a wide SSH terminal. Human scans with the bot phone.

---

<h2 id="cutover" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">5. Cutover from the Mac</h2>

1. Mac: `hermes gateway stop`
2. AWS: profile `.env` gets channel keys
3. AWS: WhatsApp re-pair
4. AWS: gateway start
5. Human tests Telegram and WhatsApp
6. Mac gateway stays stopped
