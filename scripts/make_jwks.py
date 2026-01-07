
#!/usr/bin/env python3
import argparse, json, base64, hashlib
try:
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import rsa
    from cryptography.hazmat.backends import default_backend
    CRYPTO = True
except Exception:
    CRYPTO = False


def b64url(b: bytes) -> str:
    import base64
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode("ascii")


def write_jwks(public_pem_bytes: bytes, outfile: str):
    if not CRYPTO:
        raise SystemExit("cryptography library required for PEM parsing")
    pubkey = serialization.load_pem_public_key(public_pem_bytes, backend=default_backend())
    numbers = pubkey.public_numbers()
    n = numbers.n
    e = numbers.e
    der = pubkey.public_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    kid = b64url(hashlib.sha256(der).digest())
    def i2b(i):
        return i.to_bytes((i.bit_length()+7)//8, 'big')
    jwk = {
        "kty": "RSA",
        "use": "sig",
        "alg": "RS384",
        "kid": kid,
        "n": b64url(i2b(n)),
        "e": b64url(i2b(e)),
    }
    jwks = {"keys": [jwk]}
    with open(outfile, "w") as f:
        json.dump(jwks, f, indent=2)
    print(f"Wrote JWKS to {outfile} with kid={kid}")


def generate(outfile: str):
    if not CRYPTO:
        raise SystemExit("cryptography library required for key generation")
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    pub = key.public_key()
    der = pub.public_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    kid = b64url(hashlib.sha256(der).digest())
    nums = pub.public_numbers()
    def i2b(i):
        return i.to_bytes((i.bit_length()+7)//8, 'big')
    jwk = {
        "kty": "RSA",
        "use": "sig",
        "alg": "RS384",
        "kid": kid,
        "n": b64url(i2b(nums.n)),
        "e": b64url(i2b(nums.e)),
    }
    jwks = {"keys": [jwk]}
    with open(outfile, "w") as f:
        json.dump(jwks, f, indent=2)
    print(f"Generated JWKS to {outfile} with kid={kid}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Create JWKS from a PEM public key or generate new")
    ap.add_argument("pem", nargs="?", help="Path to PEM public key")
    ap.add_argument("outfile", nargs="?", default=".well-known/jwks.json", help="Output JWKS path")
    ap.add_argument("--generate", action="store_true", help="Generate a new RSA key and JWKS (no input PEM)")
    args = ap.parse_args()

    if args.generate:
        generate(args.outfile)
    else:
        if not args.pem:
            ap.error("Provide PEM path or use --generate")
        with open(args.pem, "rb") as f:
            write_jwks(f.read(), args.outfile)
