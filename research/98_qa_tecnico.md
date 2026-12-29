# 98 · QA Técnico y Verificación Integral

**Fecha de ejecución:** 2026-12-29 UTC  
**Responsable:** `qa-y-github` (Fase 3)  
**Repositorio:** `Jorgecamaraa/arbol-genealogico`

---

## 1. Validación estructural y genealógica (`scripts/validate_tree.py`)

Comando ejecutado:
```bash
python3 scripts/validate_tree.py
```

- **Código de salida:** `0` (`OK`)
- **Individuos:** `376`
- **Familias:** `159`
- **Fuentes únicas:** `251`
- **Rango generacional:** `Gen 0 → Gen 45` (`s. VI → s. XXI`)
- **Ahnentafel conectados:** `111`
- **Distribución por nivel de confianza:**
  - `confirmed`: `187`
  - `probable`: `171`
  - `hypothesis`: `18`
- **Errores fatales:** `0`
- **Advertencias cronológicas menores:** `2`
  - `[WARN] Edad madre >52 (54 años): María de Orozco (1344) -> Catalina Suárez de Figueroa (1398)`
  - `[WARN] Edad madre <14 (13 años): Elfrida de Wessex (877) -> Arnulfo I de Flandes (890)`
- **Integridad JSON y GEDCOM 5.5.1:** Verificada sin errores fatales.

---

## 2. Validación de visualizadores HTML (`node --check`, CDN y variables semánticas)

### `docs/index.html`
- **Tamaño:** `466,957` bytes
- **Bloques `<script>` no-JSON:** `1`
- **`node --check`:** `exit=0` (sin errores de sintaxis JS)
- **CDNs externos:** `0` (100% autocontenido)
- **Variables CSS (`var(--...)`):** `17` variables definidas y utilizadas

### `docs/antigravity_artifact.html`
- **Tamaño:** `461,694` bytes
- **Bloques `<script>` no-JSON:** `1`
- **`node --check`:** `exit=0` (sin errores de sintaxis JS)
- **CDNs externos:** `1` — únicamente `https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js`
- **Variables semánticas (`var(--...)`):** `15` variables (`--background`, `--border`, `--card`, `--card-border`, `--chart-3`, `--chart-4`, `--foreground`, `--link`, `--muted-foreground`, `--primary`, etc.)

---

## 3. Corrección visual y verificación de `docs/arbol_genealogico.png`

Se corrigieron las etiquetas hardcoded en `scripts/render_tree_png.py` contra `data/arbol_completo.json`:
1. `Héctor Humberto Cámara Rivas` (Gen 2): `1925 – 4 abr 2010` (antes `ca. 1925 – <abr 2026`).
2. `Pablo Cámara Ávila` (Gen 4): `Gen 4 · 1862 – 1943 · Mérida` (antes `c. 1886 Mérida`).
3. `Carlos R. Menéndez González` (Gen 4 y Pilar 2): lugar de nacimiento corregido a `Tixkokob, Yucatán` (`1872–1961`).
4. `Antonio M. G. Menéndez de la Peña` (Gen 5 y Pilar 2): `1845 – 1912 · Remedios, Cuba · c. Ángela Rosalía González-Benítez` (reemplazando la atribución errónea a `Gabriel Menéndez`; aclarando que su abuelo paterno `Francisco Antonio Menéndez del Toral` nació en Gijón, Gen 7).
5. `Ana Gabriela Ruz Ruz` (Gen 5): eliminada la etiqueta errónea como madre de `Felipe Neri Navarrete López` (es su esposa en Gen 4, `1887–1952`); caja ajustada a `Padres de Felipe N. Navarrete` (`¿López? / pendientes de acta`, `hypothesis`).
6. `Felipe Neri Navarrete López` (Gen 4 y Pilar 2): nivel de confianza ajustado de `confirmed` a `probable`.
7. Pilar 1 — generaciones exactas verificadas:
   - `Alfonso XI (1311) → Fernando III el Santo (1199–1252)`: `Gen 20–24`
   - `Rodrigo Díaz de Vivar, El Cid (1048–1099)`: `Gen 30`
   - `Guillermo el Conquistador (1028) & Alfredo el Grande (849)`: `Gen 30–37`
   - `Carlomagno (747–814) → Carlos Martel (688–741)`: `Gen 40–42`

Validación del archivo generado:
- **Ruta:** `docs/arbol_genealogico.png`
- **Formato:** `PNG` válido
- **Dimensiones:** `3200 x 2200` px
- **Tamaño:** `444,094` bytes (`> 100 KB`)
- **Inspección visual (`view_file`):** Cero typos, cero traslapes y cero recortes de texto.

---

## 4. Verificación de enlaces relativos en `README.md` y `AGENTS.md`

- `README.md`: `20` enlaces relativos verificados → `20/20` válidos (`0` rotos tras generar `research/98_qa_tecnico.md`).
- `AGENTS.md`: `0` enlaces rotos.
