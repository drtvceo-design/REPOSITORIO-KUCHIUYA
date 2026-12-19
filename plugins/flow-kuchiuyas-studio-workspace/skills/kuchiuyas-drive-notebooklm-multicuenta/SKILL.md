---
name: kuchiuyas-drive-notebooklm-multicuenta
description: Compila y sincroniza los paquetes maestros de conocimiento para Google NotebookLM (cuentas drtvceo, delatapiaemir y drignaciodelatv), el cuaderno vivo de notas creativas de MUSA y el indice del Hub Central de Google Drive (1jbN22hzWIM7zuXxFjq5vgKyLkAlGLUNc) a traves de las 6 cuentas Gmail creativas del ecosistema Los Kuchiuyas, manteniendo cortafuegos absoluto frente a carpetas judiciales. Usese al empaquetar fuentes para NotebookLM, organizar notas de guion o sincronizar activos creativos con Drive.
---

# kuchiuyas-drive-notebooklm-multicuenta

Organiza la memoria documental del estudio creativo **Los Kuchiuyas y Ariplanteater**, empaquetando las fuentes consolidadas para **Google NotebookLM** y coordinando las 6 cuentas Gmail creativas sobre el Hub de Google Drive sin cruzar jamas con repositorios juridicos.

## When to Use

- Al actualizar o regenerar los paquetes Markdown consolidados en `09_ENTORNO_TRABAJO_KUCHIUYAS/03_PAQUETES_NOTEBOOKLM/` para alimentar **NotebookLM**.
- Al registrar ideas de guion, personajes, dialogos de *Kuchi TV* o borradores `KIP` en `01_NOTAS_Y_DIARIO/00_CUADERNO_NOTAS_CREATIVAS_MUSA.md`.
- Al coordinar permisos, respaldos o distribucion de activos creativos entre las 6 cuentas Gmail (`drtvceo@gmail.com`, `drtapiavargas@gmail.com`, `drignaciodelatv@gmail.com`, `drdelatapia@gmail.com`, `repositorios.panacea@gmail.com`, `delatapiaemir@gmail.com`) y el Hub Drive `1jbN22hzWIM7zuXxFjq5vgKyLkAlGLUNc`.

## Steps

### 1. Compilar Paquetes Limpios para NotebookLM

1. Mantiene actualizadas dos fuentes maestras autocontenidas en `03_PAQUETES_NOTEBOOKLM/`:
   - `01_FUENTE_NOTEBOOKLM_CANON_ARIPLANTEATER_Y_FILOSOFIA.md`: Cosmologia de 10 continentes, 6 eras, filosofia del Espejo Moral, Piramide del Placer, 7 Pecados, 54 NFTs ARC-3, 10 registros multichain y gobernanza DAO.
   - `02_FUENTE_NOTEBOOKLM_SERIE_PILOTO_55MIN_Y_6_MESAS_MUSA.md`: Las 6 Mesas de especializacion de MUSA para el Piloto de 55 minutos de *El Anestesiologo* (`1932-2020` en Sudachonia), sets analogos, 5 lineas de tiempo, 9 secuencias dron y direccion musical `La menor / 85.5 BPM`.
2. Ejecuta `python3 conectores/conector_drive_notebooklm_notas.py` para recompilar indices, verificar tamanos y actualizar `03_INDICE_SINCRONIZACION_DRIVE_Y_NOTEBOOKLM.md`.

### 2. Vincular las 3 Cuentas Principales de NotebookLM sin Duplicar Cuadernos

1. Sube los dos paquetes compilados al Hub Central de Google Drive `1jbN22hzWIM7zuXxFjq5vgKyLkAlGLUNc` (`00_CENTRAL_UNIFICADA_LOS_KUCHIUYAS_REDES_Y_WEBS`).
2. Comparte los archivos en Drive con `drtvceo@gmail.com`, `delatapiaemir@gmail.com` y `drignaciodelatv@gmail.com`.
3. Vincula ambos documentos desde Google Drive dentro del cuaderno maestro creativo de NotebookLM (creado en `drignaciodelatv@gmail.com` y compartido con las otras dos cuentas) para evitar fragmentacion de versiones.

### 3. Proteger el Sistema de Archivos Local y la Boveda

1. Nunca recorras recursivamente `/Users/kuchimac/Library/CloudStorage/GoogleDrive-*` con `find` o `grep` masivos para evitar bloqueos de FUSE/Spotlight; opera sobre el repositorio local conectado `/Users/kuchimac/Desktop/kuchiuyas.com` o via herramientas puntuales.
2. Nunca borres ni muevas carpetas originales de `Mi unidad` o `iCloud Drive`, y mantén bloqueo total frente a `00_DESPACHO_UNICO_TODOS_LOS_CASOS` y cualquier cuaderno juridico de NotebookLM.

## Gotchas

- **Separacion estricta de cuadernos NotebookLM:** Jamas mezcles las fuentes creativas de *Ariplanteater / El Anestesiologo* dentro de cuadernos legales (`BISA mix`, `ganadero magistratura`, `Consorcio Master` juridico); el ecosistema Kuchiuyas usa sus propios cuadernos creativos dedicados.
- **Cero credenciales en notas:** No guardes API keys, tokens de bots ni claves SSH dentro de los paquetes Markdown que se suben a NotebookLM o Drive.
