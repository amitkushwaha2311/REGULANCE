# BROWSER_HOST_NORMALIZATION_ANALYSIS.md — REGULENS (Phase 6.1.1.3)

**Date:** 18 December 2026  

Under the WHATWG URL Standard used by modern browsers, unbracketed hosts whose final label is a number (decimal `0-9+`, octal `0[0-7]+`, or hex `0x[0-9a-fA-F]+`) are parsed as IPv4 addresses—meaning `127.1`, `2130706433`, `0177.0.0.1`, and `0x7f000001` all normalize to `127.0.0.1` in browsers even though Python's `urlsplit` and `ipaddress.ip_address` treat them as non-IP strings.

REGULENS adopts a conservative fail-closed policy: any unbracketed host that is not a strictly canonical dotted-quad IPv4 address (no leading zeros) and has a numeric/hex rightmost label or all-numeric labels is rejected.
