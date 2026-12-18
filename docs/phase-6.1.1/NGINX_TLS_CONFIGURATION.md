# NGINX_TLS_CONFIGURATION.md — REGULENS (Phase 6.1.1)

**Date:** 18 December 2026  
**Files:** `deploy/nginx.conf.example`, `deploy/nginx_upload_limits.conf.example`

- **Selected Mode:** **Option A — Nginx Terminates TLS**.
- **Directives Included:**
  - HTTP-to-HTTPS redirect (`listen 80;` → `return 301 https://$host$request_uri;`).
  - HTTPS listener (`listen 443 ssl http2;`) with explicit certificate placeholders (`ssl_certificate /etc/nginx/ssl/regulens.crt.placeholder;`, `ssl_certificate_key /etc/nginx/ssl/regulens.key.placeholder;`, `ssl_protocols TLSv1.2 TLSv1.3;`).
  - `limit_req_zone` in `http { ... }` (`deploy/nginx.conf.example`); `limit_req`, `limit_req_status 429`, `client_max_body_size 11m`, timeouts, and `X-Forwarded-For $remote_addr` in `server` / `location`.
- **Runtime Validation:** `nginx` binary is not installed in this Windows environment; `nginx -t` runtime syntax validation remains pending on the target Linux host.
