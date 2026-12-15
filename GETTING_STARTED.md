# Getting Started

This guide walks through downloading and running the WordPress Security Operations Checklist on an authorized WordPress site.

## 1. Download the toolkit

For normal use, download the ZIP archive from the repository's [Releases page](https://github.com/olvycloud/wordpress-security-operations-checklist/releases) and extract it outside the website's document root.

Alternatively, clone the repository:

```bash
git clone https://github.com/olvycloud/wordpress-security-operations-checklist.git
cd wordpress-security-operations-checklist
```

For production use, prefer a published release over an unreleased development branch.

## 2. Check prerequisites

The snapshot requires:

- Bash.
- Python 3.
- PHP CLI (required by WP-CLI).
- WP-CLI.
- A Unix account that can access the WordPress installation and its database.

Check that the commands are available:

```bash
bash --version
python3 --version
php --version
wp --info
wp cli version
```

The PHP CLI version and configuration used by WP-CLI can differ from the PHP version used by the web server. Check `wp --info` to see which PHP binary WP-CLI uses.

### Install WP-CLI if needed

Follow the [official WP-CLI installation guide](https://make.wordpress.org/cli/handbook/guides/installing/). The recommended method uses the official PHAR build. The current WP-CLI release requires PHP 7.2.24 or later; check the requirements for the specific WP-CLI release you install.

A typical system-wide PHAR installation on Linux, with GPG signature verification, is:

```bash
# Download the PHAR and its detached signature.
curl -O https://raw.githubusercontent.com/wp-cli/builds/gh-pages/phar/wp-cli.phar
curl -O https://raw.githubusercontent.com/wp-cli/builds/gh-pages/phar/wp-cli.phar.asc

# Import the WP-CLI release signing key.
curl -L https://raw.githubusercontent.com/wp-cli/builds/gh-pages/wp-cli.pgp | gpg --import

# Verify the imported key fingerprint against the official WP-CLI documentation:
# 63AF 7AA1 5067 C056 16FD DD88 A3A2 E8F2 26F0 BC06
gpg --list-keys --with-fingerprint releases@wp-cli.org

# Continue only after confirming the fingerprint, then verify the PHAR signature.
gpg --verify wp-cli.phar.asc wp-cli.phar

# Test the verified PHAR, then install it.
php wp-cli.phar --info
chmod +x wp-cli.phar
sudo mv wp-cli.phar /usr/local/bin/wp

wp --info
wp cli version
```

The `sudo mv` command requires administrator access. If you do not have it, use the per-user or package-manager method documented by WP-CLI. The `wp` command must be available in the site's user's `PATH`. See the [official download verification guide](https://make.wordpress.org/cli/handbook/guides/verifying-downloads/) for alternative checksum verification and further details.

## 3. Find the WordPress root

Identify the absolute path to the WordPress installation. It is the directory containing WordPress core files such as `wp-load.php` and `wp-includes/version.php`.

For example:

```bash
ls -l /var/www/example.com/public/wp-load.php
```

Use the actual path for your site; the example path is illustrative.

## 4. Run the basic diagnostic

Run the snapshot as the WordPress site's Unix account, **not as root**:

```bash
bash scripts/wp-security-snapshot.sh /var/www/example.com/public
```

The default output is a human-readable report. The script does not update, disable, delete, repair, or clean up WordPress components.

## 5. Review the report and exit code

Review the core integrity result, plugin and theme inventories, plugin integrity table, any findings, and the final summary.

The process exit codes are:

| Exit code | Meaning |
| --- | --- |
| `0` | No actionable findings among completed checks. This is not a security guarantee. |
| `1` | Findings require review. |
| `2` | Invalid arguments, incomplete verification, or execution errors. |

Capture the exit code immediately after the scan:

```bash
bash scripts/wp-security-snapshot.sh /var/www/example.com/public
scan_exit=$?
printf 'Snapshot exit code: %s\n' "$scan_exit"
```

Do not treat an exit code of zero as proof that the site is secure. Read the report and understand the coverage limitations.

## 6. Configure exceptions only when justified

Custom or intentionally modified plugins may not match WordPress.org checksums. You can exclude specific plugin slugs from checksum verification:

```bash
bash scripts/wp-security-snapshot.sh /var/www/example.com/public \
  --exclude-checksums=custom-plugin,another-custom-plugin
```

Update exclusions are separate. Use them only when an update is intentionally frozen:

```bash
bash scripts/wp-security-snapshot.sh /var/www/example.com/public \
  --exclude-checksums=custom-plugin \
  --exclude-updates=frozen-plugin
```

An excluded plugin remains visible in the inventory and is reported as `EXCLUDED`. Checksum exclusions mean the plugin was not verified. Keep the reason for each exception in your private operational records and review exceptions periodically. Unknown plugin slugs cause an incomplete result.

## 7. Save a report (optional)

Text is the default format. For a machine-readable report, use `--format=json`:

```bash
umask 077
mkdir -p "$HOME/security-reports"
chmod 700 "$HOME/security-reports"

bash scripts/wp-security-snapshot.sh /var/www/example.com/public \
  --format=json \
  > "$HOME/security-reports/site-snapshot.json" \
  2> "$HOME/security-reports/site-snapshot-errors.log"
scan_exit=$?

python3 -m json.tool "$HOME/security-reports/site-snapshot.json" > /dev/null
json_exit=$?

printf 'Snapshot exit: %s; JSON syntax check: %s\n' "$scan_exit" "$json_exit"
```

A valid JSON document does not necessarily mean the scan succeeded; review both exit codes and the separate error log. Reports may contain sensitive site inventory and paths. Store them outside the web root, restrict permissions, and do not commit them to Git.

See the README's [private operational report guidance](README.md#saving-private-operational-reports) for timestamped text logging and retention considerations.

## 8. Use the accompanying checklist

Use [CHECKLIST.md](CHECKLIST.md) to review broader operational controls. The snapshot covers only a subset of WordPress diagnostics; it does not assess host firewalls, SSH, TLS configuration, backups, user MFA enforcement, or application business logic.

## Important limitations

- A checksum mismatch is a finding to investigate, not proof of malware.
- WordPress.org checksum coverage does not include every premium or custom plugin.
- Must-use plugins and drop-ins are inventoried but are not checksum-verified by this version.
- Update availability depends on WP-CLI and WordPress update metadata and may be stale or incomplete.
- WP-CLI loads site configuration and may load must-use plugins even when regular plugins and themes are skipped. Some update queries may refresh WordPress metadata caches.
- The script is diagnostic-only; it is not a malware scanner, forensic tool, remediation utility, or security certification.
