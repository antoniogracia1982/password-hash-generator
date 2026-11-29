import base64
import getpass
import hashlib
import hmac
import re
import sys
import warnings

try:
    import bcrypt
except ImportError:
    bcrypt = None

BCRYPT_COST = 10
MAX_PASSWORD_BYTES = 4096
WP_HMAC_KEY = b"wp-sha384"
PHP_TRIM_CHARS = " \t\n\r\x00\x0b"
HASH_PATTERN = re.compile(r"\$wp\$2[by]\$(?:0[4-9]|[12][0-9]|3[01])\$[./A-Za-z0-9]{53}")


def prehash(password):
    return base64.b64encode(
        hmac.digest(WP_HMAC_KEY, password.encode("utf-8"), hashlib.sha384)
    )


def generate_hash(password):
    if not password:
        raise ValueError("Password cannot be empty.")
    if password != password.strip(PHP_TRIM_CHARS):
        raise ValueError("Password cannot start or end with whitespace or NUL.")
    if len(password.encode("utf-8")) > MAX_PASSWORD_BYTES:
        raise ValueError("Password exceeds the 4096-byte WordPress limit.")
    if bcrypt is None:
        raise RuntimeError("Install bcrypt with: python -m pip install -r requirements.txt")

    result = bcrypt.hashpw(prehash(password), bcrypt.gensalt(rounds=BCRYPT_COST))
    return "$wp$2y$" + result.decode("ascii")[4:]


def verify_hash(password, password_hash):
    if not HASH_PATTERN.fullmatch(password_hash):
        return False
    if len(password.encode("utf-8")) > MAX_PASSWORD_BYTES:
        return False
    if bcrypt is None:
        raise RuntimeError("Install bcrypt with: python -m pip install -r requirements.txt")

    bcrypt_hash = "$2b$" + password_hash[7:]
    try:
        return bcrypt.checkpw(prehash(password), bcrypt_hash.encode("ascii"))
    except ValueError:
        return False


def main():
    if bcrypt is None:
        print("Install dependencies with: python -m pip install -r requirements.txt", file=sys.stderr)
        return 1

    print("Password Hash Generator")
    print("Input is hidden. No passwords are saved by this application.\n")

    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", getpass.GetPassWarning)
            password = getpass.getpass("Password: ")
            confirmation = getpass.getpass("Confirm password: ")

        if password != confirmation:
            raise ValueError("Passwords do not match.")

        password_hash = generate_hash(password)
        if not verify_hash(password, password_hash):
            raise RuntimeError("Internal hash verification failed.")

    except (EOFError, KeyboardInterrupt):
        print("\nOperation cancelled.", file=sys.stderr)
        return 1
    except getpass.GetPassWarning:
        print("A terminal with hidden password input is required.", file=sys.stderr)
        return 1
    except (ValueError, RuntimeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print("\nWordPress user_pass value:")
    print(password_hash)
    print("\nHash verification: successful.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
