# Política de Seguridad, Permisos y Certificados · `kuchiuyas.com`

## 1. Certificados TLS y Cabeceras HTTP (`public/.htaccess`)
- **TLS / SSL:** Certificado Let's Encrypt activo (`CN=kuchiuyas.com`, `Issuer=Let's Encrypt YR1`), renovado automáticamente con redirección HTTPS estricta.
- **HSTS:** `Strict-Transport-Security: max-age=31536000; includeSubDomains; preload`.
- **Aislamiento y MIME:** `X-Frame-Options: SAMEORIGIN`, `X-Content-Type-Options: nosniff`, `Cross-Origin-Opener-Policy: same-origin-allow-popups`, `Referrer-Policy: strict-origin-when-cross-origin`.
- **Bloqueo directo de archivos sensibles:** acceso HTTP denegado a `*.sqlite*`, `*.db`, `*.py`, `*.sh`, `*.log`, `*.env`, `*.md`, `*.sql` y archivos de configuración internos.

## 2. Permisos de Navegador (`Permissions-Policy`)
- `camera=(self), microphone=(), geolocation=(), payment=(), usb=(), interest-cohort=()`
- El estudio interactivo **Kuchiuyízate** procesa imágenes y flujo de cámara **100% en memoria local del navegador (HTML5 `<canvas>`)**; ninguna fotografía o video del usuario se envía al servidor.

## 3. Estándares Públicos `.well-known`
- **RFC 9116 `security.txt`:** [`https://kuchiuyas.com/.well-known/security.txt`](https://kuchiuyas.com/.well-known/security.txt)
- **Manifiesto de Acreditación del Ecosistema:** [`https://kuchiuyas.com/.well-known/ecosystem-accreditation.json`](https://kuchiuyas.com/.well-known/ecosystem-accreditation.json)
- **Auditoría SSL/HTTP en vivo:** [`https://kuchiuyas.com/api/ecosystem_audit.php`](https://kuchiuyas.com/api/ecosystem_audit.php)

## 4. Divulgación Responsable y Cortafuegos
Si detectas un error de seguridad o configuración en `kuchiuyas.com` o en cualquiera de los nodos creativos listados en `ecosystem-accreditation.json`, repórtalo siguiendo las vías indicadas en [`/.well-known/security.txt`](./public/.well-known/security.txt) sin publicar exploits activos ni incluir credenciales en Issues públicos.
