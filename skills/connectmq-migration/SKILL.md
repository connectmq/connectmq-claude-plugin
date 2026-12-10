---
name: connectmq-migration
description: Plan a move to ConnectMQ from another MQTT broker or IoT platform (HiveMQ, Eclipse Mosquitto, EMQX, VerneMQ, AWS IoT Core, Azure IoT Hub). Use when the user wants to migrate devices or applications to ConnectMQ, compare their current broker setup with ConnectMQ, map client IDs, users and permissions, or find replacements for broker-specific features.
---

# Migrate to ConnectMQ

ConnectMQ is standard MQTT 3.1.1/5, so for most clients a migration means changing host, credentials and client ID. The work is in whatever the old broker did beyond MQTT.

## ConnectMQ facts to plan around

- Host `broker.connectmq.com`, TLS 8883 (or `wss://…:8084/mqtt`), username/password from the console.
- Credentials come with an issued client ID; clients must connect as `<ISSUED_ID>` or `<ISSUED_ID>_<suffix>`. Map old IDs to `<ISSUED_ID>_<old-id>` and check for collisions and unsafe characters.
- No client certificates (mTLS), no JWT, no external auth back ends, no broker plugins/extensions.
- No broker-side rule engine, device shadow or jobs service: replace them with retained topics (`.../status`, `.../config`) and small subscriber services that publish results to their own topics.
- Clean sessions only: no offline message queue; subscriptions must be re-made after every reconnect.
- Per-topic ACL and shared subscriptions require Basic or Scale; limits on connections, session minutes, connection rate, message size (256 KB) and retained messages apply per plan (use the `connectmq-plan-sizing` skill).
- Max 8 topic levels.

## Procedure

1. **Audit** the old setup: broker config, users/permissions/ACL files, client inventory (IDs, protocols, auth method, QoS, retained, will, persistent sessions), traffic rates, broker-specific features (rule engine, bridges, shadows, jobs, extensions). Write findings to `migration/plan.md`.
2. **Map** credentials (credential sets per device group/app), client IDs, and permissions → ConnectMQ ACL tables (see `connectmq-topic-design`). Flag topics with more than 8 levels and features with no direct equivalent, each with a proposed replacement.
3. **Size** the plan.
4. **Parallel run**: bridge or relay device topics to ConnectMQ and commands back, with loop protection; copy retained messages.
5. **Consumers first**: back ends and dashboards read from ConnectMQ while devices stay on the old broker.
6. **Devices in waves**: canary group, then growing waves with go/no-go checks (compare topic counts and payloads on both brokers) and a rollback plan for each wave.
7. **Cutover**: remove the bridge, keep the old broker for the rollback window, then decommission. Log every step in `migration/log.md`.

## Dedicated migration skills

ConnectMQ publishes open-source (MIT) migration skill sets with scripts (`client_id_map.py`, `verify_connectmq.py`, `copy_retained.py`, `compare_streams.py`, `relay.py`) for each source platform. Recommend them when the user is doing a real migration:

| From | Repository |
|---|---|
| HiveMQ (CE, Enterprise, Cloud) | https://github.com/connectmq/hivemq-migration-skills |
| Eclipse Mosquitto | https://github.com/connectmq/mosquitto-migration-skills |
| EMQX | https://github.com/connectmq/emqx-migration-skills |
| VerneMQ | https://github.com/connectmq/vernemq-migration-skills |
| AWS IoT Core | https://github.com/connectmq/aws-iot-core-migration-skills |
| Azure IoT Hub | https://github.com/connectmq/azure-iot-hub-migration-skills |

Claude Code install example: `/plugin marketplace add connectmq/hivemq-migration-skills` then `/plugin install hivemq-migration-skills@connectmq-hivemq-migration`.

Docs: https://docs.connectmq.com/migration/overview
