# ConnectMQ plugin for Claude

Build on [ConnectMQ](https://connectmq.com), the managed MQTT broker for IoT and Industrial IoT, with Claude. The plugin teaches Claude how ConnectMQ works: its endpoints, TLS settings, client ID rule, reason codes, plan limits, topic conventions and access control. Claude can then write working client code, fix connection problems, design topic trees and ACL rules, size a plan and plan a migration from another broker.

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

## What's inside

### Skills

| Skill | What Claude does with it |
|---|---|
| `connectmq-connect` | Writes or fixes client code for Python, Node.js, Go, C#/.NET, Java, ESP32/Arduino, browsers (WebSockets) and the mosquitto CLI, using TLS on `broker.connectmq.com:8883` and the `<issued client ID>_<suffix>` rule. |
| `connectmq-troubleshoot` | Explains MQTT reason codes (0x85, 0x86, 0x87, 0x89, 0x8A, 0x8E, 0x97), TLS errors, connect/disconnect loops and missing messages or alerts, and can run a connection check script. |
| `connectmq-topic-design` | Designs ISA-95 / Unified Namespace topic trees, payloads, QoS/retained/Last Will choices and ordered ACL policies. |
| `connectmq-plan-sizing` | Works out which plan (Free, Basic, Scale or custom) fits a workload and shows the arithmetic per limit. |
| `connectmq-migration` | Plans a move from HiveMQ, Mosquitto, EMQX, VerneMQ, AWS IoT Core or Azure IoT Hub. |

### Commands

- `/connectmq:connect [platform]`: generate a client for your platform.
- `/connectmq:diagnose [reason code or error]`: find the cause of a connection or delivery problem.
- `/connectmq:size-plan [workload]`: estimate the right ConnectMQ plan.

## Example prompts

- "Connect my ESP32 to ConnectMQ and publish the temperature every 10 seconds."
- "My Python client gets 0x85 from broker.connectmq.com. Why?"
- "Design a topic tree and ACL rules for 3 plants with 40 machines each."
- "We have 500 sensors sending 200 bytes every 30 seconds. Which ConnectMQ plan do we need?"
- "Plan our migration from Mosquitto to ConnectMQ."

## Getting your credentials

Sign up for free at [app.connectmq.com](https://app.connectmq.com). Your client ID, username and password are under **Your Broker / MQTT Connection Settings**. Store them as environment variables (`CMQ_CLIENT_ID`, `CMQ_USERNAME`, `CMQ_PASSWORD`) or in your secret store; the plugin's code samples read them from there. You do not need to give your password to Claude.

## What the plugin runs and sends

- The plugin contains instructions (Markdown) and one readable Python script. It has no MCP server, no hooks, and it does not change Claude's settings or permissions.
- `skills/connectmq-troubleshoot/scripts/check_connection.py` runs only when Claude or you start it. It needs `paho-mqtt>=2.0` (installed by you with `pip`). It reads `CMQ_CLIENT_ID`, `CMQ_USERNAME` and `CMQ_PASSWORD` from the environment, connects to `broker.connectmq.com` (port 8883 by default, or 8084/1883/8083 when you choose that transport), subscribes to a random test topic, publishes one small JSON test message to it (expires after 60 seconds) and disconnects. It sends data to the ConnectMQ broker only, never prints the password and stores nothing.
- Everything else Claude does with this plugin happens in your conversation and your files. The plugin itself collects no data.

## Privacy

The plugin does not collect, store or transmit personal data. The only network connection it can make is the optional connection check described above, to your own ConnectMQ broker with your own credentials. Use of the ConnectMQ service is covered by the ConnectMQ privacy policy at https://connectmq.com/privacy/. Questions: https://connectmq.com/support/.

## Links

- Documentation: https://docs.connectmq.com
- Code samples: https://github.com/connectmq/mqtt-code-samples
- Pricing and limits: https://connectmq.com/pricing/
- Support: https://connectmq.com/support/

## License

MIT, see [LICENSE](LICENSE).
