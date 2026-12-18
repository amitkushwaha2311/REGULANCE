# PHASE_6_1_NGINX_REMEDIATION.md — REGULENS (Phase 6.1)

**Date:** 18 December 2026  

- **Implemented:** Created `deploy/nginx.conf.example` placing `limit_req_zone $binary_remote_addr zone=regulens_api:10m rate=60r/m;` inside `http { ... }` with `server_tokens off;`, and updated `deploy/nginx_upload_limits.conf.example` to contain only `server { ... }` + `location /api/v1/` (`limit_req`, `client_max_body_size 11m`, timeouts, and `proxy_set_header X-Forwarded-For $remote_addr`).
- **Tested:** Static directive-context validation in `tests/test_phase6_1_remediations.py::test_nginx_examples_place_limit_req_zone_in_http_only` (**PASSED**).
- **Not Tested (Environmental):** Live `nginx -t` runtime syntax check could **not** be executed because `nginx` is not installed in this Windows environment.
- **Documented:** Example files are clearly marked non-active and require `nginx -t` on target Linux host before use.
