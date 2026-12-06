# Study Hub

## Neon Postgres

This checkout is linked to Neon project `long-term-01196230`, branch `production`, in organization `org-nameless-bread-68147064`. `neon.ts` declares the Postgres-only policy; Django continues to provide sign-up, login, and sessions.

Install Python dependencies with `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` and Node tooling dependencies with `npm ci`. `neon deploy` applies the policy and refreshes the ignored `.env.local`. The application loads `.env.local`, then `.env`, without overwriting variables supplied by the hosting environment. `.env.example` documents the required variables without credentials.

Django uses Psycopg 3 and TLS for Postgres. Normal requests use pooled `DATABASE_URL`, with persistent connections and server-side cursors disabled for transaction pooling. Migration commands prefer direct `DATABASE_URL_UNPOOLED`. If no database URL is configured, local SQLite remains available. SQLite users are not automatically copied into Neon.

```powershell
npm run build
.\.venv\Scripts\python.exe manage.py test --settings=config.test_settings
.\.venv\Scripts\python.exe manage.py migrate --plan
.\.venv\Scripts\python.exe manage.py migrate --noinput
$env:DJANGO_DEBUG = 'True'
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8001
```

`npm run build` runs Django's system checks and builds the static assets. Automated tests explicitly use an isolated in-memory SQLite database. Test migrations on a temporary Neon branch before production. In a second terminal, run `.\.venv\Scripts\python.exe scripts/verify_neon.py http://127.0.0.1:8001` to exercise real HTTP sign-up, login, username display and logout, confirm database persistence in Neon, and check the Science and Solar System routes. This check creates and removes one uniquely named test account and its session.

For Vercel, supply `DATABASE_URL`, `DATABASE_URL_UNPOOLED`, and a stable random `DJANGO_SECRET_KEY` through project environment settings. Keep `DJANGO_DEBUG=False`, configure your allowed hosts, and apply migrations separately before serving traffic. `neon deploy` deploys Neon configuration; it does not publish the Django website or set Vercel's environment variables.

## Space Missions and Mission Control AI

The **English** and **Mathematics** course pages link to individual topic
lessons. Read the short walkthrough, complete the hands-on activity and pass
the checkpoint to unlock that topic’s arcade game. Tap or click a target, or
press 1–3 while playing. The countdown and target motion are optional, and sound
starts muted. Topic progress, stars and high scores are saved in this browser.

Open **Space Missions** on the home page to start a mission. Finish the briefing,
interact with the lab, and pass the field log to unlock the game. Get at least
two of three rounds right to earn the badge. Players can turn off the countdown
before starting. Progress, badges and high scores are saved in the current
browser, and are independent of the account's Daily Timetable.

The tutor's same-origin Django endpoint is `/api/chat`. It uses built-in practice
replies without credentials. To enable live replies for signed-in learners, add
the following server-side values in your ignored `.env.local` for local development
or in Vercel's project environment variables for production, then redeploy.

- Set `OPENAI_API_KEY` and optionally `MISSION_AI_MODEL` (defaults to `gpt-4.1-mini`).
- For an existing Neon AI Gateway, set `NEON_AI_GATEWAY_BASE_URL` to the bare branch
  gateway URL, `NEON_AI_GATEWAY_TOKEN` to the token, and `MISSION_AI_MODEL` to an
  enabled model ID from your gateway. Leave `OPENAI_API_KEY` unset to use Neon.

The tutor uses a timeout and falls back to practice replies if the provider is
unavailable. Live messages send the selected topic and up to three recent turns
to the configured provider. The Django cache limit is per running process.
Use a provider budget or a shared rate limit for an installation with multiple
workers.

