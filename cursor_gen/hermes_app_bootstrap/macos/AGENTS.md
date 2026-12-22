# AGENTS.md — macOS

Local Mac bring-up for profile `${HERMES_PROFILE:-appbot}`.

## Document outline

1. [Assumptions](#assumptions) — this laptop already has a Second Brain Hermes.
2. [Order](#order) — scripts then human gates.
3. [Wiki](#wiki) — desktop API.
4. [Gateway](#gateway) — launchd.

---

<h2 id="assumptions" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">1. Assumptions</h2>

- Hermes CLI may already exist at `~/.local/bin/hermes`.
- Default profile gateway may already own Telegram / WhatsApp.
- LLM Wiki sibling repo may already exist at `../nu_llm_wiki` or `../llm-wiki`.

Do not disturb the live default gateway until `HG-CUTOVER`.

---

<h2 id="order" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">2. Order</h2>

Follow [`../scripts/AGENTS.md`](../scripts/AGENTS.md). On Mac, `02_install_hermes.sh` uses the official `install.sh` if `hermes` is missing.

Desktop app is optional. Headless CLI + gateway is enough for channels.

---

<h2 id="wiki" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">3. Wiki</h2>

Only for `BACKEND_KIND=second_brain_wiki`:

```bash
./scripts/brain/llm-wiki.sh start
```

Leave the LLM Wiki window open. Closing it drops port 19828.

---

<h2 id="gateway" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">4. Gateway</h2>

```bash
hermes -p "$HERMES_PROFILE" gateway install
hermes -p "$HERMES_PROFILE" gateway start
hermes -p "$HERMES_PROFILE" gateway status
```

If the host already multiplexes through the default gateway, follow the status text. Do not start a second poller for the same token.
