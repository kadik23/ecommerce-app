# ecommerce-app
An ecommerce web application is online store with payments methods using laravel and mysql for backend and tailwindcss for styling <br>
## How to start
First install all necessary composer dependencies by running
```bash
composer install
```
Then since this is laravel you need to generate new key so run
```bash
php artisan key:generate
```
then istall npm
```bash
npm install
```

```bash
npm run dev
```
then run server in another terminal

```bash
php artisan serve
```

## CI and Render deployment

GitHub Actions runs [CI](.github/workflows/ci.yml) on pull requests targeting `main` and on pushes to `main`. The three jobs run independently.

- Laravel runs migrations against a temporary PostgreSQL 16 database and executes the test suite.
- Vue installs locked dependencies in `frontend/`, checks TypeScript and builds the production bundle.
- Docker builds the backend image, including the root Vite assets. Publishing is disabled by default. See the [staging and production release guide](docs/releases.md) for GHCR setup, manual production approval, health checks and rollback.

For the original Git-linked Render setup only, verify that all three jobs pass on a pull request. Before merging, confirm that Render tracks `main` and set **Settings → Auto-Deploy → After CI Checks Pass**. Render then builds and deploys the merged commit after its checks pass. [Render's CI integration](https://render.com/docs/deploys#integrating-with-ci) also blocks automatic deployment when no checks run.

### Quality and security checks

After each job's main checks pass, it runs the following additional checks.

| Job | Additional checks |
| --- | --- |
| Laravel and PostgreSQL | `vendor/bin/pint --test` and `composer audit --locked` |
| Vue type check and build | `npm run lint:ci` in `frontend/` and `npm audit --audit-level=high` in both npm projects |
| Docker build | Trivy scans the local image for high and critical vulnerabilities |

These extra checks initially emit warnings. Review the individual step logs, including any scanner errors. A passing job can still have findings. The original tests and builds remain mandatory.

To make the additional checks mandatory, set the GitHub Actions repository variable `ENFORCE_PHASE_2` to `true` under **Settings → Secrets and variables → Actions → Variables**. Run a new workflow to verify the setting.

To protect `main`, create an active branch ruleset under **Settings → Rules → Rulesets**. Target `main`, require a pull request, block force pushes and require all three job names above as status checks after they have run. Render's auto-deploy setting controls deployments separately.

# UI images soon ..

<p align="center"><a href="https://laravel.com" target="_blank"><img src="https://raw.githubusercontent.com/laravel/art/master/logo-lockup/5%20SVG/2%20CMYK/1%20Full%20Color/laravel-logolockup-cmyk-red.svg" width="400" alt="Laravel Logo"></a></p>

<p align="center">
<a href="https://github.com/laravel/framework/actions"><img src="https://github.com/laravel/framework/workflows/tests/badge.svg" alt="Build Status"></a>
<a href="https://packagist.org/packages/laravel/framework"><img src="https://img.shields.io/packagist/dt/laravel/framework" alt="Total Downloads"></a>
<a href="https://packagist.org/packages/laravel/framework"><img src="https://img.shields.io/packagist/v/laravel/framework" alt="Latest Stable Version"></a>
<a href="https://packagist.org/packages/laravel/framework"><img src="https://img.shields.io/packagist/l/laravel/framework" alt="License"></a>
</p>

## About Laravel

Laravel is a web application framework with expressive, elegant syntax. We believe development must be an enjoyable and creative experience to be truly fulfilling. Laravel takes the pain out of development by easing common tasks used in many web projects, such as:

- [Simple, fast routing engine](https://laravel.com/docs/routing).
- [Powerful dependency injection container](https://laravel.com/docs/container).
- Multiple back-ends for [session](https://laravel.com/docs/session) and [cache](https://laravel.com/docs/cache) storage.
- Expressive, intuitive [database ORM](https://laravel.com/docs/eloquent).
- Database agnostic [schema migrations](https://laravel.com/docs/migrations).
- [Robust background job processing](https://laravel.com/docs/queues).
- [Real-time event broadcasting](https://laravel.com/docs/broadcasting).

Laravel is accessible, powerful, and provides tools required for large, robust applications.

