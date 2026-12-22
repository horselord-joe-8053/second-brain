# Channels

Same Telegram bot and WhatsApp number can move to the new Hermes agent. They cannot be live on two agents at once.

1. Stop the old gateway.
2. Put the bot secrets in the **new profile** `.env` (never in git).
3. Re-pair WhatsApp on the new machine.
4. Start the new gateway and send a test message.

Agent detail: [`AGENTS.md`](./AGENTS.md).
