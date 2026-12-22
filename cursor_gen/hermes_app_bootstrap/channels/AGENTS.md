# AGENTS.md — channels

Telegram and WhatsApp ownership for a new Hermes profile.

## Document outline

1. [Rule](#rule) — one live owner.
2. [Cutover](#cutover) — same bots, new host.
3. [Same Mac](#same-mac) — second profile.
4. [Pairing](#pairing) — human QR / token.
5. [Do not](#do-not) — session copy, dual poll.

---

<h2 id="rule" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">1. Rule</h2>

A Telegram bot token may be polled by **one** gateway. A WhatsApp linked-device session may run on **one** host. Hermes refuses or parks duplicate channel credentials across profiles.

“Same channels” means **same bot identities after cutover**, not two agents answering at once.

---

<h2 id="cutover" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">2. Cutover</h2>

1. Confirm the human wants this new agent to own the bots (`HG-CUTOVER`).
2. On the **old** host: `hermes gateway stop` (or `./scripts/brain/agent.sh stop` on the current Second Brain Mac).
3. Copy **only** channel env keys into the new profile `.env` (human paste or `scp` of a secrets file that is never committed):
   - `TELEGRAM_BOT_TOKEN`
   - `TELEGRAM_ALLOWED_USERS`
   - `TELEGRAM_HOME_CHANNEL` (optional)
   - `WHATSAPP_ENABLED=true`
   - `WHATSAPP_MODE=bot`
   - `WHATSAPP_ALLOWED_USERS`
   - `WHATSAPP_HOME_CHANNEL` (optional)
4. WhatsApp: run `hermes -p "$HERMES_PROFILE" whatsapp` and **re-pair**. Scan with the **bot** phone, not the allowed-user phone.
5. Start the new gateway: `hermes -p "$HERMES_PROFILE" gateway install` then `start`, or `restart`.
6. Smoke: human sends one message.

Leave the old gateway stopped until the human wants to fail back.

---

<h2 id="same-mac" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">3. Same Mac</h2>

This laptop already runs a default-profile gateway for Second Brain. A second profile on the **same** Mac:

- may share the host multiplexer **only if** it has **different** bot credentials, or
- must wait until the default profile releases Telegram / WhatsApp.

`scripts/06_channel_cutover_check.sh` fails if the default `~/.hermes/.env` still has the same `TELEGRAM_BOT_TOKEN` the new profile wants, unless `CUTOVER_OK=1` **and** the default gateway is stopped.

---

<h2 id="pairing" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">4. Pairing</h2>

| Channel | Command | Human action |
|---------|---------|--------------|
| Telegram | token in profile `.env` | Paste token; do not print it |
| WhatsApp | `hermes -p "$HERMES_PROFILE" whatsapp` | Wide terminal, scan QR, Re-pair `Y` if an old session exists |

If the wizard says “paired” but `~/.hermes/whatsapp/bridge.log` (or the profile session log) says `Logged out`, the session is dead. Re-pair.

Allowed users are senders. The bot number is the WhatsApp account on the phone that scans the QR.

---

<h2 id="do-not" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">5. Do not</h2>

- Copy `whatsapp/session` to AWS or another Mac.
- Run `hermes profile create … --clone-channels` while the source gateway is up.
- Start two gateways with the same `TELEGRAM_BOT_TOKEN`.
- Print tokens, phone allowlists, or session files in the report. Status words only.
