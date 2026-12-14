# WordPress Security Operations Checklist

A practical, vendor-neutral resource for reviewing WordPress security controls without confusing plugin features with infrastructure security or incident-response readiness.

Designed for WordPress and WooCommerce site owners, agencies, and operations teams. Maintained as a public engineering reference by **Olvy**.

## What this repository provides

- [`CHECKLIST.md`](CHECKLIST.md): a reusable deployment and verification checklist.
- [`scripts/wp-security-snapshot.sh`](scripts/wp-security-snapshot.sh): a **read-only** WP-CLI snapshot of core/plugin/theme versions, available updates, checksums, and scheduled tasks.

The snapshot script does **not** make WordPress changes, disable plugins, update software, or run malware cleanup. It does contact WordPress.org for some checks and should be used with the website owner's authorization. Its output may reveal installed components and versions; do not publish customer reports without review.

## Quick start

1. Copy `CHECKLIST.md` into the site's change record and assign owners to the controls.
2. Test security changes in staging, including checkout, payment callbacks, and login recovery.
3. Run the snapshot as the WordPress site's Unix account, **not as root**:

```bash
chmod +x scripts/wp-security-snapshot.sh
./scripts/wp-security-snapshot.sh /var/www/example.com/public
```

The argument is the absolute directory containing `wp-config.php` or the appropriate WordPress root; modify it for your installation. WP-CLI must already be installed and able to access the website's database.

If you need to save the output, redirect it to a restricted location and protect it as operational information.

## How to interpret results

- A checksum mismatch is a finding requiring investigation, not automatic proof of malware.
- Premium and custom plugins may not have WordPress.org checksums.
- Plugin update availability does not necessarily mean a release is compatible with every theme or integration; test first.
- The snapshot covers only a subset of security. It does not evaluate SSH, firewall policies, TLS settings, backups, user MFA enforcement, or application business logic.
- Because the script asks WP-CLI to skip plugins/themes, some plugin-provided runtime data may not appear in command output.

## Security model

Think in layers: edge filtering, origin/network security, Linux/PHP hardening, WordPress access controls, vulnerability monitoring, backups, and a documented incident response process.

Never rely on a plugin as a substitute for server maintenance or assume a high number of blocked requests demonstrates comprehensive security.

## Further reading

Olvy's comparison of five tools: [Best WordPress Security Plugins for Serious Sites](https://olvy.net/blog/best-wordpress-security-plugins/).

Official reference docs:

- [WP-CLI plugin list](https://developer.wordpress.org/cli/commands/plugin/list/)
- [WP-CLI core checksums](https://developer.wordpress.org/cli/commands/core/verify-checksums/)
- [WP-CLI plugin checksums](https://developer.wordpress.org/cli/commands/plugin/verify-checksums/)

## Scope and contributions

This repository is a checklist and a diagnostic aid, **not a security scanner, compliance certification, or guarantee of safety**. Production changes require local review and authorization.

Contributions that improve accuracy, portability, or verification guidance are welcome. Do not include production credentials, client names, proprietary logs, or personal data in issues or pull requests.

**License:** Choose and add an appropriate license before publishing if you want to permit third-party reuse. No license has been assigned in this package.
