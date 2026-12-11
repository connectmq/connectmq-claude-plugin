---
name: connectmq-agents
description: Connect AI agents and your own code to devices on ConnectMQ through the ConnectMQ MCP server (mcp.connectmq.com) and Public API (api.connectmq.com). Use when the user wants Claude or another agent (ChatGPT, Cursor, Codex, Gemini…) to read live device values, list online devices, send commands or setpoints over MQTT, create or watch alert rules, set up webhooks, or automate ConnectMQ from scripts with an API key (cmqk_…).
---

# AI agents ⇄ your devices with ConnectMQ

ConnectMQ connects agents and devices in both directions:

- **Devices → agent:** live sensor values, which devices are online, alerts as they fire.
- **Agent → devices:** commands and setpoints published over MQTT, plus topics, ACL rules, alert rules and webhooks managed for the user.

Agents always work on the broker the user already has. Brokers cannot be created or deleted through the API or MCP.

## Setup

1. **API key.** In the console (app.connectmq.com) the user opens the profile menu at the top right → **API keys & AI agents** → **Create key**. The key (`cmqk_…`) is shown once.
   - **Read only**: devices, topics, messages, alerts, rules, channels, webhooks; read live messages.
   - **Read and write**: also publish, create topics and alert rules, acknowledge alerts. Credentials (incl. revealing a password), ACL, notification channels, webhooks, deleting topics and Digital Twin layout also need the **owner** or **admin** role.
   - A key never has more rights than its user. Optional expiry (30/90/365 days); revoke any time on the same page.
2. **This plugin's MCP server** reads the key from the `CONNECTMQ_API_KEY` environment variable. The user sets it in their own shell profile and restarts Claude Code; `/mcp` then shows `connectmq` as connected. **Never ask the user to paste the key into the chat**, and never write it into project files.
3. **Other agents** use the same server, `https://mcp.connectmq.com/mcp` (Streamable HTTP), with the key as `Authorization: Bearer cmqk_…`, `X-API-Key: cmqk_…`, or, for clients that only take a URL (ChatGPT, Gemini app, Perplexity), `https://mcp.connectmq.com/mcp/cmqk_…`. That URL is a secret. Per-agent guides: https://docs.connectmq.com/agentic-ai/overview

If the MCP tools are not available (no key, other environment), use the Public API with the same key: see **Public API** below.

## MCP tools (44)

| Area | Tools |
|---|---|
| Account | `get_account`, `get_usage`, `list_brokers` |
| Credentials | `create_credential`, `reveal_credential_password`, `delete_credential` |
| Devices | `list_clients`, `get_clients_summary`, `get_client`, `get_client_history` |
| Topics | `list_topics`, `get_topic`, `create_topic`, `delete_topics`, `update_digital_twin` |
| Messages | `publish_message`, `read_messages` |
| Access control | `get_acl`, `update_acl_settings`, `create_acl_rule`, `update_acl_rule`, `delete_acl_rule`, `reorder_acl_rules`, `check_acl` |
| Alerts | `list_alert_rules`, `create_alert_rule`, `update_alert_rule`, `delete_alert_rule`, `check_alert_condition`, `list_alerts`, `wait_for_alerts`, `set_alert_status` |
| Notification channels | `list_notification_channels`, `create_webhook_channel`, `update_notification_channel`, `delete_notification_channel`, `test_notification_channel`, `regenerate_channel_secret` |
| Webhooks | `list_webhooks`, `create_webhook`, `update_webhook`, `delete_webhook`, `test_webhook`, `regenerate_webhook_secret` |

## Workflows

### "What is happening on my devices?"

1. `get_clients_summary` → online / total devices and remaining connections on the plan.
2. `list_clients` (`state: "online"` or `"offline"`) → client ID, IP, protocol, connect time, counters and the topics each device publishes. The API's own connections (client IDs ending in `_api`, `_api-r1`…) and console tabs are hidden unless `includeApi` / `includeConsole` is set; do not report them as devices.
3. `list_topics` with an MQTT filter (e.g. `acme/+/line1/#`) → last payload and time per topic. This is the fastest way to answer "what is the temperature on line 1": find the topics whose name or JSON payload has the field, and quote value + timestamp.
4. Only when a live value is needed, `read_messages` (filter, `seconds` 1–60, `maxMessages` ≤ 500, `includeRetained`). `#` does not include `$` topics; ask for `$SYS/...` or `site/$edge/#` explicitly.
5. If nothing matches (no such line, no recent data), say so plainly and show what does exist. Do not guess values.

`get_client_history` explains a device that keeps dropping (disconnect reasons over 30 days).

### Sending a command to a device

Commands can move real machines.

1. Find the command topic from the device's published topics, the topic tree or the user's naming (e.g. `…/press-08/cmd`).
2. **Confirm before publishing:**
   - If the user's request already names the exact topic and payload (e.g. "send `{"action":"stop"}` to `acme/line1/press-08/cmd`"), that is the confirmation: publish it.
   - If you worked out the topic or the payload yourself (e.g. "stop press 8", "set line 2 to 75 °C"), show the exact topic, payload, QoS and retain flag and **wait for the user's yes** before `publish_message`.
   - Never publish commands with `retain: true` unless the user wants the value to persist (a retained command is re-delivered to every new subscriber).
3. `publish_message` with `json` for objects (or `payload` for text). It reports `result` (`Success`, `NotAuthorized`, `QuotaExceeded`…).
4. To confirm the device reacted, call `read_messages` on its status/reply topic **before or in parallel with** the publish, or read it again right after.

