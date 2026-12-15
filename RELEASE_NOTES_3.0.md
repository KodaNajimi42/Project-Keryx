The **Keryx 3.0: Gate Update** adds a privacy-conscious, Discord-native system for controlling image access while preserving Keryx's moderation, modmail, honeypot, and AI features.

### 🛡️ Keryx Gate

#### 📸 Image Access Verification

  * **Automatic Approval:** Members can receive the configured `Image Access` role after meeting every configured Gate requirement.
  * **Account Age:** By default, Discord accounts must be at least two calendar months old.
  * **Server Age:** By default, members must have been in the server for at least two days.
  * **Community Activity:** By default, members need 20 messages observed by Keryx in the main server.
  * **Discord-Native Signals:** Gate checks Rules Screening completion and active Keryx restrictions without using IP, VPN, or external account tracking.

### 👥 Member and Staff Controls

  * **Verify Button:** `/gate-post` creates a restart-safe Image Access verification panel.
  * **Clear Feedback:** Members see the exact requirements they still need to meet, privately.
  * **Staff Review:** Added `/gate-status`, `/gate-approve`, `/gate-deny`, and `/gate-revoke`.
  * **Private Audit Logs:** Automatic approvals and staff decisions are sent to the configured Gate log channel without creating accidental mentions.

### 🔐 Privacy by Design

  * **No Message Content:** Gate stores only a Discord user ID, numeric message count, status, staff-entered reason, and update time.
  * **No IP or VPN Detection:** Keryx Gate does not collect network addresses, use external account-tracking services, or automatically ban members based on a risk score.
  * **Retention Controls:** Inactive unverified and pending Gate records are deleted after 365 days by default. Approved and denied decisions remain until staff replace them.
  * **Policy Update:** Updated the public Privacy Policy to disclose Gate processing and retention.

### 🧪 Reliability

  * Added tests for calendar-month account age, all eligibility requirements, durable staff decisions, and pending-record cleanup.
  * Added safe configuration defaults; Gate stays disabled until explicitly configured and enabled.

-----

**Full Changelog:** https://github.com/KodaNajimi42/Project-Keryx/compare/2.0.2...3.0.0
