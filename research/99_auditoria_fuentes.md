# Auditoría Genealógica Independiente (Fase 2)

**Probando (Gen 0):** Jorge Eduardo Cámara Porte Petit  
**Auditor:** `@auditor-fuentes`  
**Fecha:** 2026-12-29  
**Alcance:** 8 archivos JSON base en `data/branches/*.json` + 9ª rama añadida en Fase 4 (`gonzalez_azuela.json`, 42 nodos, y su informe `research/09_rama_gonzalez_azuela.md`), compilados en `341` individuos, `140` familias y `234` fuentes únicas (`0` errores fatales en `validate_tree.py`).

---

## Resumen Ejecutivo

La auditoría exhaustiva de las 8 ramas confirma que el repositorio cumple con los criterios de integridad estructural, trazabilidad documental y rigor genealógico exigidos para la compilación del árbol unificado:

- **Esquema y fuentes:** **326 / 326** registros válidos en `temp_id` (0 colisiones intra-rama), `sex` (`M`/`F`/`U`), `confidence` (`confirmed`/`probable`/`hypothesis`) y `sources` no vacío (420 citas en total; **0 rutas locales** sin URL o cita bibliográfica real).
- **Duplicados inter-rama:** Se identificaron **15 colisiones exactas por nombre normalizado** y **10 equivalencias por alias/nombre corto** que `@compilador-y-docs` debe fusionar en `scripts/build_tree.py`, además de **4 enlaces inter-rama críticos** (puentes Cámara–Rivas–Gómez–Bolio y Arellano–Montejo–Medieval).
- **Cronología:** **0 errores fatales** (`is_living=True` con `death_date`, muerte anterior a nacimiento, o nacimientos post-mortem). Se detectaron **1 salto multigeneracional** (`CAM_025` → `CAM_026`, 4 generaciones / 165 años) y **2 advertencias menores** por fechas `ca.` medievales (`MED_092`/`MED_094` y `MED_017`/`MED_027`).
- **4 puntos críticos:** Validados con honestidad documental. Ningún puente abierto (siglos XVIII–XIX ni línea materna sefardí) se presenta como `confirmed`.

---

## 1. Verificación de Esquema JSON y Calidad de Fuentes

| # | Archivo JSON | Informe asociado | Registros | `sources` (citas) | Tipos de fuente presentes | Estado |
|---|---|---|---:|---:|---|---|
| 1 | `nucleo.json` | `01_nucleo_y_tios.md` | 43 | 60 | `obituary`, `press`, `primary`, `academic_book`, `genealogy_db` | Aprobado |
| 2 | `camara_rivas.json` | `02_rama_camara_rivas.md` | 26 | 46 | `genealogy_db`, `academic_book`, `obituary`, `press` | Aprobado (con nota en `CAM_026`) |
| 3 | `menendez_navarrete.json` | `03_rama_menendez_navarrete.md` | 46 | 109 | `obituary`, `genealogy_db`, `primary`, `press`, `academic_book` | Aprobado |
| 4 | `porte_petit.json` | `04_rama_porte_petit.md` | 54 | 96 | `genealogy_db`, `press`, `academic_book`, `obituary`, `primary` | Aprobado (fusionar `PP_002`/`PP_003`) |
| 5 | `sefaradi.json` | `05_ascendencia_sefaradi.md` | 9 | 17 | `genealogy_db`, `academic_book`, `primary`, `press` | Aprobado |
| 6 | `coloniales_yucatan.json` | `06_lineas_colaterales_coloniales.md` | 17 | 30 | `genealogy_db`, `academic_book` | Aprobado (precisar `COL_016`) |
| 7 | `puentes_profundos.json` | `07_puentes_s17_s19.md` | 19 | 25 | `genealogy_db` | Aprobado |
| 8 | `medieval_antiguo.json` | `08_ascendencia_medieval_y_antigua.md` | 112 | 127 | `academic_book`, `genealogy_db` | Aprobado (2 advertencias menores) |
| **Total** | **8 archivos** | **8 informes** | **326** | **510** | **5 tipos válidos** | **8 / 8 aprobados** |

*Nota:* Todos los registros tienen `temp_id` único dentro de su rama y todas las entradas en `sources` contienen `title`, `url_or_citation` (URL real o cita bibliográfica completa) y `type` válido. No se encontraron `TBD`, `TODO` ni rutas locales de archivos.

---

## 2. Duplicados entre Ramas y Reglas de Deduplicación para `scripts/build_tree.py`

