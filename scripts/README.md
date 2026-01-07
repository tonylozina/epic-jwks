# Scripts

- `make_jwks.py`: Convert a PEM public key to JWKS, or generate a new JWKS with `--generate`.

Usage:
```bash
python3 scripts/make_jwks.py keys/public_key.pem .well-known/jwks.json
# or
python3 scripts/make_jwks.py --generate .well-known/jwks.json
```
