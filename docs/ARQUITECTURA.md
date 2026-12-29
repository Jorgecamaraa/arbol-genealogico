# Arquitectura Técnica del Árbol Genealógico

## 1. Modelo de datos unificado (`data/arbol_completo.json`)
El sistema parte de 9 archivos fuente modulares en `data/branches/*.json` y los compila en un único grafo normalizado (`data/arbol_completo.json`), diseñado para evitar colisiones de identificadores temporales (`temp_id`) y preservar la trazabilidad completa de fuentes y niveles de confianza.

### Estructura raíz de `data/arbol_completo.json`
- `metadata`: Fecha de compilación, versión del esquema, probando (`I0001`), archivos fuente procesados y reglas aplicadas.
- `stats`: Métricas globales calculadas automáticamente:
  - `total_individuals`, `total_families`, `total_unique_sources`
  - `min_generation`, `max_generation`, `earliest_century`, `latest_century`
  - `by_branch` (conteo por `branch_primary`)
  - `by_confidence` (`confirmed`, `probable`, `hypothesis`)
  - `by_century` (distribución histórica de individuos por siglo)
  - `ahnentafel_count` (ancestros directos conectados sin saltos al probando)
- `individuals`: Lista ordenada por ID canónico (`I0001`, `I0002`, …). Cada registro incluye:
  - Identificación: `id`, `merged_temp_ids`, `branch_primary`, `lineage_tags`.
  - Datos vitales: `full_name`, `given_names`, `surname_paternal`, `surname_maternal`, `sex`, `birth_date`, `birth_place`, `death_date`, `death_place`, `is_living`.
  - Posición genealógica: `generation_from_proband`, `ahnentafel` (entero o `null`), `relationship_to_proband`, `is_sephardic_ancestry_line`.
  - Grafo relacional: `father_id`, `mother_id`, `spouse_ids`, `children_ids`, `family_as_child_id`, `families_as_spouse_ids`.
  - Respaldo: `confidence`, `bio_notes`, `sources` (deduplicadas), `external_refs_unresolved` (referencias textuales a cónyuges o padres aún sin ficha propia).
- `families`: Lista de núcleos familiares `F0001`, `F0002`, … con `husband_id`, `wife_id`, `children_ids` y `marriage_notes` cuando aplica.

## 2. Resolución intra-rama, deduplicación y canonicalización de IDs
1. **Resolución intra-rama primero:** Antes de mezclar individuos de distintos archivos, `build_tree.py` convierte cada `temp_id` en una clave cualificada `<branch_file>::<temp_id>` y resuelve sus `father_ref`, `mother_ref` y `spouse_refs` internos. Esto elimina cualquier riesgo de colisión si dos ramas reutilizaran un prefijo.
2. **Normalización y detección de duplicados inter-rama:**
   - Se normalizan los nombres eliminando diacríticos, signos de puntuación y espacios redundantes, aplicando además un diccionario explícito de alias documentados (por ejemplo, `Lorenzo Rivas` ↔ `José Lorenzo Rivas Meneses`; `Martina Cámara` ↔ `Martina Cámara y Pérez`; `Juan de la Cámara` ↔ `Juan Gómez Ruiz de la Cámara`; `Francisco de Montejo` ↔ `Francisco de Montejo el Mozo`).
   - Se valida compatibilidad cronológica y generacional antes de fusionar dos nodos en una misma entidad canónica.
3. **Fusión con prioridad editorial:**
   - Al fusionar dos o más registros, se aplica un orden de prioridad por rama (`nucleo` > `gonzalez_azuela` > `menendez_navarrete` > `porte_petit` > `camara_rivas` > `puentes_profundos` > `coloniales_yucatan` > `medieval_antiguo` > `sefaradi`) para seleccionar campos escalares cuando existen múltiples valores, prefiriendo además fechas completas (`YYYY-MM-DD`) sobre años aproximados (`ca. YYYY`) o nulos.
   - `sources`, `lineage_tags`, `spouse_refs` y `bio_notes` se combinan sin duplicados.
   - Para `confidence`, prevalece el nivel de mayor respaldo documental cuando la fusión proviene de una rama verificada, respetando las degradaciones explícitas de auditoría (ej. puente s. XVIII–XIX o línea materna abierta).