Provider documentation is available from [OpenAI](https://platform.openai.com/docs/api-reference/chat)
and [Neon](https://neon.com/docs/ai-gateway).

## Home page features

Home and Science also include a four-image NASA photo journal with longer captions, observation prompts, source credits and links to open each image. Photos are stored locally in `learning/static/learning/photos/`; `SOURCES.md` records their provenance. Descriptions distinguish individual photographs from mosaics and reconstructed views.

The refreshed home page keeps the student account flow and subject information, with a space-themed Solar System launch card, textured planets, and animated orbits. The Science page also includes a direct explorer launch button.

- **Discovery questions:** choose **Another spark** to cycle through study prompts.
- **Focus timer:** choose 5, 15, or 25 minutes, then start, pause, resume, or reset. The timer uses elapsed clock time so switching browser tabs does not slow it down. Refreshing the page resets it; sessions are not saved to an account.
- The layout adapts to smaller screens, controls support keyboard focus, and decorative animation respects reduced-motion preferences. Existing navigation and account forms work without JavaScript; the timer appears only when JavaScript is available.

The visual refresh is in `learning/static/learning/refresh.css`, and the optional interactions are in `learning/static/learning/hub.js`.

## Run Django locally

From the repository root in PowerShell:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
$env:DJANGO_DEBUG = 'True'
.\.venv\Scripts\python.exe manage.py runserver
```

If `.venv` does not exist, create it first with `py -m venv .venv`.
Open **http://127.0.0.1:8000/**. The static Solar Atlas server below does not run Django authentication.

## Student accounts

- `/accounts/signup/` uses Django's `UserCreationForm` to validate usernames and matching passwords, apply the configured password validators, and save hashed passwords. Successful registration redirects to login.
- `/accounts/login/` uses Django's `LoginView` and its authentication form. Successful login redirects home, or to a safe local `next` destination.
- `/accounts/logout/` uses Django's `LogoutView`, reached through a CSRF-protected POST button. Logout clears the session and redirects home.
- `learning/urls.py` registers these named routes; `learning/views.py` adds the sign-up view. `config/settings.py` defines the login URL and login/logout destinations.
- `learning/templates/registration/` contains the login and sign-up forms, including field errors, password guidance, and CSRF tokens. The shared base template switches between account links and the logout button. The home template displays the signed-in student's username using Django's existing authentication context processor. The stylesheet styles the forms and allows navigation to wrap on small screens.

The project uses Django's built-in authentication and sessions. Run `migrate` to set up account, session and Daily Timetable tables. Home and subject pages are public, and each signed-in user manages a private timetable.

Run the local tests with:

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py test --settings=config.test_settings
```

Tests use a separate temporary database and cover registration, password hashing and validation, login failures, the home greeting, safe redirects, logout, and CSRF enforcement. To check manually, sign up, log in, verify your username on the home page, then log out and verify the login/sign-up links return. Try a duplicate username, mismatched passwords, and an incorrect login password to see validation errors.

For deployed student accounts, configure the Neon environment variables described above: the local SQLite file is for development and does not provide durable shared account/session storage on serverless instances.

## Deploy to Vercel

Import the repository with its root directory set to the repository root (the folder containing `manage.py`). Use the Django framework preset and leave Build Command and Output Directory at their defaults. The `vercel.json` configuration enables Vercel's Django integration, which runs `collectstatic` and serves `/static/` assets automatically.

If an older deployment shows a 500 error with `Missing staticfiles manifest entry`, deploy this updated configuration. The generated `staticfiles/` directory belongs in the build output and should remain ignored by Git.

To check production rendering locally, run `.\.venv\Scripts\python.exe manage.py collectstatic --noinput` before starting the app with `DJANGO_DEBUG=False`.

Study Hub is a Django learning website that includes the standalone Solar System project. The solar-system textures and resources are included locally, so the site does not require a ChatGPT account, installation, or internet connection after setup.

## Open from VS Code on Windows

1. Open this `solarsystem` folder in VS Code.
2. Choose **Terminal > Run Task > Open Solar Atlas**.
3. The app opens in your browser at **http://localhost:8080/**. Keep the task running while using the app; press Ctrl+C in its terminal to stop it.

Alternatively, run `powershell -NoProfile -ExecutionPolicy Bypass -File .\serve.ps1` from this folder. To choose another port, add `-Port 8081`.

Edit `solar-atlas/dist/solar-system.html`, `app.js`, or the CSS files and refresh the browser to see changes. Use the local server instead of double-clicking the HTML because the planet renderer reads texture pixels using canvas.

Features: all eight planets, rotating textured close-ups, planet facts, previous/next navigation, an animated orbital overview, a navigation map, pause controls, ambient music and volume control, and responsive layouts.

Textures: Solar System Scope, licensed under CC BY 4.0; attribution links are included in the app footer.

## Test the private Schedule locally

Run these commands in PowerShell from the repository root. The local settings
use the checkout's SQLite database, including when an existing `.env.local`
points at Neon.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate --settings=config.local_settings
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8001 --settings=config.local_settings
```

Open `http://127.0.0.1:8001/accounts/signup/`, create a local test account, sign
in and open **Schedule**. Sample items are shown until your Google account is
connected. A second account in a private browser window will have its own
Schedule and connection.

For a live local test, enable Google Calendar API and Google Classroom API in
your Google Cloud project. Create a **Web application** OAuth client with
`http://127.0.0.1:8001/schedule/google/callback/` as an authorised redirect
URI. If your OAuth consent screen is in testing, add the Google account you
will use as a test user. To verify assignment deadlines, use a student
account enrolled in an active Classroom course with a published assignment
due within the next 30 days. See [Google's OAuth setup guide](https://developers.google.com/identity/protocols/oauth2/web-server).

Set `GOOGLE_SCHEDULE_CLIENT_ID`, `GOOGLE_SCHEDULE_CLIENT_SECRET`,
`GOOGLE_SCHEDULE_REDIRECT_URI`, and `GOOGLE_SCHEDULE_TOKEN_KEY` in the ignored
`.env.local` file. Use the exact redirect URI above. Generate a token key with
`..venvScriptspython.exe -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"`.
Restart Django, click **Connect Google**, then approve the read-only permissions.
Check for events from your primary Google calendar and deadlines from your
active student courses. Click **Disconnect Google** to remove the connection.
Google tokens are encrypted in the current Django session. You reconnect
after signing out or moving to another browser.

Run the mocked OAuth and isolation tests with
`..venvScriptspython.exe manage.py test --settings=config.test_settings`.
