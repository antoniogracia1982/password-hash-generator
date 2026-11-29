# Password Hash Generator

A lightweight, local Python command-line utility for generating and verifying WordPress 6.8+ bcrypt password hashes. It produces values compatible with the default `user_pass` format introduced in WordPress 6.8.

```bash
git clone https://github.com/antoniogracia1982/password-hash-generator.git
cd password-hash-generator
```

## Features

- WordPress-compatible `$wp$2y$10$...` password hashes.
- HMAC-SHA-384 pre-hashing and bcrypt with a randomly generated salt.
- Hidden password entry and confirmation.
- Local hash verification before displaying the result.
- UTF-8 password support, including passwords longer than bcrypt's native 72-byte limit.
- Windows launcher with an isolated Python virtual environment.
- Automated tests, including optional PHP interoperability checks.

## Requirements

- Python 3.10 or later
- `bcrypt` (installed from `requirements.txt`)
- Windows for the optional batch launcher; the Python utility also runs on Linux and macOS
- PHP CLI (optional, for interoperability tests only)

## Quick start on Windows

1. Download or clone this repository and extract it if necessary.
2. Double-click `launch.bat`.
3. Approve the dependency installation when prompted on first use.
4. Enter and confirm your password in the terminal.
5. Copy the complete generated hash.

The launcher creates a `.venv` directory and installs dependencies locally rather than modifying the global Python environment.

## Manual installation

From the repository directory, create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows (Command Prompt):

```bat
.venv\Scripts\activate.bat
```

Or on Linux/macOS (use `python3` when creating the environment if needed):

```bash
source .venv/bin/activate
```

Install dependencies and run the utility:

```bash
python -m pip install -r requirements.txt
python password_hash_generator.py
```

## How it works

1. The password is encoded as UTF-8.
2. HMAC-SHA-384 is calculated using the WordPress domain-separation key `wp-sha384`.
3. The resulting 48-byte digest is Base64-encoded to 64 bytes.
4. bcrypt hashes the encoded digest with cost factor 10 and a random salt.
5. The hash is formatted as `$wp$2y$10$...` and verified against the original password before display.

The complete output is 63 characters long. The same password generates a different hash on each run because bcrypt uses a random salt. The cost factor is explicitly set to 10 to match the original utility; WordPress installations may use different cost settings or hashing algorithms and may rehash passwords according to their configuration.

The utility rejects empty passwords, input exceeding 4096 UTF-8 bytes, and leading or trailing characters removed by PHP's `trim()` function. The last restriction avoids ambiguity between WordPress's hashing and verification paths.

## WordPress integration

Use this tool only for WordPress installations and accounts you own or are authorized to administer. It is intended for development, migrations, and controlled password recovery scenarios.

Prefer WordPress's built-in password reset process or its supported administrative tools. If direct database maintenance is necessary, back up the database first, confirm the correct user and table prefix (commonly `wp_users`), and replace only that user's `user_pass` value with the complete generated hash. A direct database edit bypasses normal WordPress password-change hooks and may require separate cache and session handling.

This utility does not connect to a WordPress site or database, manage accounts, or implement legacy phpass hashes. It targets WordPress 6.8+ installations using the default bcrypt-based scheme; custom authentication plugins may behave differently.

## Tests

```bash
python -m unittest discover -s tests -v
```

The tests cover hash format, correct and incorrect passwords, random salts, Unicode, long passwords, malformed hashes, invalid input, and interoperability with PHP's `password_hash()` and `password_verify()`. The PHP test is skipped automatically when PHP CLI is unavailable.

## Project structure

```text
password-hash-generator/
├── password_hash_generator.py
├── launch.bat
├── requirements.txt
├── tests/
│   └── test_hash.py
├── .gitignore
└── README.md
```

## Security considerations

Passwords are entered through a hidden terminal prompt, processed in memory, and not intentionally written to disk or transmitted by the application. Dependency installation may require internet access. Treat generated hashes as sensitive data; do not commit actual passwords or password hashes to version control. This utility is not affiliated with WordPress.

## References

- [WordPress 6.8 bcrypt password hashing](https://make.wordpress.org/core/2025/02/17/wordpress-6-8-will-use-bcrypt-for-password-hashing/)
- [WordPress `wp_hash_password()`](https://developer.wordpress.org/reference/functions/wp_hash_password/)
- [WordPress `wp_check_password()`](https://developer.wordpress.org/reference/functions/wp_check_password/)
- [Python bcrypt](https://pypi.org/project/bcrypt/)
