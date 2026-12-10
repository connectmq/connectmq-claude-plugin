---
name: connectmq-topic-design
description: Design MQTT topic trees, payloads and access control (ACL) rules for a ConnectMQ broker. Use when the user plans topics for factories (ISA-95, Unified Namespace, Sparkplug B), buildings, energy, fleets or connected products on ConnectMQ, chooses QoS/retained/Last Will per message type, or wants ConnectMQ ACL policies that isolate devices, sites, dashboards or services.
---

# Topic, payload and ACL design for ConnectMQ

## Hard rules on ConnectMQ

- **Max 8 topic levels** on every plan (more → 0x97 Quota exceeded).
- Case sensitive; no leading `/` (it adds an empty level); no `+`/`#` when publishing; do not start your own topics with `$`.
- Topic + payload ≤ **256 KB**. Send files via object storage and publish a link.
- No secrets or personal data in topic names (they appear in the console and logs).
- Each organization has an isolated topic space; `#` returns only your own topics and does not include `$` topics.
- System topics: `$SYS/broker/connection/<client ID>/state` (retained, `1` connected / `0` disconnected). Subscribe to `$SYS/broker/connection/+/state` for an online list.

## Recommended pattern: ISA-95 (6 levels)

```
<enterprise>/<site>/<area>/<line>/<device>/<signal>
acme/istanbul/assembly/line1/cnc-01/telemetry
```

When topics follow this, the ConnectMQ console builds the topic tree, device list and Digital Twin automatically. Short, lowercase, stable names (`line1`, `cnc-01`). Start simple when the setup is small (`lab/bench-1/telemetry`) but keep an owner/project name as the first level so sites can be added later.

Other domains, same idea (owner → place → kind of data):

| Domain | Pattern |
|---|---|
| Smart buildings | `acme/<building>/<floor>/<room>/<device>/<signal>` |
| Energy / solar | `solarop/<park>/<array>/<inverter>/<signal>` |
| Smart city | `<city>/<district>/<asset type>/<asset>/<signal>` |
| Fleet / logistics | `<operator>/<region>/<vehicle type>/<vehicle>/<signal>` |
| Smart home | `home/<floor>/<room>/<device>/state` |
| Connected products | `<product>/<serial>/telemetry`, `<product>/<serial>/cmd` |

## Last level = kind of data

| Signal | Contains | Publish as |
|---|---|---|
| `telemetry` | Measurements `{"temperature":62.4,"spindleRpm":11950}` | QoS 0 or 1, not retained |
| `status` | Current state `{"state":"running"}` | Retained + Last Will `{"state":"offline"}` (retained) |
| `alarms` | Threshold violations, faults | QoS 1, not retained |
| `events` | Batch started, setpoint changed | QoS 1, not retained |
| `cmd` | Instructions to the device | QoS 1 or 2, **never** retained |
| `config` | Settings read at start-up | Retained |

Sessions are clean (no offline queue), so use retained `status`/`config` for state a new subscriber must see immediately. Clear a retained message by publishing an empty retained payload. Retained-topic limits: Free 100, Basic 1,000, Scale 10,000.

## Payloads

- **JSON objects** (recommended): each field becomes a live value and chart in the console; alert rules reference fields as `{temperature} > 64`. Nested objects are flattened to `motor.temperature`; arrays are shown as text.
- Single values (`62.4`) are delivered but get no value cards: wrap as `{"value":62.4}`.
- Group values measured together into one message per device instead of one topic per value (fewer messages; gateways count as one client against the per-client message rate).
- Use the same field names and units across device types (`temperature` °C, `pressure` bar, `powerKw`).
- **Sparkplug B** (`spBv1.0/...`) is delivered unchanged and ConnectMQ also publishes a JSON copy on an ISA-95 topic, e.g. `spBv1.0/plant1_packing/DDATA/line1/filler1` → `connectmq/plant1/packing/line1/filler1/telemetry`.
- Derived data (OEE, anomaly scores) goes to its own topics (`acme/istanbul/assembly/line1/oee` or `acme/analytics/...`), published by a service with its own credential set. ConnectMQ delivers but does not archive messages: a subscriber service must store history.

## ACL (Basic and Scale plans only)

ACL policies are created in the console (Access control page, up to 200 policies). They are evaluated **top to bottom, first match wins**; if none matches, the **When no rule matches** default (Allow/Deny) applies. *Deny* is safest, but warn the user that Deny with no allow rule blocks every device. Placeholders: `${clientid}`, `${username}`. "For whom" can be Everyone, a Username, or a Client ID (with `*` wildcard, e.g. `connectmq_client_123456_sensor-*`). Denied subscribe → 0x87 in SUBACK; denied publish → dropped (0x87 in PUBACK for QoS 1/2). If *Web console – Full access* is off, the console needs allow rules too.

Output ACL proposals as an ordered table the user can enter in the console:

| # | Decision | Action | Topic filter | For whom |
|---|---|---|---|---|
| 1 | Allow | Publish | `devices/${clientid}/#` | Everyone |
| 2 | Allow | Subscribe | `commands/${clientid}/#` | Everyone |
| 3 | Deny | Both | `#` | Everyone |

Common patterns: per-device branches (above); read-only dashboard user (Deny Publish `#` + Allow Subscribe `acme/istanbul/#` for that username); one credential set per site (Allow Both `acme/<site>/#` per username, then Deny `#`). Recommend the user verifies rules with **Test ACL Policies** at the bottom of the ACL page.

On the Free plan there is no ACL: isolate with separate credential sets that have only Publisher or only Subscriber permission.

More: https://docs.connectmq.com/connect/topic-design and https://docs.connectmq.com/console/access-control
