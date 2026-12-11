# ConnectMQ plugin for Claude

Build on [ConnectMQ](https://connectmq.com), the managed MQTT broker for IoT and Industrial IoT, with Claude. The plugin teaches Claude how ConnectMQ works: its endpoints, TLS settings, client ID rule, reason codes, plan limits, topic conventions and access control. Claude can then write working client code, fix connection problems, design topic trees and ACL rules, size a plan and plan a migration from another broker.

With an API key, the plugin also **connects Claude to your devices** through the ConnectMQ MCP server: Claude can see which devices are online, read live values, send commands over MQTT (after you confirm), create alert rules, wait for alerts and set up webhooks, on the broker you already have.

## Install

In Claude Code:

```text
/plugin install connectmq --marketplace connectmq/connectmq-claude-plugin
```

Or add the marketplace first, then install:

```text
/plugin marketplace add connectmq/connectmq-claude-plugin
/plugin install connectmq@connectmq
```

## Connect Claude to your devices (optional)

1. In the [ConnectMQ console](https://app.connectmq.com), open the profile menu at the top right → **API keys & AI agents** → **Create key**. Choose **Read only** if Claude should only watch, or **Read and write** if it may also send commands and change settings.
2. Put the key in an environment variable in your own shell profile, not in a file in your project:

   ```bash
   export CONNECTMQ_API_KEY=cmqk_your_key          # macOS / Linux
   setx CONNECTMQ_API_KEY cmqk_your_key            # Windows (new terminals)
   ```

3. Restart Claude Code. `/mcp` shows `connectmq` as connected, with 44 tools.

Without the key the plugin's skills and commands still work; only the `connectmq` MCP server stays disconnected. You can revoke the key at any time on the same console page.


### Skills

| Skill | What Claude does with it |
|---|---|
| `connectmq-connect` | Writes or fixes client code for Python, Node.js, Go, C#/.NET, Java, ESP32/Arduino, browsers (WebSockets) and the mosquitto CLI, using TLS on `broker.connectmq.com:8883` and the `<issued client ID>_<suffix>` rule. |
| `connectmq-troubleshoot` | Explains MQTT reason codes (0x85, 0x86, 0x87, 0x89, 0x8A, 0x8E, 0x97), TLS errors, connect/disconnect loops and missing messages or alerts, and can run a connection check script. |
| `connectmq-topic-design` | Designs ISA-95 / Unified Namespace topic trees, payloads, QoS/retained/Last Will choices and ordered ACL policies. |
| `connectmq-plan-sizing` | Works out which plan (Free, Basic, Scale or custom) fits a workload and shows the arithmetic per limit. |
| `connectmq-migration` | Plans a move from HiveMQ, Mosquitto, EMQX, VerneMQ, AWS IoT Core or Azure IoT Hub. |
| `connectmq-agents` | Connects Claude, other AI agents and your own code to your devices via the MCP server and Public API: device status, live values, confirmed commands, alert rules, waiting for alerts, signed webhooks. |

### MCP server

`connectmq` → `https://mcp.connectmq.com/mcp`, authenticated with `CONNECTMQ_API_KEY`. 44 tools for account and usage, devices, topics, publishing and reading messages, ACL, alert rules and alerts, notification channels and webhooks. Tools that change something are marked as such. See [MCP server docs](https://docs.connectmq.com/agentic-ai/mcp-server).

### Commands

- `/connectmq:connect [platform]`: generate a client for your platform.
- `/connectmq:diagnose [reason code or error]`: find the cause of a connection or delivery problem.
- `/connectmq:size-plan [workload]`: estimate the right ConnectMQ plan.
- `/connectmq:agent-setup [agent or goal]`: connect Claude, another AI agent or your own code to your devices.

## Example prompts

- "Connect my ESP32 to ConnectMQ and publish the temperature every 10 seconds."
- "My Python client gets 0x85 from broker.connectmq.com. Why?"
- "Design a topic tree and ACL rules for 3 plants with 40 machines each."
- "We have 500 sensors sending 200 bytes every 30 seconds. Which ConnectMQ plan do we need?"
- "Plan our migration from Mosquitto to ConnectMQ."
- With the MCP server: "Which devices are offline right now?", "Show me the latest temperature on every machine in line 1.", "Alert me when `{temperature}` goes above 80 on `factory/+/telemetry`.", "Stop press 8." (Claude shows the topic and payload it worked out and asks before sending.)

## Getting your credentials

Sign up for free at [app.connectmq.com](https://app.connectmq.com). Your client ID, username and password are under **Your Broker / MQTT Connection Settings**. Store them as environment variables (`CMQ_CLIENT_ID`, `CMQ_USERNAME`, `CMQ_PASSWORD`) or in your secret store; the plugin's code samples read them from there. You do not need to give your password to Claude.

## What the plugin runs and sends

- The plugin contains instructions (Markdown), one readable Python script and the configuration of one remote MCP server. It has no hooks, and it does not change Claude's settings or permissions.
- **MCP server:** `.mcp.json` points Claude Code at `https://mcp.connectmq.com/mcp` and sends the key from your `CONNECTMQ_API_KEY` environment variable as `Authorization: Bearer …`. The server acts on your ConnectMQ workspace with that key's scope and your role, and only when Claude calls one of its tools. Without the variable it cannot authenticate and does nothing.
- `skills/connectmq-troubleshoot/scripts/check_connection.py` runs only when Claude or you start it. It needs `paho-mqtt>=2.0` (installed by you with `pip`). It reads `CMQ_CLIENT_ID`, `CMQ_USERNAME` and `CMQ_PASSWORD` from the environment, connects to `broker.connectmq.com` (port 8883 by default, or 8084/1883/8083 when you choose that transport), subscribes to a random test topic, publishes one small JSON test message to it (expires after 60 seconds) and disconnects. It sends data to the ConnectMQ broker only, never prints the password and stores nothing.
- Everything else Claude does with this plugin happens in your conversation and your files. The plugin itself collects no data.

## Privacy

The plugin does not collect, store or transmit personal data. Its only network connections are the optional connection check described above, to your own ConnectMQ broker with your own credentials, and the optional ConnectMQ MCP server, which receives the tool calls Claude makes with your API key. Use of the ConnectMQ service is covered by the ConnectMQ privacy policy at https://connectmq.com/privacy/. Questions: https://connectmq.com/support/.

## Links

- Documentation: https://docs.connectmq.com
- Agentic AI and MCP server: https://docs.connectmq.com/agentic-ai/overview
- Public API: https://docs.connectmq.com/api/
- Code samples: https://github.com/connectmq/mqtt-code-samples
- Pricing and limits: https://connectmq.com/pricing/
- Support: https://connectmq.com/support/

## License

MIT, see [LICENSE](LICENSE).
