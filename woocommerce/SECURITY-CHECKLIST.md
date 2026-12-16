# WooCommerce Security Verification Checklist

A practical checklist for reviewing security controls across a WooCommerce store, its WordPress application, payment integrations, and hosting infrastructure.

Use this document during onboarding, security reviews, migrations, and significant production changes. Copy it into your own change record and assign an owner and evidence to each control.

> This checklist is an operational aid. It is not a PCI DSS assessment, compliance certification, penetration test, or guarantee of security. Requirements depend on the store's architecture and payment arrangements.

## 1. Store inventory and ownership

- [ ] Record WordPress, WooCommerce, PHP, database, theme, and extension versions.
- [ ] Inventory active and inactive plugins, themes, custom code, and integrations.
- [ ] Identify payment gateways, webhooks, REST API integrations, tax, shipping, ERP, fulfillment, and email services.
- [ ] Assign owners for application updates, infrastructure maintenance, privileged access, monitoring, backups, and incident response.
- [ ] Maintain a staging environment representative of production.

## 2. Updates and extension supply chain

- [ ] Define routine update reviews and an expedited process for urgent security fixes.
- [ ] Back up database and files before production updates.
- [ ] Test WordPress, WooCommerce, theme, and extension updates in staging.
- [ ] Test customer login, cart, checkout, payment authorization, refunds, emails, scheduled tasks, and integrations after updates.
- [ ] Remove unused and abandoned extensions and themes.
- [ ] Install software only from trusted sources; do not use nulled or pirated software.
- [ ] Track custom code in version control and review security-sensitive changes.

## 3. Accounts and authentication

- [ ] Require MFA for administrators and users with access to sensitive store functions.
- [ ] Use named accounts; eliminate shared and stale accounts.
- [ ] Apply least privilege to shop managers, editors, fulfillment users, developers, and contractors.
- [ ] Review administrator accounts and role changes periodically.
- [ ] Protect hosting panel, DNS, registrar, email, source-control, SSH, and backup accounts with unique credentials and MFA where available.
- [ ] Store secrets in an approved password manager or secrets system.

## 4. REST API keys and webhooks

- [ ] Inventory WooCommerce REST API keys and identify the associated user and integration owner.
- [ ] Grant each key only the required read/write permissions.
- [ ] Revoke unused or exposed API keys; rotate credentials after suspected exposure.
- [ ] Inventory webhooks and verify their destination URLs and event subscriptions.
- [ ] Protect webhook secrets and monitor delivery failures.
- [ ] Investigate unexpected webhook destination changes or repeated delivery errors.

## 5. Checkout and payment security

- [ ] Enforce HTTPS across the entire site and verify certificate renewal.
- [ ] Review payment gateway configuration after updates and before major campaigns.
- [ ] Prefer hosted payment fields, redirects, or tokenization where suitable to reduce direct card-data exposure.
- [ ] Confirm applicable PCI DSS obligations with the payment processor, acquiring bank, or qualified assessor.
- [ ] Keep live card data, secrets, and authentication tokens out of logs, tickets, screenshots, and test data.
- [ ] Test successful and declined payments, refunds, order status changes, and callbacks using approved gateway test mode.
- [ ] Verify that carts, checkout, customer sessions, and personalized pricing are not incorrectly cached.

## 6. WAF and traffic controls

- [ ] Document which controls operate at the edge, web server, and WordPress application layers.
- [ ] Confirm edge filtering blocks malicious traffic before it consumes origin resources where possible.
- [ ] Test rate limits against legitimate shoppers, payment callbacks, REST API routes, and integrations.
- [ ] Configure trusted-proxy handling correctly when using a CDN or reverse proxy.
- [ ] Review allowlists and exceptions; record their purpose and review date.
- [ ] Assign an owner to WAF alerts and false-positive investigation.

## 7. Origin server hardening

- [ ] Restrict administrative access and close services that are not required.
- [ ] Keep operating system, web server, PHP runtime, and database services supported and patched.
- [ ] Review file ownership and permissions; avoid making the whole application tree writable by the web server.
- [ ] Protect WordPress configuration files and application secrets.
- [ ] Restrict database access to required hosts and accounts.
- [ ] Separate sites and credentials where practical to reduce compromise impact.

## 8. Monitoring and incident response

- [ ] Monitor administrator creation, privilege changes, plugin/theme installs, and unexpected file changes.
- [ ] Monitor repeated login failures, WAF events, PHP errors, unusual outbound traffic, and payment/webhook failures.
- [ ] Retain relevant application, web-server, authentication, firewall, and infrastructure logs securely.
- [ ] Define alert recipients, investigation owners, and escalation paths.
- [ ] Document containment, evidence preservation, credential rotation, and customer-impact assessment.
- [ ] Test the incident response and rollback procedures.

## 9. Backups and recovery

- [ ] Back up both the database and site files, including uploads and required configuration.
- [ ] Store backups away from production and restrict access.
- [ ] Define retention based on order volume and recovery requirements.
- [ ] Test restoration to a separate environment.
- [ ] Verify products, orders, customers, media, payment settings, and integrations after restoration.
- [ ] Define acceptable recovery point and recovery time objectives.
- [ ] Document how orders and changes made after the last backup will be reconciled.

## 10. Production verification and sign-off

- [ ] Test browsing, registration, login, cart, coupons, and checkout.
- [ ] Test payment authorization, declined payments, refunds, callbacks, and order notifications.
- [ ] Test REST API integrations, webhooks, scheduled tasks, inventory, and fulfillment workflows.
- [ ] Review application and infrastructure logs after security changes.
- [ ] Confirm backup restoration and incident escalation contacts.
- [ ] Record approval and any accepted exceptions.

| Control | Owner | Evidence / result | Review date |
| --- | --- | --- | --- |
| Updates and staging tests | | | |
| Privileged accounts and MFA | | | |
| API keys and webhooks | | | |
| Checkout and payment tests | | | |
| WAF and origin controls | | | |
| Monitoring and escalation | | | |
| Backup restoration | | | |
| Production approval | | | |

## Official references

- [WooCommerce security best practices](https://developer.woocommerce.com/docs/best-practices/security/security-best-practices)
- [WooCommerce update guidance](https://woocommerce.com/document/how-to-update-woocommerce/)
- [WooCommerce webhooks](https://woocommerce.com/document/webhooks/)
- [WordPress hardening handbook](https://developer.wordpress.org/advanced-administration/security/hardening/)

## Further reading

[Top WooCommerce Security Practices That Protect Sales](https://olvy.net/blog/top-woocommerce-security-practices/) — Olvy.
