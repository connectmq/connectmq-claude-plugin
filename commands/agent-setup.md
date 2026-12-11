---
description: Connect Claude or another AI agent (or your own code) to your ConnectMQ devices via the MCP server or Public API
argument-hint: "[agent or goal, e.g. 'Claude Code', 'ChatGPT', 'Python script', 'watch alerts']"
---

Use the connectmq-agents skill to connect an agent or program to the user's ConnectMQ devices: $ARGUMENTS

1. Find out what the user wants to connect (Claude Code, another agent such as ChatGPT, Cursor, Codex or Gemini, or their own code) and whether it should only watch (read-only key) or also send commands (read and write key).
2. Tell them how to create the key: console → profile menu at the top right → **API keys & AI agents** → **Create key**. Never ask for the key in the chat.
3. For Claude Code with this plugin: they set `CONNECTMQ_API_KEY` in their own shell profile and restart Claude Code. Then check that the `connectmq` MCP tools are available and call `get_account` and `get_clients_summary` to confirm the connection.
4. For another agent: give the server URL `https://mcp.connectmq.com/mcp` and the right way to pass the key for that client (header, or the URL form for clients that only accept a URL), and link the matching guide from https://docs.connectmq.com/agentic-ai/overview.
5. For their own code: write a short example against `https://api.connectmq.com/v1` that reads the key from `CONNECTMQ_API_KEY`.
6. Finish with two or three example requests that fit their devices, e.g. "Which devices are offline?", "Show the latest values on line 1", "Alert me when the temperature goes above 80".
