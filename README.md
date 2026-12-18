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
- Docker builds the backend image, including the root Vite assets. CI does not publish the image or use production credentials.

For a Render service linked to this GitHub repository, verify that all three jobs pass on a pull request. Before merging, confirm that Render tracks `main` and set **Settings → Auto-Deploy → After CI Checks Pass**. Render then builds and deploys the merged commit after its checks pass. [Render's CI integration](https://render.com/docs/deploys#integrating-with-ci) also blocks automatic deployment when no checks run.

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