4. **Puentes inter-rama explícitos:**
   - `Pablo Cámara Ávila` (Gen 4) enlaza con `Néstor Cámara Arjona` (`PPD_017`, Gen 5) y `María Paula Ávila Ayala` (`PPD_018`, Gen 5).
   - `Leopoldina Gómez Bolio` (Gen 4) enlaza con `Pío Agustín Gómez Herrera` (`PPD_005`) y `Juana Petronila del Rosario Bolio Ramón` (`PPD_006`).
   - `Porfirio Antonio Rivas Cámara` (Gen 4) enlaza con `José Lorenzo Rivas Meneses` (`PPD_009`) y `Martina Cámara y Pérez` (`PPD_010`).
   - `María Leonor Encalada Gutiérrez` (Gen 4) enlaza con `Primo Wenceslao Encalada Vallado` (`PPD_013`) y `Amalia Manuela Francisca de Paula Gutiérrez de la Concha Molina` (`PPD_014`).
   - `Carlos Arellano Ruelas` (`COL_015`, Gen 14) y `Francisca Montejo y Castillo` (`COL_016`, Gen 14) enlazan con `medieval_antiguo.json` (`Íñigo de Arellano y Mendoza`, `Ana de las Ruelas`, `Francisco de Montejo el Mozo`, `María Andrea del Castillo y Sanabria`).
5. **Asignación de IDs canónicos:**
   - `I0001` queda reservado invariablemente para **Jorge Eduardo Cámara Porte Petit**.
   - El resto de individuos se ordena determinísticamente por generación ascendente, número de Ahnentafel y nombre normalizado, asignando `I0002`…`I####`.

## 3. Cálculo de `Ahnentafel` y consistencia generacional
- A partir de `I0001` (`ahnentafel = 1`), se recorre recursivamente el árbol binario ascendente:
  - Padre de `n` → `2 * n`
  - Madre de `n` → `2 * n + 1`
- Solo reciben número `ahnentafel` los **ancestros directos conectados sin saltos** hasta `I0001`. En caso de colapso de pedigrí (implex/endogamia medieval, donde un mismo ancestro aparece por dos rutas), se conserva el menor número de Ahnentafel (`min`).
- Los tíos, primos, cónyuges colaterales y cadenas desconectadas (como el bloque colonial/medieval separado por la brecha s. XVIII–XIX) mantienen `ahnentafel = null` hasta que exista puente documental continuo, evitando asignar numeración falsa.

## 4. Exportación GEDCOM 5.5.1 UTF-8 (`data/arbol_camara_porte_petit.ged`)
El compilador genera un archivo **GEDCOM 5.5.1** válido en codificación `UTF-8`:
- Cabecera `0 HEAD` con `GEDC` (`VERS 5.5.1`, `FORM LINEAGE-LINKED`), `CHAR UTF-8` y `SUBM`.
- Registros `0 @I####@ INDI` con `NAME Given /Surname/`, `SEX`, `BIRT` (`DATE`, `PLAC`), `DEAT` (`DATE`, `PLAC`), enlaces familiares `FAMC`/`FAMS`, notas `NOTE` (nivel de confianza, generación, observaciones) y referencias `SOUR @S####@`.
- Registros `0 @F####@ FAM` con `HUSB`, `WIFE` y `CHIL`.
- Registros `0 @S####@ SOUR` deduplicados con `TITL` y `NOTE` (URL o cita archivística).
- Cierre obligatorio `0 TRLR`.

## 5. Pipeline de visualización PNG + HTML
- `scripts/render_tree_png.py` consume `data/arbol_completo.json` y renderiza con **Pillow (`PIL`)** un lienzo de alta resolución (`3200x2200` px) con estética archivística (pergamino `#F7F4EC`), dividido en Pedigrí Nuclear/4 Líneas (Gen 0–6) y 4 Pilares Profundos (hasta s. VI, Gen 45), marcando con línea punteada los puentes pendientes.
- El mismo modelo `data/arbol_completo.json` sirve como fuente única de verdad para cualquier visor interactivo HTML/JS futuro sin duplicar lógica de datos.
