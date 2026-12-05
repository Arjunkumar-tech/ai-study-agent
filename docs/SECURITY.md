# Security notes
Password hashes use Werkzeug scrypt; Flask-WTF CSRF is enabled; secure cookie flags activate in production; request limits are configured; AI keys remain server-side. Before public launch: add password reset flow, verify CSRF behavior on every client, admin CSRF/session hardening, security headers/CSP, consent workflow, external security review and penetration testing.
