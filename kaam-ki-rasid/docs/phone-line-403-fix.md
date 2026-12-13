# Twilio's "403 bad signature" on the phone line: what was wrong, and how to fix it (version 1.4.1, 8 Dec 2026)

Signature checking stays on for every Twilio webhook. Nothing here logs or prints your token, phone numbers or form values.

## What was wrong

There were two kinds of cause. Version 1.4.1 fixes the first kind in code. For the second, it tells you which one you have.

**1. Code (fixed in 1.4.1).** Twilio signs the exact Voice URL saved for your number. V4 rebuilt that URL from one guess and refused real calls in these cases:

- The public address in Settings was an older tunnel. Settings won over `PUBLIC_URL`, so a correct `PUBLIC_URL` in `.env` was never tried.
- No X-Forwarded-Proto header reached the app. Inside Docker the app itself only sees `http`.
- A proxy rewrote the Host header.
- The Voice URL was saved with `http://` but the request arrived over https.

There were also problems on the reply path:

- A Voice URL saved with a slash at the end (`/phone/voice/`) got a 405.
- Sarvam's voice files (`PHONE_TTS=sarvam`, and Odia) pointed at the old tunnel address in Settings, which Twilio can't reach.
- A junk signature header crashed the check with a 500.

All of these are fixed. 1.4.1 tries every address the request could have come in on and accepts the one Twilio's signature matches. It also answers on the address Twilio actually called.

**2. The token (only you can fix this).** Twilio signs every call with the primary Auth Token of the account that owns the number. Every real call gets a 403 if the app has anything else:

- a secondary token
- an API key secret
- a token from another Twilio account
- a token set in the terminal: Docker Compose uses it instead of `.env`
- an old token in a container that was only restarted after `.env` changed (`docker compose restart` keeps the old value)

Meanwhile a test signed with the app's own token still passes, which matches what you saw. The checker in step 7 tells you in one line whether this is your case.

## Steps (about 10 minutes; no call needed until step 8)

> **Version 1.5.0** (`kaam-ki-rasid-final-v5.zip`, 9 Dec) has this fix too. Use that zip in step 2. It adds one shortcut for step 6, `twilio_check.py --fix`, and ends a trial call politely before Twilio's 10-step cut-off.

1. **Stop V4.** In the V4 folder, run `docker compose down`. Don't add `-v`, so your receipts are kept.
2. **Unzip 1.4.1** (`kaam-ki-rasid-final-v4.1.zip`) into a new folder. Copy your `.env` from the V4 folder into the new `kaam-ki-rasid` folder, next to `docker-compose.yml`.
3. **Put the right token in `.env`.**
   - Open the Twilio Console home page. Under **Account Info**, click **Show** next to **Auth Token** and copy it.
   - In `.env`, set `TWILIO_AUTH_TOKEN=` followed by the token, with no quotes and no spaces. It is 32 characters, 0-9 and a-f.
   - On the trial, leave `TWILIO_ACCOUNT_SID` empty.
4. **Clear any token set in your terminal**, so Compose reads `.env`:
   - PowerShell: `Remove-Item Env:TWILIO_AUTH_TOKEN -ErrorAction SilentlyContinue`
   - Mac, Linux or Git Bash: `unset TWILIO_AUTH_TOKEN`
   - If you ever set it in Windows' System Properties > Environment Variables, delete it there and open a new terminal.
5. **Build and start 1.4.1:** `docker compose up -d --build --force-recreate`. Use `--build` so V4's old image isn't reused. Then `docker compose logs app --tail 20` should show `Phone line: Twilio` and no warning about `TWILIO_AUTH_TOKEN`.
6. **Start the tunnel and point Twilio at it.**
   - Run `cloudflared tunnel --url http://localhost:8080` and keep that window open. Copy the `https://….trycloudflare.com` address it prints.
   - In the Twilio Console, go to Phone Numbers > Active numbers and click your number. Under Voice configuration, set **A call comes in** to Webhook, `https://<that address>/phone/voice?lang=hi`, **HTTP POST**, and save.
   - Or, from 1.5.0: `docker compose exec app python tools/twilio_check.py --fix https://<that address>` sets the same Voice URL and the status callback for you. It asks for the Account SID, shows what will change and waits for you to type `yes`.
   - Optional: set **Call status changes** to `https://<that address>/phone/status`.
   - In the app's Settings, paste the same address into Public address, for the QR codes.
7. **Check everything without a call:** `docker compose exec app python tools/twilio_check.py`.
   - Paste the Auth Token when asked. It stays hidden.
   - Then paste the Account SID, shown next to it.
   - The checker compares the app's token with the Console's, reads your number's Voice URL from Twilio (read-only), and sends one request signed exactly like Twilio's through the tunnel.
   - Fix what it lists, in order, until it says **All clear**.
   - If Git Bash says "not a TTY", run the command from PowerShell.
8. **Call the number** from your verified mobile. After the trial message, press any key. You should hear "नमस्ते, मैं काम की रसीद हूँ…".
9. **If Twilio still says "an application error has occurred"**, run `docker compose logs app --tail 40` and find the line starting with **Twilio webhook refused**. It lists the URLs the app checked and the form field names, and holds no secrets.
   - If your Voice URL is in that list, the token is the cause: go back to steps 3 to 5.
   - If it isn't, the Voice URL saved in Twilio differs from the address the call came in on. Copy it again exactly.

Every time cloudflared restarts, its address changes. Redo step 6 each time, in both Twilio and Settings (from 1.5.0, `twilio_check.py --fix` does the Twilio part).

If you keep a saved Docker image for the venue (`docker save kaam-ki-rasid:local -o kkr-image.tar`), save it again after step 5. The old file holds V4.

## What changed in the code

- `backend/app/main.py`: the URL Twilio signed is found among the Host and X-Forwarded-Host headers (https and http) and the public addresses in Settings and `PUBLIC_URL`. TwiML uses the address Twilio called. The log line for a refused webhook. Routes for `/phone/voice/` and `/phone/status/`. A start-up warning for a token that can't be an Auth Token.
- `backend/app/phone.py`: `signature_match()` returns which URL matched and compares bytes. `token_problem()` checks the token's shape without repeating it.
- `backend/tools/twilio_check.py` (new): the check in step 7.
- `backend/tools/phone_sim.py`: runs inside the container, takes `--lang`, and no longer suggests setting the token in the terminal.
- `backend/tests/test_phone.py`: 15 new tests, 8 of which fail on V4. One date-dependent Odia test is fixed: it failed from 8 to 29 December. 318 tests pass.

## How it was tested, and what wasn't

- 318 tests pass from a fresh unzip, on Python 3.12 and 3.13.
- The app's and the checker's signatures match Twilio's own Python library (`RequestValidator`) on 3,000 random requests, and a wrong token was never accepted.
- The Docker image was built from this zip and sent requests the way a Cloudflare tunnel delivers them (Host kept, `X-Forwarded-Proto: https`, the request coming from Docker's network): 200 for the normal case, without X-Forwarded-Proto, and with a trailing slash; 403 with a wrong token.
- A whole Hindi phone call (6 webhooks) made a receipt.
- The checker ran inside the container.
- The logs held no token or phone number.
- **Not tested:** a real Twilio call and a real Cloudflare tunnel, because there is no Twilio account or tunnel here. The checker's Twilio lookup was tested against a stand-in for Twilio's API.
