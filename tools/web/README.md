# Web client packaging

Run `python3 tools/build_study_web.py --help` from the repository root.
Keep raw exports, generated players and server configuration outside the repository.

- For a local preview, omit `--guarded`. Only this mode supports `--single`.
- With `--guarded`, the web server must verify the session for the player
  and every original `/bits/<digest>.bin` file. Return a separate sign-in
  document to unauthenticated visitors. Protect the session endpoints
  independently and send private responses with `Cache-Control: private, no-store`.
- To add an optional encrypted object host, pass `--guarded --asset-origin https://static.example.test`.
  The flag adds a transport to the player. The server still needs to prepare the
  encrypted objects and gate access to the manifest. Keep the original files protected
  for browsers without support, disconnected edges and damaged downloads.

## Server contract for the optional transport

1. Take the SHA-256 digest of each gzipped part, using lowercase hex.
   Use a fresh 32-byte AES-GCM key for the release and a unique 12-byte IV for
   every object under that key. Authenticate the UTF-8 string `sealed-v1:<digest>`.
2. Store the IV, ciphertext and 16-byte tag consecutively. Use the lowercase
   SHA-256 digest of these combined bytes as the name in `/f/<name>.bin`.
   Serve these objects unchanged, with CORS enabled for the player origin.
   Allow the object host in the player's `connect-src` policy.
3. After verifying a session, serve `/resource-map` as non-cacheable JSON
   containing numeric `version` 1, the base64 encoded key as `secret`, and a
   `files` dictionary mapping each part digest to its encrypted object name
   without the extension. Never expose this response on the object host.
4. Each page load requests a new authorization before reading the encrypted
   cache. The player verifies authentication tags and original hashes. It
   uses the regular session-checked route when a part cannot be obtained.

## Offline checks

```sh
python3 -IB tools/web/test_build_study_web.py
node --test tools/web/sealed_parts.test.mjs
```