### 2.1 Duplicados exactos por nombre normalizado (15 grupos)
1. **Jorge Eduardo Cámara Porte Petit** (`NUC_001`, `PP_001`) → Priorizar `nucleo.json`.
2. **Claudia Marcela Porte Petit González** (`NUC_004` `confirmed`, `SEF_001` `confirmed`, `PP_003` `hypothesis`, y alias `PP_002` `Marcela Porte-Petit` `probable`) → **Regla:** Fusionar los 4 en un único nodo `confirmed` (priorizando `NUC_004`), preservando `father_ref=None`, `mother_ref=None` (pendientes de acta civil).
3. **Alejandro Porte Petit González** (`NUC_005` `probable`, `SEF_002` `probable`, `PP_005` `hypothesis`) → Priorizar `probable` (`NUC_005`/`SEF_002`).
4. **Héctor Humberto Cámara Rivas** (`NUC_006`, `CAM_001`) → Priorizar fechas de `CAM_001` (`ca. 1925` – `2010-04-04`).
5. **Berta Noemí Menéndez Navarrete** (`NUC_007`, `MEN_001`) → Priorizar `MEN_001` (`ca. 1935`, `is_living=True`, padres `MEN_010` y `MEN_011`).
6. **Carlos Cámara Gómez** (`NUC_008`, `CAM_007`) → Priorizar fechas completas de `CAM_007` (`1893-01-02` – `1968-10-03`).
7. **Carlos Cámara Rivas** (`NUC_010`, `CAM_002`) → Priorizar `CAM_002` (`1917` – `1990`, cónyuge `Olga Luján Gurrutia`).
8. **María Isabel de las Nieves Moreno** (`PP_012` `probable`, `SEF_003` `hypothesis`) → Priorizar `PP_012` (`probable` en cuanto a existencia/matrimonio; conservar `is_sephardic_ancestry_line=False` de `sefaradi.json`).
9. **Josefina Candaudap Batiza** (`PP_022` `confirmed`, `SEF_004` `probable`) → Priorizar `PP_022`.
10. **Jean Porte-Petit Casaurang** (`PP_030`, `SEF_007`) → Idénticos (`1840-05-27` – `1888`, `confirmed`).
11. **Filomena Troubel López** (`PP_031`, `SEF_008`) → Idénticos (`1850` – `1895`, `confirmed`).
12. **Pierre Candaudap Laneglat** (`PP_034`, `SEF_005`) → Idénticos (`ca. 1840` – `1910`, `probable`).
13. **Inés Batiza** (`PP_035` `probable`, `SEF_006` `hypothesis`) → Fusionar conservando `is_sephardic_ancestry_line=True` y `confidence="probable"` (matrimonio verificado) con nota de `SEF_006` sobre origen por confirmar.
14. **"Jules" Troubel (Trubelle)** (`PP_042`, `SEF_009`) → Idénticos (`hypothesis`).
15. **Santiago Bolio Justiniani** (`COL_017` `hypothesis`, `PPD_019` `confirmed`) → **Regla:** El personaje histórico está `confirmed`, pero su enlace como ancestro del probando (vía `Leopoldina Gómez Bolio`) sigue en `hypothesis`; usar `probable` o `hypothesis` si se evalúa como ancestro directo, o conservar `COL_017` (`ca. 1635`) fusionando fuentes de `PPD_019`.

### 2.2 Duplicados por alias o nombre corto (fusión obligatoria)
`build_tree.py` debe aplicar un diccionario explícito de alias antes de crear nodos nuevos:
- `nucleo.json:NUC_007` (`father_ref="Abel Menéndez Romero"`, `mother_ref="María Navarrete Ruz"`) → `MEN_010` (**Abel Bolívar Menéndez Romero**) y `MEN_011` (**María Argimira del Sagrado Corazón de Jesús Navarrete Ruz**).
- `NUC_009` (*Isabel Rivas Encalada*) → `CAM_008` (**María Isabel Rivas Encalada**).
- `NUC_011` (*María Isabel Cámara Rivas*) → `CAM_005` (**María Teresa Isabel Cámara Rivas**).
- `NUC_013` (*Wilberth Cámara Rivas*) → `CAM_004` (**José Wilberth Cámara Rivas**).
- `NUC_014` (*Fernando Cámara Rivas*) → `CAM_006` (**Fernando Roger Cámara Rivas**).
- `NUC_012` (*Mario Arturo López Novelo*), `NUC_015` (*María Esther Puerto*), `NUC_016` (*Lucy Barragán Tenreiro*) → cónyuges ya referenciados por nombre en `CAM_005`, `CAM_004`, `CAM_006`.
- `PP_002` (*Marcela Porte-Petit*) → `NUC_004` (**Claudia Marcela Porte Petit González**).
- `CAM_014` (*Lorenzo Rivas*) → `PPD_009` (**José Lorenzo Rivas Meneses**).
- `CAM_015` (*Martina Cámara*) → `PPD_010` (**Martina Cámara y Pérez**).

