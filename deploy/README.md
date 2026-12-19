# Deploy Twɛn to one VM (#113)

One Linux VM runs everything with Docker Compose: Caddy (HTTPS, the staff board and the patient page, and `/api`), the API, the "come now" SMS worker and PostgreSQL 16. Why one VM: [the hosting decision](../decisions/2026-11-24-dev-tunnel-and-an-always-on-free-demo-host.md). Nobody opened Oracle by 30 Nov, so this uses its fallback, **Azure for Students**. The same steps work on any Ubuntu VM, Oracle included.

| File | What it does |
|---|---|
| `compose.yaml` | The five services. PostgreSQL and the API publish no port; only Caddy listens on 80 and 443. |
| `compose.coolify.yaml` | The same app for the class Coolify server: no public ports, a memory limit per service. See the Coolify section below. |
| `Caddyfile` | HTTPS for `TWEN_DOMAIN`, the built app (any unknown path gets `index.html`), and `/api/*` passed to the API with `/api` taken off. |
| `web.Dockerfile` | Builds the frontend with Node 22, with no staff token, and puts it in a Caddy image. |
| `../backend/Dockerfile` | The image the API, the worker and the migrations run from. |
| `../.dockerignore` | Lets only the app's own files into the images: no `.env`, `.venv`, `node_modules` or token file. |
| `.env.example` | The settings to copy into `.env` on the VM. `.env` itself is never committed. |

## 1. Create the VM (Azure portal)

1. Activate Azure for Students with your Ashesi email (no card): https://azure.microsoft.com/free/students
2. In https://portal.azure.com choose **Create a resource**, then **Virtual machine**:
   - Subscription **Azure for Students**; a new resource group `twen-demo`; VM name `twen-demo`.
   - Region: the nearest one the subscription allows (South Africa North, if it is offered).
   - Image **Ubuntu Server 24.04 LTS**; size **Standard_B1ms** (1 vCPU, 2 GiB memory).
   - Authentication **SSH public key**, user name `twen`. Paste your laptop's public key (`cat ~/.ssh/id_ed25519.pub`; make one with `ssh-keygen -t ed25519` if you have none).
   - Inbound ports: **SSH (22), HTTP (80), HTTPS (443)**. Nothing else.
   - Management tab: make sure **auto-shutdown is off**. A stopped VM serves nothing.
   - On **Review + create**, note the monthly estimate (it comes out of the $100 credit), then create.
3. Open the VM, click **DNS name: Not configured**, set a **DNS name label** such as `twen-demo`, and save. The VM's name is now `twen-demo.<region>.cloudapp.azure.com`. If the label is refused, use `<public-ip>.sslip.io` instead (for example `20.1.2.3.sslip.io`; not tried yet).

## 2. Prepare the VM

```bash
ssh twen@<your domain>

# 2 GB of swap, so the first build (npm and pip) can't run out of memory
sudo fallocate -l 2G /swapfile && sudo chmod 600 /swapfile && sudo mkswap /swapfile && sudo swapon /swapfile
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab

# Docker from Docker's own apt repository (docs.docker.com/engine/install/ubuntu)
sudo apt-get update && sudo apt-get install -y ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt-get update && sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
sudo usermod -aG docker $USER
exit   # log out and back in, so the docker group applies
```

## 3. Get the code and the settings

```bash
ssh twen@<your domain>
git clone https://github.com/ASU-MICS-2028/se-company-a-capstone.git twen
cd twen/deploy
cp .env.example .env && chmod 600 .env
openssl rand -hex 32   # run twice: one value for POSTGRES_PASSWORD, one for TWEN_GATEWAY_SECRET
nano .env              # set TWEN_DOMAIN, the two secrets and, for real texts, USSD_GATEWAY_APP_ID
```

Until the deploy PR is merged, run `git checkout 113-deploy-cloud-vm` after the clone. Never paste `.env` or any value from it into an issue, a chat or a slide.

## 4. Start it

```bash
cd ~/twen/deploy
docker compose up -d --build     # the first build takes several minutes on one vCPU
docker compose ps                # db healthy, migrate exited (0), api, worker and caddy up
docker compose logs caddy | grep -i certificate   # look for "certificate obtained successfully"
curl https://<your domain>/api/health              # {"status":"ok","database":"ok"}
```

