# 🛡️ Keryx 3.0: Gate Update

Keryx Gate is here.

This update adds a new, privacy-conscious way to unlock image access in the server. Members can use the Gate panel to verify once they meet the community's requirements:

- Discord account at least **2 months** old
- In the server for at least **2 days**
- At least **20 messages** sent in the server after Gate is enabled
- Discord Rules Screening completed
- No active Keryx restriction

Eligible members receive the **Image Access** role automatically. If someone is not ready yet, Keryx privately explains exactly what requirement remains.

## Staff tools

- `/gate-post` — Post the verification panel
- `/gate-status` — Review a member's Gate status
- `/gate-approve` — Manually grant Image Access
- `/gate-deny` — Deny an access request
- `/gate-revoke` — Remove Image Access

## Privacy first

Keryx Gate does not read or store message content for verification. It stores only a numeric activity count, the member's Gate status, and any staff decision reason. It also does not use IP addresses, VPN detection, or third-party alt-tracking services.

This is the first step in making Keryx a more privacy-focused moderation bot: keeping durable data minimal and using short-lived, in-memory moderation detail where possible.
