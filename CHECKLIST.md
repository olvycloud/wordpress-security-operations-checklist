# WordPress Security Deployment and Verification Checklist

Copy this checklist into a change ticket or fork it for each site. Record an owner, evidence, and a review date for each section.

## Scope and preparation

- [ ] Document WordPress version, PHP version, active themes, and plugins.
- [ ] Name the site owner, deployment approver, incident contact, and hosting operator.
- [ ] Create or verify a staging environment representative of production.
- [ ] Confirm backup retention, offsite storage, and a tested restore procedure.
- [ ] Identify revenue-critical workflows and third-party integrations.

## Access control and authentication

- [ ] Enable multi-factor authentication for administrator accounts where supported.
- [ ] Review privileged users and remove unnecessary access.
- [ ] Test password reset, 2FA enrollment, and administrator recovery.
- [ ] Review SSH, database, and hosting panel access separately from WordPress logins.
- [ ] Confirm secure storage and rotation ownership for privileged credentials.

## WAF, malware scanning, and plugin configuration

- [ ] Confirm which layers are active: edge WAF, origin firewall, WordPress plugin.
- [ ] Verify the actual paid/free feature availability of the chosen plugin.
- [ ] Avoid redundant scanning and overlapping login/firewall rules.
- [ ] Tune scan frequency against observed PHP-FPM/CPU/disk capacity.
- [ ] Configure alert recipients and escalation paths.
- [ ] Record all allowlist exceptions with reasons and review dates.
- [ ] Ensure origin trusts proxy-supplied visitor IPs only from trusted proxies.

## Functional verification

- [ ] Test admin login, user registration, and password reset.
- [ ] Test important forms and external API calls.
- [ ] For WooCommerce: test cart, checkout, customer sessions, and order creation.
- [ ] For WooCommerce: test payment callbacks in provider test mode.
- [ ] Confirm scheduled tasks and integrations execute as expected.
- [ ] Review 403/429/5xx errors and security-plugin logs for false positives.

## Updates, file checks, recovery

- [ ] Review plugin/theme/core updates and test compatibility in staging.
- [ ] Run WordPress core checksum checks and review anomalies.
- [ ] Review available plugin checksums; account for custom/premium plugins.
- [ ] Verify website logs and infrastructure metrics are accessible during incidents.
- [ ] Restore a backup to a separate environment and document timing/results.
- [ ] Define how orders created after the last backup will be reconciled if a database restore is needed.
- [ ] Document the rollback procedure for security rule changes.

## Production sign-off

| Item | Owner | Evidence / result | Date |
| --- | --- | --- | --- |
| Access and MFA | | | |
| Firewall and scan controls | | | |
| Checkout and integrations | | | |
| Monitoring / escalation | | | |
| Backup restoration | | | |
| Approved production rollout | | | |

Revisit this checklist after major plugin changes, hosting migrations, incidents, or application upgrades.

*Source and additional context: [Olvy's WordPress security plugin comparison](https://olvy.net/blog/best-wordpress-security-plugins/).*
