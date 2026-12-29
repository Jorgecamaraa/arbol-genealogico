#!/usr/bin/env python3
"""
Valida data/arbol_completo.json y data/arbol_camara_porte_petit.ged:
  - Integridad referencial (0 IDs rotos)
  - Aciclicidad padre-hijo (0 ciclos)
  - Consistencia cronológica y generacional
  - Fuentes obligatorias en cada individuo
  - Validez sintáctica y referencial GEDCOM 5.5.1
  - Conectividad verificada desde I0001
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JSON_PATH = ROOT / "data" / "arbol_completo.json"
GED_PATH = ROOT / "data" / "arbol_camara_porte_petit.ged"


def parse_year(d: str | None) -> tuple[int | None, bool]:
    if not d:
        return None, False
    s = str(d).strip()
    is_approx = any(tok in s.lower() for tok in ("ca", "~", "<", ">", "aprox", "hacia", "entre"))
    m = re.search(r"\b(\d{3,4})\b", s)
    return (int(m.group(1)) if m else None), is_approx


def validate_json(data: dict) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    individuals = data.get("individuals", [])
    families = data.get("families", [])
    id_map = {ind["id"]: ind for ind in individuals}
    fam_map = {fam["id"]: fam for fam in families}

    if "I0001" not in id_map:
        errors.append("Falta el probando obligatorio I0001.")
        return errors, warnings

    # 1. Integridad referencial y fuentes
    for ind in individuals:
        iid = ind["id"]
        for pf in ("father_id", "mother_id"):
            pid = ind.get(pf)
            if pid and pid not in id_map:
                errors.append(f"{iid}: {pf}={pid} no existe.")
        for sid in ind.get("spouse_ids", []):
            if sid not in id_map:
                errors.append(f"{iid}: spouse_id={sid} no existe.")
        for cid in ind.get("children_ids", []):
            if cid not in id_map:
                errors.append(f"{iid}: child_id={cid} no existe.")
        fcid = ind.get("family_as_child_id")
        if fcid and fcid not in fam_map:
            errors.append(f"{iid}: family_as_child_id={fcid} no existe.")
        for fsid in ind.get("families_as_spouse_ids", []):
            if fsid not in fam_map:
                errors.append(f"{iid}: families_as_spouse_ids={fsid} no existe.")

        srcs = ind.get("sources") or []
        if not srcs:
            errors.append(f"{iid} ({ind.get('full_name')}): sources vacío.")
        for s in srcs:
            cit = (s.get("url_or_citation") or "").strip()
            if not cit:
                errors.append(f"{iid}: fuente sin url_or_citation.")
            elif cit.startswith("/home/") or cit.startswith("file://"):
                errors.append(f"{iid}: fuente con ruta local prohibida ({cit}).")

    for fam in families:
        fid = fam["id"]
        for role in ("husband_id", "wife_id"):
            pid = fam.get(role)
            if pid and pid not in id_map:
                errors.append(f"{fid}: {role}={pid} no existe.")
        for ch in fam.get("children_ids", []):
            if ch not in id_map:
                errors.append(f"{fid}: child_id={ch} no existe.")

    # 2. Detección de ciclos dirigidos padre/madre -> hijo
    # Estado: 0=no visitado, 1=en pila, 2=completado
    state: dict[str, int] = {}

    def dfs(node: str):
        st = state.get(node, 0)
        if st == 1:
            errors.append(f"Ciclo dirigido detectado en {node}.")
            return
        if st == 2:
            return
        state[node] = 1
        for ch in id_map[node].get("children_ids", []):
            if ch in id_map:
                dfs(ch)
        state[node] = 2

    for iid in id_map:
        if state.get(iid, 0) == 0:
            dfs(iid)

    # 3. Verificaciones cronológicas y generacionales
    for ind in individuals:
        iid = ind["id"]
        c_gen = ind.get("generation_from_proband")
        c_by, c_approx = parse_year(ind.get("birth_date"))
        c_dy, _ = parse_year(ind.get("death_date"))

        if c_by and c_dy and c_dy < c_by:
            errors.append(f"{iid} ({ind['full_name']}): death_date ({c_dy}) < birth_date ({c_by}).")

        if ind.get("is_living") and ind.get("death_date"):
            errors.append(f"{iid} ({ind['full_name']}): is_living=True pero tiene death_date={ind['death_date']}.")

        for role, p_field in (("padre", "father_id"), ("madre", "mother_id")):
            pid = ind.get(p_field)
            if not pid or pid not in id_map:
                continue
            par = id_map[pid]
            p_gen = par.get("generation_from_proband")
            if c_gen is not None and p_gen is not None and p_gen != c_gen + 1:
                errors.append(
                    f"Generación inconsistente: {iid} ({ind['full_name']}, gen={c_gen}) "
                    f"-> {role} {pid} ({par['full_name']}, gen={p_gen})."
                )

            p_by, p_approx = parse_year(par.get("birth_date"))
            p_dy, p_d_approx = parse_year(par.get("death_date"))

            if p_by and c_by:
                age = c_by - p_by
                if age < 12:
                    if p_approx or c_approx:
                        warnings.append(
                            f"Edad {role} ca. baja ({age} años): {par['full_name']} ({p_by}) -> {ind['full_name']} ({c_by})"
                        )
                    else:
                        errors.append(
                            f"Imposibilidad cronológica ({age} años): {pid} {par['full_name']} ({p_by}) -> {iid} {ind['full_name']} ({c_by})"
                        )
                elif age < 14:
                    warnings.append(
                        f"Edad {role} <14 ({age} años): {par['full_name']} ({p_by}) -> {ind['full_name']} ({c_by})"
                    )
                elif role == "madre" and age > 52:
                    warnings.append(
                        f"Edad madre >52 ({age} años): {par['full_name']} ({p_by}) -> {ind['full_name']} ({c_by})"
                    )
                elif role == "padre" and age > 75:
                    warnings.append(
                        f"Edad padre >75 ({age} años): {par['full_name']} ({p_by}) -> {ind['full_name']} ({c_by})"
                    )

            if p_dy and c_by and not (p_d_approx or c_approx):
                limit = p_dy + (1 if role == "padre" else 0)
                if c_by > limit:
                    errors.append(
                        f"Nacimiento tras fallecimiento de {role}: {iid} {ind['full_name']} ({c_by}) > {pid} {par['full_name']} (†{p_dy})"
                    )

    # 4. Conectividad verificada desde I0001
    proband = id_map["I0001"]
    dad = id_map.get(proband.get("father_id") or "")
    mom = id_map.get(proband.get("mother_id") or "")
    if not dad or not mom:
        errors.append("I0001 debe tener padre y madre conectados.")
    else:
        # Hermana Marcela
        siblings = [id_map[c]["full_name"] for c in dad.get("children_ids", [])]
        if not any("Marcela" in s for s in siblings):
            errors.append("No se encontró a la hermana Marcela Cámara Porte Petit conectada al padre.")

        # 9 tíos Cámara Menéndez (hijos de Héctor Humberto Cámara Rivas y Berta Noemí Menéndez Navarrete)
        gf_pat = id_map.get(dad.get("father_id") or "")
        gm_pat = id_map.get(dad.get("mother_id") or "")
        if not gf_pat or not gm_pat:
            errors.append("Faltan abuelos paternos (Héctor Humberto Cámara Rivas / Berta Noemí Menéndez Navarrete).")
        else:
            uncles_count = len(gf_pat.get("children_ids", []))
            if uncles_count < 9:  # Javier Eduardo + 8 hermanos Cámara Menéndez = 9 hijos documentados
                errors.append(f"Se esperaban >=9 hijos (Javier + 8 hermanos Cámara Menéndez) de Héctor Humberto Cámara Rivas, hay {uncles_count}.")

            # 5 hermanos Cámara Rivas (hijos de Carlos Cámara Gómez y María Isabel Rivas Encalada)
            ggf = id_map.get(gf_pat.get("father_id") or "")
            if not ggf:
                errors.append("Falta bisabuelo Carlos Cámara Gómez.")
            else:
                cr_count = len(ggf.get("children_ids", []))
                if cr_count < 6:  # Héctor Humberto + 5 hermanos = 6
                    errors.append(f"Se esperaban >=6 hijos Cámara Rivas de Carlos Cámara Gómez, hay {cr_count}.")

    return errors, warnings


def validate_gedcom(ged_path: Path) -> list[str]:
    errors: list[str] = []
    if not ged_path.exists():
        return [f"No existe el archivo GEDCOM: {ged_path}"]

    text = ged_path.read_text(encoding="utf-8")
    lines = [ln for ln in text.splitlines() if ln.strip()]
    if not lines:
        return ["Archivo GEDCOM vacío."]

    if lines[0].strip() != "0 HEAD":
        errors.append(f"GEDCOM debe iniciar con '0 HEAD', inicia con '{lines[0]}'.")
    if lines[-1].strip() != "0 TRLR":
        errors.append(f"GEDCOM debe terminar con '0 TRLR', termina con '{lines[-1]}'.")

    defined_xrefs = set()
    used_xrefs = set()
    indi_count = 0
    fam_count = 0

    for idx, ln in enumerate(lines, start=1):
        m = re.match(r"^(\d+)\s+(?:(@[^@]+@)\s+)?([A-Z0-9_]+)(?:\s+(.*))?$", ln)
        if not m:
            errors.append(f"Línea GEDCOM {idx} inválida: {ln[:80]}")
            continue
        lvl, xref, tag, val = int(m.group(1)), m.group(2), m.group(3), (m.group(4) or "").strip()
        if lvl == 0 and xref:
            defined_xrefs.add(xref)
            if tag == "INDI":
                indi_count += 1
            elif tag == "FAM":
                fam_count += 1
        if val and re.fullmatch(r"@[^@]+@", val):
            used_xrefs.add(val)

    missing_xrefs = sorted(used_xrefs - defined_xrefs)
    if missing_xrefs:
        errors.append(f"Referencias GEDCOM no definidas: {missing_xrefs[:10]}")

    if indi_count == 0 or fam_count == 0:
        errors.append(f"GEDCOM incompleto: INDI={indi_count}, FAM={fam_count}.")

    return errors


def main():
    if not JSON_PATH.exists():
        print(f"ERROR: No existe {JSON_PATH}", file=sys.stderr)
        sys.exit(1)

    with open(JSON_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    j_errs, j_warns = validate_json(data)
    g_errs = validate_gedcom(GED_PATH)

    all_errs = j_errs + g_errs
    stats = data.get("stats", {})

    print("=== VALIDACIÓN DEL ÁRBOL GENEALÓGICO ===")
    print(f"Individuos: {stats.get('total_individuals')} | Familias: {stats.get('total_families')} | Fuentes únicas: {stats.get('total_unique_sources')}")
    print(f"Generaciones: Gen {stats.get('min_generation')} -> Gen {stats.get('max_generation')} ({stats.get('earliest_century')} -> {stats.get('latest_century')})")
    print(f"Ahnentafel conectados: {stats.get('ahnentafel_count')} | Confianza: {stats.get('by_confidence')}")
    print(f"Advertencias cronológicas menores: {len(j_warns)}")
    for w in j_warns[:10]:
        print(f"  [WARN] {w}")

    if all_errs:
        print(f"\nERRORES FATALES ({len(all_errs)}):", file=sys.stderr)
        for e in all_errs:
            print(f"  [ERR] {e}", file=sys.stderr)
        sys.exit(1)

    print("\nRESULTADO: OK (0 errores fatales, integridad JSON y GEDCOM 5.5.1 verificada)")
    sys.exit(0)


if __name__ == "__main__":
    main()