Compose stops with an error if `TWEN_DOMAIN`, `POSTGRES_PASSWORD` or `TWEN_GATEWAY_SECRET` is empty.

If the log shows the certificate failing for the `cloudapp.azure.com` name, set `TWEN_DOMAIN=<public-ip>.sslip.io` in `.env` and run `docker compose up -d` again (sslip.io is not tried yet).

**Check the rate limits see each patient.** After a few real visits, run `docker compose logs api | tail`. Each line must start with the visitor's public address. If every line starts with `172.30.113.`, the limits count everyone as one client: open an issue before the demo. (On the Mac test machine every request came from `172.30.113.1`, so this could not be checked there.)

## 5. Seed the staff accounts and open the board

```bash
docker compose exec api python -m app.seed accounts demo-opd "Demo District Hospital OPD" B
```

It makes one login account per role, `nurse`, `records` and `admin` (what each may do is in
[backend/README.md](../backend/README.md#staff-login-and-roles)), and prints a made-up password for each, once.
Copy them into the team's password manager straight away, never into the repo, an issue, a chat group or a slide.
To choose the passwords yourself instead, put them in the shell without echoing them (so they stay out of the
history), and pass them through by name:

```bash
read -rs TWEN_PASSWORD_NURSE; export TWEN_PASSWORD_NURSE    # and the same for RECORDS and ADMIN
docker compose exec -e TWEN_PASSWORD_NURSE -e TWEN_PASSWORD_RECORDS -e TWEN_PASSWORD_ADMIN \
  api python -m app.seed accounts demo-opd "Demo District Hospital OPD" B
```

**Give each member of staff their own account.** Two rooms sharing the `nurse` login can't tell whose patient is
whose; with their own login the board shows "Called by <login name>" on each patient at a desk, and the log names them too. Use a short first name as the login (`ama`), since that is what the board shows.
One account per person, with its role and the name the board shows:

```bash
read -rs TWEN_PASSWORD; export TWEN_PASSWORD    # or leave it unset to get a made-up one, printed once
docker compose exec -e TWEN_PASSWORD api python -m app.seed account demo-opd ama nurse "Ama B."
```

Run it again to set new passwords; that also signs those accounts out. Staff open `https://<your domain>/staff`,
which sends them to the sign-in page. A signed-in laptop keeps the board working offline; sign-in itself needs the
connection, and lasts 24 hours.

The token link from before login still works, for a laptop that must not depend on a password:
`docker compose exec api python -m app.seed demo-opd "Demo District Hospital OPD" B staff-desk` prints a token once,
and `https://<your domain>/staff#token=<that token>` saves it on that laptop
([decision](../decisions/2026-12-10-the-staff-token-reaches-the-board-by-a-link-fragment.md)). Such a token acts as
`admin`. Give each laptop its own staff id, because ids can't repeat, and send each link to one person directly.

Patients open `https://<your domain>/join`.

The board works offline only through its service worker. Check once in Chrome: DevTools, **Application**, **Service workers** should show `/sw.js` as activated. This was not checked locally, because the test browser could not run any service worker.

## 6. USSD

The callback URL for Africa's Talking is `https://<your domain>/api/gateway/<TWEN_GATEWAY_SECRET>/ussd`. To try it without Africa's Talking (the number is made up):

```bash
SECRET=$(sed -n 's/^TWEN_GATEWAY_SECRET=//p' ~/twen/deploy/.env)
ussd() { curl -s "https://<your domain>/api/gateway/$SECRET/ussd" --data-urlencode sessionId=$1 \
  --data-urlencode "serviceCode=*384*1234#" --data-urlencode phoneNumber=+233244000111 --data-urlencode "text=$2"; echo; }
ussd t1 ""; ussd t1 "1"; ussd t1 "1*3"   # the last one gives a ticket
```

**A real phone, through the class's shared code `*920*260#`** (needs [PR #123](https://github.com/ASU-MICS-2028/se-company-a-capstone/pull/123) on the server): register at https://kit.mesorablocks.online with the format **gateway** and the endpoint `https://<your domain>/api/ussd/shared`. The site shows the app ID, and the secret once. Put them straight into `USSD_GATEWAY_APP_ID` and `USSD_GATEWAY_SECRET` in `deploy/.env` (the worker uses both to send texts), then run `docker compose up -d` so the API picks it up.

## 7. Back up every night

```bash
mkdir -p ~/backups && crontab -e
```

Add these two lines. Cron needs `%` written as `\%`.

```
0 2 * * * cd $HOME/twen/deploy && docker compose exec -T db pg_dump -U twen twen | gzip > $HOME/backups/twen-$(date +\%F).sql.gz
30 2 * * * find $HOME/backups -name 'twen-*.sql.gz' -mtime +14 -delete
```

A backup on the same VM is lost with the VM, so copy one to your laptop now and then: `scp twen@<your domain>:backups/twen-<date>.sql.gz .`

To restore (it replaces all the data, but keeps Caddy's certificates):

```bash
cd ~/twen/deploy
docker compose down && docker volume rm twen-demo_db && docker compose up -d --wait db
gunzip -c ~/backups/twen-<date>.sql.gz | docker compose exec -T db psql -q -U twen -d twen -v ON_ERROR_STOP=1
docker compose up -d
```

## 8. Logs, updates and stopping

- **Logs:** `docker compose logs -f --tail 100 api worker caddy`. The API's access log shows `/gateway/{secret}/ussd`, and Caddy's error log shows `/api/gateway/HIDDEN/ussd`, so the secret never appears. Caddy keeps no access log.
- **Update after a merge:** `cd ~/twen && git pull && cd deploy && docker compose up -d --build`. The `migrate` service runs any new migration before the API starts. The board loads the new build on its next reload.
- **After a VM restart:** Docker should start every service again by itself (`restart: unless-stopped`). Not tried yet: check it once with `sudo reboot`.
- **Stop:** `docker compose down` keeps the data. `docker compose down -v` deletes the data and Caddy's certificates too. After the demo, stop the VM in the portal, so it stops using the credit.

## On another Ubuntu VM (Oracle)

Use the same steps from step 2. Open ports 80 and 443 in Oracle's security list as well. The images are built on the VM, so an Arm shape builds Arm images by itself.

## On the class Coolify

The live copy since 19 Dec is https://se-a-twen.asumics.online. The class guide is [deploy-on-coolify.md](https://github.com/ASU-MICS-2028/playbooks/blob/main/deploy-on-coolify.md). Our settings:

- Build pack **Docker Compose**, base directory `/`, compose file `/deploy/compose.coolify.yaml`, server **asumics-apps**.
- Domain `https://se-a-twen.asumics.online` on the `caddy` service. Add no DNS record: the wildcard covers it.
- No passwords to type in. Coolify makes every `SERVICE_PASSWORD_*` value and shows them under the app's environment variables.
- After the first deploy, run this once in the `api` container to make the clinic and the staff accounts: `python -m app.seed accounts demo-opd "Demo District Hospital OPD" B`.

- USSD and texts go through the class toolkit at https://kit.asumics.online. Register `https://se-a-twen.asumics.online/api/ussd/shared` there with the format **gateway**, then put the app ID and secret into `USSD_GATEWAY_APP_ID` and `USSD_GATEWAY_SECRET` in Coolify and redeploy.

Why it moved, and what is not connected yet: [decision](../decisions/2026-12-19-the-live-copy-moves-to-the-class-coolify.md).

## Try it on a laptop first

From `deploy/`, with a separate settings file and a project name of its own, so it can't touch another project:

```bash
cp .env.example /tmp/twen-local.env   # set TWEN_DOMAIN=localhost, two secrets, TWEN_HTTP_PORT=8080, TWEN_HTTPS_PORT=8443
docker compose -p twen-local --env-file /tmp/twen-local.env up -d --build
curl -k https://localhost:8443/api/health
docker compose -p twen-local --env-file /tmp/twen-local.env down -v
docker rmi twen-backend twen-web
```

For `localhost`, Caddy makes its own certificate, so use `curl -k`. Leave `USSD_GATEWAY_APP_ID` empty, so no real text is sent.
