# AGENTS.md — Árbol Genealógico Cámara Porte Petit

## 1. Objetivo del proyecto
Construir, verificar y compilar el árbol genealógico integral y documentado de **Jorge Eduardo Cámara Porte Petit** (probando, Gen 0), unificando sus líneas paternas (Cámara, Rivas, Menéndez, Navarrete y enlaces coloniales/medievales) y maternas (Porte-Petit, Candaudap, Troubel, González), con especial atención documental al objetivo de investigar la posible **ascendencia judía sefardí por el lado materno** (**Claudia Marcela Porte Petit González**, Gen 1).

## 2. Mapa de directorios
- `research/`: Reportes narrativos por rama (`01_nucleo_y_tios.md` a `09_rama_gonzalez_azuela.md`) y auditoría independiente de fuentes (`99_auditoria_fuentes.md`).
- `data/branches/`: Datasets JSON modulares por rama (`nucleo.json`, `gonzalez_azuela.json`, `menendez_navarrete.json`, `porte_petit.json`, `camara_rivas.json`, `sefaradi.json`, `coloniales_yucatan.json`, `puentes_profundos.json`, `medieval_antiguo.json`).
- `data/`: Archivos compilados unificados:
  - `data/arbol_completo.json`: Grafo genealógico completo, deduplicado, con IDs canónicos (`I0001`…), familias (`F0001`…), `ahnentafel` y bloque `stats`.
  - `data/arbol_camara_porte_petit.ged`: Exportación estándar **GEDCOM 5.5.1** en UTF-8.
- `scripts/`: Herramientas en Python 3 para compilación, validación y visualización:
  - `scripts/build_tree.py`: Ingesta de `data/branches/*.json`, resolución intra-rama e inter-rama, deduplicación, cálculo de `ahnentafel` y exportación JSON + GEDCOM.
  - `scripts/validate_tree.py`: Verificación de integridad referencial, aciclicidad, cronología, fuentes obligatorias y validez GEDCOM 5.5.1.
  - `scripts/render_tree_png.py`: Generación del diagrama editorial de alta resolución `docs/arbol_genealogico.png`.
- `docs/`: Documentación técnica, metodología genealógica, guía de fuentes sefardíes y visualizaciones (`docs/arbol_genealogico.png`).

## 3. Reglas estrictas de integridad genealógica
1. **Solo fuentes públicas y citas verificables:** Todo individuo debe incluir `sources` no vacío con `title`, `url_or_citation` y `type` (`primary`, `obituary`, `press`, `genealogy_db`, `academic_book`). No inventar fechas, actas ni URLs.
2. **Escala de confianza:**
   - `confirmed`: Respaldado por acta civil/parroquial, esquela contemporánea o fuente académica primaria concordante.
   - `probable`: Alta verosimilitud por convergencia de fuentes secundarias o clúster familiar, pendiente de acta primaria directa.
   - `hypothesis`: Hipótesis de trabajo abierta o línea pendiente de puente documental (ej. brechas post-1930 por privacidad civil o entronques s. XVIII–XIX).
3. **Invariantes cronológicas:**
   - Edad mínima parental al nacimiento de un hijo ≥ 14 años; alerta si padre > 75 o madre > 52 años.
   - Ningún hijo nacido después del fallecimiento de la madre ni > 1 año tras el fallecimiento del padre.
   - Consistencia generacional: `gen(padre/madre) == gen(hijo) + 1`, y consistencia entre `is_living` y `death_date`.
4. **Anti-homonimia:** Nunca fusionar homónimos (ej. *Juan de la Cámara* padre/hijo o homónimos *Cámara Sosa*) sin corroboración cronológica, geográfica y de cónyuge/hijos.
5. **Prohibición de listas genéricas de apellidos como prueba sefardí:** Ningún apellido (ej. *González*, *López*, *Cámara*, *Porte-Petit*) se marca como ascendencia sefardí `confirmed` sin documentación archivística específica (actas civiles/parroquiales, AGN Inquisición, CDIJUM, registros comunitarios de Bayona/Burdeos/México).
6. **Distinción explícita entre puentes confirmados y cadenas coloniales/medievales:** La cadena colonial/medieval (`Juan de la Cámara`, `Montejo`, `Arellano`, `Mendoza`, realeza ibérica/europea, `Carlomagno`, `San Arnulfo de Metz`) está documentada internamente, pero su enlace ascendente con `José Domingo Cámara Sosa` (Gen 6, s. XVIII–XIX) permanece como **puente pendiente de acta parroquial** (representado con línea punteada en los diagramas y nivel correspondiente en datos).

## 4. Esquema JSON de `data/branches/*.json`
Cada archivo de rama contiene metadatos (`branch_id`, `owner_worker`, `updated_at`, o `metadata`), `open_questions` y `persons` (lista de individuos):
```json
{
  "temp_id": "NUC_001",
  "full_name": "Jorge Eduardo Cámara Porte Petit",
  "given_names": "Jorge Eduardo",
  "surname_paternal": "Cámara",
  "surname_maternal": "Porte Petit",
  "sex": "M",
  "birth_date": null,
  "birth_place": "Mérida, Yucatán, México",
  "death_date": null,
  "death_place": null,
  "is_living": true,
  "generation_from_proband": 0,
  "relationship_to_proband": "Proband",
  "lineage_tags": ["camara", "porte_petit"],
  "is_sephardic_ancestry_line": false,
  "father_ref": "NUC_003",
  "mother_ref": "NUC_004",
  "spouse_refs": [],
  "bio_notes": "...",
  "confidence": "confirmed",
  "sources": [
    {
      "title": "...",
      "url_or_citation": "...",
      "type": "press"
    }
  ]
}
```

## 5. Flujo de compilación, validación y renderizado
Ejecutar siempre desde la raíz del repositorio en este orden:
```bash
python3 scripts/build_tree.py && python3 scripts/validate_tree.py && python3 scripts/render_tree_png.py
```
- `build_tree.py` debe finalizar sin errores y generar `data/arbol_completo.json` y `data/arbol_camara_porte_petit.ged`.
- `validate_tree.py` debe retornar **exit code `0`** (cero IDs rotos, cero ciclos, fuentes completas y GEDCOM válido).
- `render_tree_png.py` actualiza `docs/arbol_genealogico.png` leyendo directamente las métricas y nodos de `data/arbol_completo.json`.