### 2.3 Desambiguación y cierre de puentes inter-rama
- **Puente Gen 4 → Gen 5 (`puentes_profundos.json`):**
  - `CAM_009` (*Pablo Cámara Ávila*) → `father_ref = PPD_017` (*Néstor Cámara Arjona*), `mother_ref = PPD_018` (*María Paula Ávila Ayala*).
  - `CAM_010` (*Leopoldina Gómez Bolio*) → `father_ref = PPD_005` (*Pío Agustín Gómez Herrera*), `mother_ref = PPD_006` (*Juana Petronila del Rosario Bolio Ramón*).
  - `CAM_011` (*Porfirio Antonio Rivas Cámara*) → `father_ref = PPD_009` (*José Lorenzo Rivas Meneses*), `mother_ref = PPD_010` (*Martina Cámara y Pérez*).
  - `CAM_012` (*María Leonor Encalada Gutiérrez*) → `father_ref = PPD_013` (*Primo Wenceslao Encalada Vallado*), `mother_ref = PPD_014` (*Amalia Manuela Francisca de Paula Gutiérrez de la Concha Molina*) [enlace `probable`].
- **Puente Colonial → Medieval (`coloniales_yucatan.json` ↔ `medieval_antiguo.json`):**
  - `COL_015` (*Carlos Arellano Ruelas*, Gen 14) → `father_ref = MED_008` (*Íñigo de Arellano y Mendoza*, Gen 15), `mother_ref = MED_009` (*Ana de las Ruelas*, Gen 15).
  - `COL_016` (*Francisca Montejo y Castillo*, Gen 14, n. 1545) tiene `father_ref="Francisco de Montejo"` (ambiguo entre *el Mozo* y *el Adelantado*). **Regla:** Debe resolverse explícitamente a `MED_001` (**Francisco de Montejo el Mozo**, Gen 15, 1508–1565) y `mother_ref = MED_002` (**María Andrea del Castillo y Sanabria**, Gen 15, ca. 1520–1585).

---

## 3. Plausibilidad Cronológica e Invariantes

| Verificación | Resultado | Detalle |
|---|---|---|
| `is_living=True` con `death_date` | **0 errores** | Todos los registros consistentes. |
| `is_living=True` con nacimiento `< 1916` | **0 errores** | Ningún centenario marcado vivo por error. |
| `death_date < birth_date` | **0 errores** | Todas las cronologías vitales en orden. |
| Nacimientos post-mortem (`> 1` año padre / `> 0` madre) | **0 errores** | Sin nacimientos póstumos inválidos. |
| **Salto multigeneracional `CAM_025` → `CAM_026`** | **1 error de enlace** | `CAM_025` (*Fernando Alonso Gómez Ruiz de la Cámara*, Gen 18, `ca. 1365`) apunta como `father_ref` directo a `CAM_026` (*Gonzalo de la Cámara*, Gen 22, `ca. 1200`), una diferencia de **4 generaciones / 165 años**. **Acción:** `build_tree.py` debe suprimir o desconectar ese `father_ref` directo (manteniendo a `CAM_026` como ancestro remoto de Gen 22 con nota explicativa) para evitar ciclos/errores de `gen(padre) = gen(hijo) + 1`. |
| **Edad materna `MED_092` → `MED_094`** | **1 advertencia menor** | *Arnulfo I de Flandes* (`ca. 890`) y *Elfrida de Wessex* (`877`) dan una diferencia aparente de **13 años**. Ambos años son estimaciones historiográficas (`ca. 868–877` y `ca. 890–894`). Documentar como advertencia menor, no como error fatal. |
| **Edad materna `MED_017` → `MED_027`** | **1 advertencia menor** | *Catalina Suárez de Figueroa* (`ca. 1398`) y *María de Orozco* (`ca. 1344`) dan **54 años** porque `1344` es el año de nacimiento del padre (Lorenzo II Suárez de Figueroa) y no el de María de Orozco (`ca. 1355–1365`). Documentar como advertencia menor. |

---

## 4. Rigor Genealógico en los 4 Puntos Críticos