Publishing reuses one connection per credential (client ID `<credential client ID>_api`), so after the first call a publish takes about 0.1 s. `NotAuthorized` means an ACL rule blocks that credential: check with `check_acl`.

### Alert rules and watching for alerts

1. Validate the condition first: `check_alert_condition` with a sample payload, e.g. `{temperature} > 80` with `{"temperature": 85}` → `matches: true`.
2. `create_alert_rule`: `topic` (filter allowed, e.g. `acme/+/+/+/+/telemetry`), `conditions`, `message`, `cooldownSeconds`, optional `channelIds`.
   - Conditions and message templates use **fields of the JSON payload** in braces: `{temperature}`, `{deviceId}`, nested `{sensor.temp}`, arithmetic `{power} / {voltage} > 10`, `AND` / `OR`, string comparisons `{state} == "running"`. `{topic}` is **not** a placeholder (each alert has a `topic` field).
   - **A new or changed rule takes effect within about 30 seconds.** Tell the user, and wait that long before sending a test message; earlier messages are not checked.
   - Cooldown: at most one alert per topic per window; matches inside it are counted in the next alert's `suppressedCount`.
   - Anomaly rules (`type: "anomaly"`, `anomalyField`, sensitivity, direction, `anomalyMinSamples`) need a plan with anomaly detection.
3. Watch: `list_alerts` (`limit: 1`) to get the latest `seq`, then `wait_for_alerts` with `afterSeq` and `timeoutSeconds` up to 55. It returns as soon as a newer alert exists; loop with the highest `seq` seen.
4. Acknowledge with `set_alert_status` (`read` or `archived`).

### Webhooks (push to the user's system)

- **Notification channel** (`create_webhook_channel`, linked to rules via `channelIds`): receives the alerts of those rules.
- **Event webhook** (`create_webhook`): receives `alert.raised`, `client.connected`, `client.disconnected` for the whole workspace. `client.*` events cover devices only (not console tabs or the API's own connections).
- The URL must be public `https://`. Private, loopback and link-local addresses are refused; for a local receiver use a tunnel.
- The secret is returned **once**: tell the user to store it; it is masked in later listings. `regenerate_*_secret` replaces it and the old one stops working at once.
- `test_webhook` / `test_notification_channel` send a signed test and report the HTTP status.
- Every request carries `X-ConnectMQ-Event`, `X-ConnectMQ-Delivery` (stable id; drop repeats) and `X-ConnectMQ-Signature: t=<unix seconds>,v1=<hex>`, where `v1` = HMAC-SHA256(secret, `"<t>.<raw body>"`). Verification:

```python
import hashlib, hmac, time

def verify(raw_body: bytes, signature_header: str, secret: str, tolerance: int = 300) -> bool:
    parts = dict(p.split("=", 1) for p in signature_header.split(",") if "=" in p)
    t, v1 = parts.get("t"), parts.get("v1")
    if not t or not v1 or abs(time.time() - int(t)) > tolerance:
        return False
    expected = hmac.new(secret.encode(), f"{t}.".encode() + raw_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, v1)
```

Verify against the **raw** request body, before parsing JSON.

## Public API (for scripts, backends, automations)

Base URL `https://api.connectmq.com/v1`, JSON, `Authorization: Bearer $CONNECTMQ_API_KEY`. Interactive reference: https://api.connectmq.com/docs · OpenAPI: https://api.connectmq.com/openapi/v1.json · Docs: https://docs.connectmq.com/api/

| Need | Call |
|---|---|
| Who am I / plan | `GET /me`, `GET /usage` |
| Devices | `GET /clients?state=online`, `GET /clients/summary`, `GET /clients/{clientId}/history` |
| Topics and last values | `GET /topics?filter=acme/%23`, `GET /topics/detail?topic=…` |
| Publish | `POST /messages/publish` `{"topic", "json" \| "payload" \| "payloadBase64", "qos", "retain"}` |
| Read for a few seconds | `POST /messages/read` `{"filter", "seconds", "maxMessages", "includeRetained"}` |
| Live stream | `GET /messages/stream?filter=…` (Server-Sent Events) |
| Alerts | `/alert-rules`, `GET /alerts`, `GET /alerts/wait?afterSeq=…`, `PUT /alerts/status` |
| Webhooks | `/notification-channels`, `/webhooks` (+ `/{id}/test`, `/{id}/secret`) |

```python
import os, requests

api = requests.Session()
api.headers["Authorization"] = f"Bearer {os.environ['CONNECTMQ_API_KEY']}"
base = "https://api.connectmq.com/v1"

online = api.get(f"{base}/clients", params={"state": "online"}).json()
r = api.post(f"{base}/messages/publish",
             json={"topic": "acme/line1/press-08/cmd", "json": {"action": "stop"}, "qos": 1}).json()
print(r["result"])
```

Limits: 300 requests/min per key, 60 MQTT calls (publish/read/stream) per minute per key, 600/min per IP; `429` comes with `Retry-After`. Errors are JSON `{"code", "message"}`: `401` invalid key, `403` scope or role, `409` plan limit (e.g. `QuotaExceeded`), `502` broker unreachable.

## Safety rules

- Prefer a **read-only key** when the user only wants monitoring.
- Confirm every command you worked out yourself, and every change to ACL, credentials, rules and webhooks, with the user before calling the tool. A request that already states the exact command or change counts as confirmation.
- Never print API keys, MQTT passwords or webhook secrets back except when the user explicitly asked to see a newly created one, and then only once.
- Do not create test topics, rules or webhooks in a production workspace without saying so; clean them up afterwards (`delete_topics`, `delete_alert_rule`, `delete_webhook`).
