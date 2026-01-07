# Epic JWKS Site

This repository hosts a public JWKS at `https://<your-gh-username>.github.io/<repo>/.well-known/jwks.json` for use with an Epic **Backend System** app.

- **Client ID**: `4cef57f7-4760-42b1-bfef-6f7c4af9c637`
- **JWKS URL** (after enabling GitHub Pages): `https://<your-gh-username>.github.io/<repo>/.well-known/jwks.json`

## What’s included

- `.well-known/jwks.json` — JSON Web Key Set (JWKS) containing your RSA public key
- `keys/private_key.pem` — RSA private key (for testing only; replace in production)
- `keys/public_key.pem` — RSA public key
- `scripts/make_jwks.py` — script to regenerate `jwks.json` from a PEM key
- `.nojekyll` — ensures GitHub Pages serves `.well-known/` correctly
- `index.html` — simple landing page with a link to the JWKS

## Regenerate keys (recommended)

For **production**, generate your own keys and update the JWKS:

### Using OpenSSL (outside of this repo)
```bash
# Generate private key (RSA 2048)
openssl genrsa -out keys/private_key.pem 2048
# Export public key (X.509)
openssl req -new -x509 -key keys/private_key.pem -out keys/public_key.pem -subj '/CN=epic-backend'
```
Then run the script:
```bash
python3 scripts/make_jwks.py keys/public_key.pem .well-known/jwks.json
```

### Using Python cryptography (inside a virtualenv)
```bash
python3 scripts/make_jwks.py --generate .well-known/jwks.json
```

## Publish with GitHub Pages
1. Create a new GitHub repository and push these files.
2. In **Settings → Pages**, select the `main` branch and `/ (root)` as the source.
3. Your site will be live at `https://<your-gh-username>.github.io/<repo>/`.
4. Configure Epic with the JWKS URL: `https://<your-gh-username>.github.io/<repo>/.well-known/jwks.json`.

## Epic token request
Use the private key to sign a JWT (header `alg=RS384`, include `kid` from the JWKS), and POST to Epic’s token endpoint:

```
POST https://fhir.epic.com/interconnect-fhir-oauth/oauth2/token
Content-Type: application/x-www-form-urlencoded

grant_type=client_credentials&
client_assertion_type=urn:ietf:params:oauth:client-assertion-type:jwt-bearer&
client_assertion=<your-signed-jwt>
```

## Notes
- Keep separate keys for **non-production** and **production**.
- Rotate keys by publishing a new JWK with a new `kid`, then start signing with the new key.
- Ensure the JWKS URL is **HTTPS**, public, and stable.

