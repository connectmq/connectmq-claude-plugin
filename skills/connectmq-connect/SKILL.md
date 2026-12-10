---
name: connectmq-connect
description: Write or fix code that connects a device, service, script or web app to a ConnectMQ MQTT broker (broker.connectmq.com). Use when the user mentions ConnectMQ, asks to publish or subscribe to ConnectMQ from Python, Node.js, Go, C#/.NET, Java, ESP32/Arduino, a browser, the mosquitto CLI or another MQTT client, or needs the host, ports, TLS settings, client ID rule or credentials setup for ConnectMQ.
---

# Connect to ConnectMQ

ConnectMQ is a managed MQTT broker (MQTT 3.1.1 and MQTT 5). Every private broker uses the same host; the **credentials** decide which organization's broker a client lands on.

## Connection facts (always apply)

| Setting | Value |
|---|---|
| Host | `broker.connectmq.com` (never an IP address: TLS hostname check fails) |
| MQTT over TLS (recommended for devices and services) | `mqtts://broker.connectmq.com:8883` |
| WebSocket over TLS (browsers on HTTPS pages) | `wss://broker.connectmq.com:8084/mqtt` |
| Plain MQTT (local tests only, password in clear text) | `mqtt://broker.connectmq.com:1883` |
| Plain WebSocket (http:// pages in local development only) | `ws://broker.connectmq.com:8083/mqtt` |
| WebSocket path | always `/mqtt` |
| TLS certificate | Publicly trusted (Let's Encrypt, root **ISRG Root X1**). The OS CA store is enough; microcontrollers must embed ISRG Root X1. Never disable certificate checks in production. |
| Authentication | Username + password over TLS. No client certificates (mTLS), no JWT. |
| Keep alive | 30–60 s (max 600). |
| Sessions | Every connection starts a clean session: subscriptions are not restored after a reconnect, so subscribe in the on-connect handler. Use retained messages for latest state. |

Credentials are in the ConnectMQ console (https://app.connectmq.com) under **Your Broker / MQTT Connection Settings**: **Client ID** (for example `connectmq_client_594592`), **Username** (for example `cmq_6rs4h5gnf6mj`), **Password**, and **Permissions** (Publisher and/or Subscriber).

## The client ID rule (most common mistake)

A client must connect with the issued client ID **or** the issued client ID + `_` + any suffix:

- `connectmq_client_594592` → accepted
- `connectmq_client_594592_sensor-01` → accepted
- `sensor-01` or a library's random ID → refused with **0x85 Client identifier not valid**

Each running client needs a **unique** suffix. Two clients with the same ID kick each other off (**0x8E Session taken over**), which looks like a connect/disconnect loop. Build the suffix from a serial number, MAC address, hostname or process role. One credential set can serve many devices this way.

A client that connects **without** username and password lands on the shared public test broker, not on the user's private broker.

## How to write the code

1. Ask which platform/language if it is not clear. Read [references/clients.md](references/clients.md) for the matching snippet; prefer the official ConnectMQ packages where they exist (Python `connectmq`, Node.js `@connectmq/mqtt`, Go `github.com/connectmq/mqtt-go`, .NET `ConnectMQ.Mqtt`).
2. Read credentials from environment variables `CMQ_CLIENT_ID`, `CMQ_USERNAME`, `CMQ_PASSWORD` (or the platform's secret store). Never hard-code real credentials in files that may be committed, and never ask the user to paste their password into the chat; tell them where to put it instead.
3. Always set the client ID explicitly to `<CMQ_CLIENT_ID>_<unique suffix>`.
4. Use port 8883 with TLS (or 8084 `wss` in browsers / when 8883 is blocked by a firewall).
5. Subscribe inside the on-connect callback so subscriptions survive reconnects; enable reconnect with backoff and random jitter (a fleet reconnecting at once can hit the new-connections-per-second limit, **0x89**, or the failed-login ban, **0x8A**).
6. Publish JSON objects such as `{"temperature": 62.4, "spindleRpm": 11950}`: the ConnectMQ console turns every numeric field into a live value and alert rules test fields by name. Use QoS 1 while testing so MQTT 5 clients receive limit errors in the PUBACK.
7. Respect topic rules: at most 8 levels, no leading `/`, no wildcards when publishing, do not start your own topics with `$`. For topic tree design use the `connectmq-topic-design` skill.

## Browser apps

Anything in browser JavaScript is public. Recommend a separate credential set with only **Subscriber** permission, restricted by ACL (Basic/Scale plans) to the topics the page needs, or keeping MQTT on the back end. Every open tab is a separate connection: use a random suffix per tab.

## Quick test without code

- Private broker: `mosquitto_sub` / `mosquitto_pub` on port 8883 (see references/clients.md), or run `python scripts/check_connection.py` from the `connectmq-troubleshoot` skill.
- No account yet: the public test broker accepts clients without credentials on the same host, but anyone can read its topics, so use a random prefix such as `myproject-7f3a91/`.

## Links

- Docs: https://docs.connectmq.com/connect/credentials-and-endpoints
- Samples: https://github.com/connectmq/mqtt-code-samples
- Pricing and plan limits: https://connectmq.com/pricing/
