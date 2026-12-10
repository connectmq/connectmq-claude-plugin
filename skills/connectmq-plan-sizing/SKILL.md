---
name: connectmq-plan-sizing
description: Estimate which ConnectMQ plan (Free, Basic, Scale or a custom plan) fits an MQTT workload and explain ConnectMQ broker limits. Use when the user asks how many devices ConnectMQ supports, what a plan costs, whether a workload fits, how session minutes or traffic are counted, or why a limit (0x97, 0x89) was hit.
---

# ConnectMQ plan sizing

Prices and limits change: always tell the user that https://connectmq.com/pricing/ is the authoritative source, and that their current limits are shown in the console under **MQTT Connection Settings → Quota and limits → All limits**.

## Limits by plan (at the time of writing)

| Limit | Free | Basic | Scale |
|---|---|---|---|
| Price | $0 (one-time allowance) | $39 / month | $199 / month |
| Concurrent connections | 5 | 100 | 1,000 |
| Session minutes | 10,000 one-time | 1,000,000 / month | 10,000,000 / month |
| New connections per second | 5 | 10 | 50 |
| Messages per second per client | 20 | 50 | 100 |
| Subscriptions per client | 20 | 50 | 100 |
| Max message size (topic + payload) | 256 KB | 256 KB | 256 KB |
| Max QoS | 2 | 2 | 2 |
| Retained messages | 100 | 1,000 | 10,000 |
| Topic levels | 8 | 8 | 8 |
| Traffic (fair use) | 100 MB one-time, in + out | 5 GB in / 15 GB out per month | 25 GB in / 50 GB out per month |
| Shared subscriptions, ACL, ConnectMQ Edge | — | Yes | Yes |
| Alert rules | 5 | 50 | Unlimited |
| Alert e-mail recipients / webhooks | 1 / 1 | 10 / 5 | Unlimited |
| E-mail support | — | Yes | Yes |

More than Scale → custom plan via https://connectmq.com/support/?topic=sales. ConnectMQ never charges overage: at a limit, the broker refuses extra connections/messages (0x97, or 0x89 for connection rate) and the console offers an upgrade. Monthly allowances reset on the 1st; the Free allowance never renews.

## How to size

Collect: number of clients (devices + gateways + back-end services + dashboards + open console tabs + Home Assistant/Edge instances), hours connected per day, messages per second per client, average message size (topic + payload), number of subscribers that receive each message, retained topics, and need for ACL / shared subscriptions / Edge.

Compute and show the arithmetic:

1. **Concurrent connections** = peak simultaneous clients. Must be ≤ plan limit.
2. **Session minutes / month** = Σ clients × minutes connected per day × 30. An always-on client uses ≈ 43,200 min/month, so Basic ≈ 23 always-on clients and Scale ≈ 231. Clients that connect, publish and disconnect use far fewer. Session minutes are often the binding limit: if so, say it explicitly and suggest connect-publish-disconnect for infrequent senders, or a gateway that aggregates many devices into one connection.
3. **Per-client message rate**: peak messages/second of the busiest client (a gateway counts as one client) ≤ plan limit. Otherwise batch values into one JSON message, publish on change, or use deadbands.
4. **Inbound traffic / month** = messages per month × average bytes. **Outbound** = inbound × average number of subscribers receiving each message.
5. **Connection rate**: fleet size reconnecting after an outage ÷ allowed connections/second → recommend reconnect backoff with jitter.
6. **Retained topics**, **subscriptions per client** (use wildcards to reduce), **features** (ACL, shared subscriptions, Edge need Basic+).

Pick the smallest plan where every line fits, show a table of required vs allowed per plan, name the binding limit, and give headroom advice (stay below ~80 %). If nothing fits, recommend contacting sales for a custom plan.
