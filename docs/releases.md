# Releasing the Laravel backend

The [CI workflow](../.github/workflows/ci.yml) can publish the scanned Docker image to GitHub Container Registry (GHCR) and deploy it to Render. The Vue site continues to use its existing Netlify deployment.

## Choose how far releases go

Set `RELEASE_TARGET` in GitHub under **Settings → Secrets and variables → Actions → Variables**. Only runs on `main` can publish. Pull requests run CI only.

| Repository variable | Push to main | Manual CI run on main with production selected |
| --- | --- | --- |
| Unset | CI only | CI only |
| `registry` | Publish after CI | Publish after CI |
| `staging` | Publish and deploy staging | Publish and deploy staging |
| `production` | Publish and deploy staging | Publish, verify staging, then deploy production |

The original Git-linked Render service has its own independent trigger. It can still deploy a push while these jobs are disabled or awaiting approval. Turn its auto-deploy **Off** before relying on the production gate.

## 1. Bootstrap the registry

1. Review the image contents and Phase 2 findings. The workflow uses a one-day GitHub Actions artifact to move the image between jobs. Anyone with access to download workflow artifacts can read its contents, even if the GHCR package is private. Keep credentials out of the build context. Resolve release-blocking advisories before production. Set `ENFORCE_PHASE_2=true` to make the extra checks mandatory.
2. Set `RELEASE_TARGET=registry`. Run **Actions → CI → Run workflow** on `main`. The publisher uses the built-in GitHub token with `packages: write`. If an existing package denies publishing, grant this repository Actions access to the package.
3. Copy the full `ghcr.io/owner/repo@sha256:…` reference from the workflow summary. Each build also has a `sha-<commit>` tag. Rebuilding a commit can move its tag. Render receives the immutable digest. Retain previously deployed images for rollback.

## 2. Set up staging

1. Create a Render **Web Service → Existing Image** with the published digest. The current Git-backed service cannot accept an image URL through the deploy API. For a private package, configure a Render registry credential with permission to pull the GHCR package. See [Render image deployment](https://render.com/docs/deploying-an-image).
2. **Before the first start**, configure a separate staging PostgreSQL database, a persistent staging `APP_KEY`, `APP_ENV=staging`, `APP_DEBUG=false`, `APP_URL`, database settings and sandbox integrations. Use `DB_CONNECTION=pgsql` and your provider's SSL mode. Disable seeding and never point staging at production. The startup script runs `php artisan migrate --force` on every start. The image excludes all environment files. Leave `APP_REVISION` unset so the image supplies it.
3. Set the Render health check path to `/healthz`. Verify the service's HTTPS URL returns a connected database and the expected revision. The initial service creation is a deployment outside GitHub Actions.
4. In GitHub, set repository variable `STAGING_SERVICE_ID` to the image-backed service ID. Under **Settings → Environments**, create `staging`, restrict deployments to `main`, and configure the environment values below.
5. Set `RELEASE_TARGET=staging` and run CI on `main`. Check the staging release and application behavior before setting up production.

| GitHub environment setting | Value for each environment |
| --- | --- |
| Secret `RENDER_API_KEY` | Render API token authorized for the target service. Keep it out of repository files and logs. |
| Variable `RENDER_URL` | The matching service's default `https://name.onrender.com` URL, without a path |

## 3. Prepare production and cut over

1. Back up the production database and any local uploads. Use backward-compatible migrations. An application rollback does **not** restore data or undo migrations. Ensure only the intended service runs workers or scheduled tasks.
2. Create a separate image-backed production service from a verified digest. Supply the existing production `APP_KEY`, production database and integration settings, `APP_ENV=production`, `APP_DEBUG=false`, disabled seeders and `/healthz`. The first start can change the database even before traffic is switched.
3. Set repository variable `PRODUCTION_SERVICE_ID` and create the `production` GitHub environment with its own secret and URL. Restrict it to `main`. Configure required reviewers where supported for an additional approval before the job receives credentials.
4. Disable auto-deploy on the old service. Set `RELEASE_TARGET=production`. Choose **Actions → CI → Run workflow → main**, select **Promote to production after staging succeeds**, and run. This starts a fresh CI run. Both environments receive the same image from that run. Approve the environment if prompted.
5. Verify the production URL before moving traffic. Update the API and image proxy destinations in `netlify.toml`, `frontend/netlify.toml` and `frontend/public/_redirects`, any frontend API URLs, webhook destinations, CORS and custom domains as needed. Keep the old service available for recovery until the new path is confirmed.

## Failure handling

Each deployment checks that the commit still heads `main`, the Render service matches its URL, and the health check is configured. It records the prior live deployment, invokes [Render's deploy API](https://api-docs.render.com/reference/create-deploy) and waits for the new deploy ID to become live.

If the new release goes live but repeatedly fails the database or revision probe, the job requests a [rollback](https://api-docs.render.com/reference/rollback-deploy) to the prior live deployment and waits for Render. The job stays red even after recovery. It skips rollback on first deployment or if another release has taken over. A failed Render rollout, API error, timeout or canceled workflow requires inspection in **Render → Events**. Check the live revision and database before retrying. Do not manually deploy another version during a rollout.

Unset `RELEASE_TARGET` to stop future workflow releases. This leaves running services and any independent Render auto-deploy settings unchanged.