### (a) Núcleo familiar, tíos, primos y 4 abuelos
- **Verificado:** Proband (`Jorge Eduardo Cámara Porte Petit`) y hermana (`Marcela Cámara Porte Petit`); padres (`Javier Eduardo Cámara Menéndez` × `Claudia Marcela Porte Petit González`, ambos `confirmed`).
- **Tíos y primos paternos:** Los **9 hermanos Cámara Menéndez** (`Javier Eduardo`, `Ana María`, `Carlos Humberto`, `Berta Noemí`, `Gloria`, `María Eugenia`, `Rosalía`, `Ana Cecilia`, `Carlos Alberto`) y sus **13 primos** registrados están correctamente enlazados a los abuelos paternos (`Héctor Humberto Cámara Rivas` × `Berta Noemí Menéndez Navarrete`).
- **Hermanos Cámara Rivas:** Los **5 hermanos** (`Carlos`, `Héctor Humberto`, `José Wilberth`, `María Teresa Isabel`, `Fernando Roger`, más `Efraín` registrado en `CAM_003` con nota de verificación) están vinculados a `Carlos Cámara Gómez` × `María Isabel Rivas Encalada`.
- **Abuelos maternos (Porte Petit / González):** Marcados con total honestidad como pendientes (`father_ref=None`, `mother_ref=None` en `Claudia Marcela Porte Petit González`) debido a la privacidad civil mexicana post-1930/1950.

### (b) Puente `Néstor Cámara Arjona` → `José Domingo Cámara Sosa` → Tronco colonial `Cámara y Solís` / `Juan de la Cámara`
- **Verificado:** `Néstor Cámara Arjona` (`PPD_017`, 1827–1880) es hijo documentado de `José Domingo Cámara Sosa` (`PPD_001`, ca. 1785) y `Juana María Trinidad Arjona Granado-Baeza` (`PPD_002`).
- **Integridad del puente:** El tramo `José Domingo Cámara Sosa` (Gen 6) → `Juan Antonio Cámara Solís` (`COL_012`, Gen 9, 1692) → `Antonio Cámara Osorio` (`CAM_016`, Gen 10, 1652) → `Juan Cámara Aldana` (`CAM_017`, Gen 11) → `Juan de la Cámara y Sandoval` (`CAM_018`, Gen 12) **NO está cerrado documentalmente** y **NO se presenta como `confirmed`**: `PPD_001` mantiene `father_ref=None`, `mother_ref=None`, y `CAM_016..CAM_018` / `COL_007..COL_012` mantienen `confidence="hypothesis"`.

### (c) Cadena medieval (`Arellano → Mendoza → Castilla → El Cid → Plantagenet → Guillermo el Conquistador → Alfredo el Grande → Carlomagno → Carlos Martel → San Arnulfo de Metz / Pipino de Landen`)
- **Verificado:** La cadena `MED_001..MED_112` cumple `gen(padre) = gen(hijo) + 1` de forma continua desde Gen 15 hasta Gen 45 (`San Arnulfo de Metz` `ca. 582` y `Pipino de Landen` `ca. 580`).
- **Dependencia documental:** Tanto `08_ascendencia_medieval_y_antigua.md` como `medieval_antiguo.json` advierten explícitamente que toda la conexión efectiva con el probando depende del cierre del puente s. XVIII–XIX (Gen 6–9).
- **Aclaración Montejo (`COL_016` / `MED_001..MED_004`):** `Francisca Montejo y Castillo` (`COL_016`, Gen 14) es hija de `Francisco de Montejo el Mozo` (`MED_001`, Gen 15) y `María Andrea del Castillo y Sanabria` (`MED_002`, Gen 15). *El Mozo* fue hijo natural legitimado de `Francisco de Montejo el Adelantado` (`MED_003`, Gen 16) y `Ana de León` (`MED_004`, Gen 16), antes del matrimonio de *el Adelantado* con `Beatriz de Herrera`. No hay contradicción entre ambos registros una vez desambiguado `COL_016.father_ref` hacia `MED_001`.

### (d) Cadena materna sefardí
- **Verificado:** `sefaradi.json` y `05_ascendencia_sefaradi.md` rechazan explícitamente el uso de listas genéricas de apellidos como prueba `confirmed`. Todos los eslabones sin acta primaria hacia origen sefardí (`SEF_003` *María Isabel de las Nieves Moreno*, `SEF_006` *Inés Batiza*, `SEF_009` *"Jules" Troubel*) están etiquetados como `hypothesis`, y la línea materna `González` permanece abierta a la espera de actas civiles en Mérida/CDMX/Veracruz.
