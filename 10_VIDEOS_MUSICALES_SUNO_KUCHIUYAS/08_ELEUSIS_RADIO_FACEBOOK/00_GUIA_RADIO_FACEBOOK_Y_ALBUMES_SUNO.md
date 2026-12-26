# 📻 Guía: Estación **ELEUSIS RADIO · Kuchi TV 24/7** en tu Página de Facebook + Álbumes Suno

Facebook Pages ya no admite iframes/widgets de radio en pestañas. Las **2 vías oficiales** ya quedaron listas y conectadas:

1. **Emisión en vivo `RTMPS` en tu Página de Facebook (`https://www.facebook.com/kuchiuya/`)** con `ffmpeg` local (`$0` API), fondo HD `1280×720` (`@flow-kuchiuyas-studio`) y ecualizador de ondas en tiempo real.
2. **Estación Web Permanente `https://kuchiuyas.com/radio`** (`public/radio.html`), lista para fijar en la portada / botón de acción de tu Página de Facebook en cuanto autorices el deploy.

---

## 3 Pasos para Ponerla al Aire Hoy

### Paso 1 · Crea tus Álbumes en Suno
- Abre tus álbumes: https://suno.com/me/albums *(actualmente `0` álbumes creados; pulsa **`+ Create album`**)*.
- Descarga las canciones que quieras en rotación y súbelas desde el Control Remoto (`http://127.0.0.1:8790`) a **`08_ELEUSIS_RADIO_FACEBOOK/01_ROTACION_RADIO/`** (o `01_SUBIR_MUSICA_SUNO/`).
- Por defecto, el motor de radio ya incluye automáticamente esas carpetas **más las `11` pistas masterizadas** de `public/media/audio/`.

### Paso 2 · Obtén tu Clave de Transmisión de Facebook (`Stream Key`)
- Abre **Facebook Live Producer**: https://www.facebook.com/live/producer y selecciona tu Página **Kuchi TV** (`facebook.com/kuchiuya/`).
- Elige **Software de streaming** (`RTMPS`) y copia la **Clave de stream**.
- Pégala en el **Control Remoto** (`http://127.0.0.1:8790` → tarjeta **ELEUSIS RADIO**) y pulsa **Guardar Clave Segura**.
  - La clave se guarda **únicamente** en `~/.config/kuchiuyas/facebook_live.env` con permisos `600` (solo tu usuario de Mac). **Jamás** entra a Git, HTML ni respuestas JSON.

### Paso 3 · Prueba y Sal al Aire
- Pulsa **🎬 Generar Preview 12s** (o `./kuchiuyas_workspace.sh radio preview`) para verificar la imagen `1280×720` y el audio sin transmitir a internet.
- Pulsa **🔴 SALIR EN VIVO (Facebook Live)** (o `./kuchiuyas_workspace.sh radio start`).
- Luego en Facebook Live Producer confirma **Transmitir** para que tus seguidores de `facebook.com/kuchiuya/` empiecen a escucharla.

```bash
./kuchiuyas_workspace.sh radio status
./kuchiuyas_workspace.sh radio preview
./kuchiuyas_workspace.sh radio start
./kuchiuyas_workspace.sh radio stop
./kuchiuyas_workspace.sh radio logs
```

> **Seguridad:** `$0.00` gasto API · Cortafuegos Judicial `ACTIVE_ZERO_MIX` · Ninguna transmisión real se inicia sin tu clave y tu orden expresa.
