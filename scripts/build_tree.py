#!/usr/bin/env python3
"""
Compila los archivos modulares de data/branches/*.json en:
  - data/arbol_completo.json
  - data/arbol_camara_porte_petit.ged (GEDCOM 5.5.1 UTF-8)
"""

import glob
import json
import os
import re
import unicodedata
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BRANCHES_DIR = ROOT / "data" / "branches"
OUT_JSON = ROOT / "data" / "arbol_completo.json"
OUT_GED = ROOT / "data" / "arbol_camara_porte_petit.ged"

BRANCH_PRIORITY = [
    "nucleo",
    "gonzalez_azuela",
    "menendez_navarrete",
    "porte_petit",
    "camara_rivas",
    "puentes_profundos",
    "coloniales_yucatan",
    "medieval_antiguo",
    "sefaradi",
]

CONFIDENCE_RANK = {"confirmed": 3, "probable": 2, "hypothesis": 1}

MONTH_MAP = {
    "01": "JAN", "02": "FEB", "03": "MAR", "04": "APR",
    "05": "MAY", "06": "JUN", "07": "JUL", "08": "AUG",
    "09": "SEP", "10": "OCT", "11": "NOV", "12": "DEC",
}

# Alias canónicos documentados para resolución inter-rama y deduplicación
NAME_ALIASES = {
    "lorenzo rivas": "jose lorenzo rivas meneses",
    "martina camara": "martina camara y perez",
    "juan gomez ruiz de la camara": "juan de la camara",
    "francisco de montejo": "francisco de montejo el mozo",
    "abel menendez romero": "abel bolivar menendez romero",
    "maria navarrete ruz": "maria argimira del sagrado corazon de jesus navarrete ruz",
    "isabel rivas encalada": "maria isabel rivas encalada",
    "maria isabel camara rivas": "maria teresa isabel camara rivas",
    "wilberth camara rivas": "jose wilberth camara rivas",
    "fernando camara rivas": "fernando roger camara rivas",
    "marcela porte-petit": "claudia marcela porte petit gonzalez",
    "marcela porte petit": "claudia marcela porte petit gonzalez",
    "luz maria azuela rivera": "maria de la luz azuela rivera",
    "mariano azuela gonzalez": "jose mariano azuela gonzalez",
    "carmen rivera torre": "maria del carmen rivera torre",
    "carmen rivera de la torre": "maria del carmen rivera torre",
    "evaristo azuela camarena": "jose evaristo azuela camarena",
}


def norm_text(s: str | None) -> str:
    if not s:
        return ""
    s = unicodedata.normalize("NFD", str(s))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r'["\'“”‘’().,]', " ", s.lower())
    return " ".join(s.split())


def canonical_name_key(s: str | None) -> str:
    k = norm_text(s)
    return NAME_ALIASES.get(k, k)


def extract_year(date_str: str | None) -> int | None:
    if not date_str:
        return None
    m = re.search(r"\b(\d{3,4})\b", str(date_str))
    if m:
        return int(m.group(1))
    return None


def date_precision_score(date_str: str | None) -> int:
    if not date_str:
        return 0
    s = str(date_str).strip()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        return 5
    if re.fullmatch(r"\d{4}-\d{2}", s):
        return 4
    if re.fullmatch(r"\d{3,4}", s):
        return 3
    if "ca." in s.lower() or "~" in s or "<" in s or ">" in s:
        return 2
    return 1


def branch_prio_idx(branch_id: str) -> int:
    try:
        return BRANCH_PRIORITY.index(branch_id)
    except ValueError:
        return len(BRANCH_PRIORITY)


def get_branch_id(data: dict, filepath: Path) -> str:
    if "branch_id" in data and data["branch_id"]:
        return data["branch_id"]
    if "metadata" in data and isinstance(data["metadata"], dict):
        if data["metadata"].get("branch_id"):
            return data["metadata"]["branch_id"]
    return filepath.stem


def load_all_branches() -> list[tuple[str, dict]]:
    files = sorted(glob.glob(str(BRANCHES_DIR / "*.json")))
    loaded = []
    for fpath in files:
        p = Path(fpath)
        with open(p, "r", encoding="utf-8") as f:
            data = json.load(f)
        bid = get_branch_id(data, p)
        loaded.append((bid, data))
    # Ordenar por prioridad para que el procesamiento base siga un orden determinístico
    loaded.sort(key=lambda x: (branch_prio_idx(x[0]), x[0]))
    return loaded


def resolve_intra_branch(branches: list[tuple[str, dict]]) -> list[dict]:
    """
    Paso 1: Resuelve temp_id intra-rama primero usando claves cualificadas
    '<branch_id>::<temp_id>' para evitar cualquier colisión entre ramas.
    """
    records = []
    for bid, data in branches:
        persons = data.get("persons", [])
        local_ids = {p["temp_id"] for p in persons}
        for p in persons:
            rec = dict(p)
            rec["_branch_id"] = bid
            rec["_qtid"] = f"{bid}::{p['temp_id']}"

            fref = p.get("father_ref")
            if fref and fref in local_ids:
                rec["_father_qtid"] = f"{bid}::{fref}"
                rec["_father_text"] = None
            else:
                rec["_father_qtid"] = None
                rec["_father_text"] = fref

            mref = p.get("mother_ref")
            if mref and mref in local_ids:
                rec["_mother_qtid"] = f"{bid}::{mref}"
                rec["_mother_text"] = None
            else:
                rec["_mother_qtid"] = None
                rec["_mother_text"] = mref

            sp_qtids = []
            sp_texts = []
            for sref in (p.get("spouse_refs") or []):
                if not sref:
                    continue
                if sref in local_ids:
                    sp_qtids.append(f"{bid}::{sref}")
                else:
                    sp_texts.append(sref)
            rec["_spouse_qtids"] = sp_qtids
            rec["_spouse_texts"] = sp_texts
            records.append(rec)
    return records


def are_compatible_for_merge(a: dict, b: dict) -> bool:
    """Evita fusionar homónimos de distintas épocas o generaciones lejanas."""
    if a.get("sex") and b.get("sex") and a["sex"] != "U" and b["sex"] != "U":
        if a["sex"] != b["sex"]:
            return False
    ga = a.get("generation_from_proband")
    gb = b.get("generation_from_proband")
    if ga is not None and gb is not None and abs(ga - gb) > 2:
        return False
    ya = extract_year(a.get("birth_date"))
    yb = extract_year(b.get("birth_date"))
    if ya and yb and abs(ya - yb) > 15:
        return False
    return True


def pick_best_scalar(existing_val, new_val, existing_prio, new_prio, is_date=False):
    if not new_val:
        return existing_val
    if not existing_val:
        return new_val
    if is_date:
        se = date_precision_score(existing_val)
        sn = date_precision_score(new_val)
        if sn > se:
            return new_val
        if se > sn:
            return existing_val
    if new_prio < existing_prio:
        return new_val
    return existing_val


def merge_sources(srcs_a: list[dict], srcs_b: list[dict]) -> list[dict]:
    seen = set()
    merged = []
    for s in (srcs_a or []) + (srcs_b or []):
        if not isinstance(s, dict):
            continue
        key = (norm_text(s.get("title")), (s.get("url_or_citation") or "").strip())
        if key not in seen:
            seen.add(key)
            merged.append(s)
    return merged


def merge_records(records: list[dict]) -> tuple[list[dict], dict[str, int]]:
    """
    Paso 2: Deduplica personas entre ramas y mapea cada qtid al índice del grupo fusionado.
    """
    groups: list[dict] = []
    qtid_to_group: dict[str, int] = {}
    name_to_groups: dict[str, list[int]] = defaultdict(list)

    for rec in records:
        cname = canonical_name_key(rec.get("full_name"))
        # Excepción anti-homonimia explícita: Juan de la Cámara (padre) vs Juan de la Cámara
        if "padre" in norm_text(rec.get("full_name")):
            cname = norm_text(rec.get("full_name"))

        target_idx = None
        for gidx in name_to_groups.get(cname, []):
            if are_compatible_for_merge(groups[gidx], rec):
                target_idx = gidx
                break

        if target_idx is None:
            g = dict(rec)
            g["_merged_qtids"] = [rec["_qtid"]]
            g["_merged_temp_ids"] = [rec["temp_id"]]
            g["_branches"] = [rec["_branch_id"]]
            g["_best_prio"] = branch_prio_idx(rec["_branch_id"])
            g["_father_qtids"] = [rec["_father_qtid"]] if rec["_father_qtid"] else []
            g["_mother_qtids"] = [rec["_mother_qtid"]] if rec["_mother_qtid"] else []
            g["_father_texts"] = [rec["_father_text"]] if rec["_father_text"] else []
            g["_mother_texts"] = [rec["_mother_text"]] if rec["_mother_text"] else []
            g["_spouse_qtids"] = list(rec["_spouse_qtids"])
            g["_spouse_texts"] = list(rec["_spouse_texts"])
            g["lineage_tags"] = list(dict.fromkeys(rec.get("lineage_tags") or []))
            g["sources"] = merge_sources([], rec.get("sources") or [])
            idx = len(groups)
            groups.append(g)
            name_to_groups[cname].append(idx)
            qtid_to_group[rec["_qtid"]] = idx
        else:
            g = groups[target_idx]
            p_old = g["_best_prio"]
            p_new = branch_prio_idx(rec["_branch_id"])

            g["_merged_qtids"].append(rec["_qtid"])
            if rec["temp_id"] not in g["_merged_temp_ids"]:
                g["_merged_temp_ids"].append(rec["temp_id"])
            if rec["_branch_id"] not in g["_branches"]:
                g["_branches"].append(rec["_branch_id"])

            # Elegir mejores campos escalares
            for fld in ("full_name", "given_names", "surname_paternal", "surname_maternal",
                        "birth_place", "death_place", "relationship_to_proband"):
                g[fld] = pick_best_scalar(g.get(fld), rec.get(fld), p_old, p_new)

            for dfld in ("birth_date", "death_date"):
                g[dfld] = pick_best_scalar(g.get(dfld), rec.get(dfld), p_old, p_new, is_date=True)

            if g.get("sex") in (None, "U") and rec.get("sex") in ("M", "F"):
                g["sex"] = rec["sex"]

            # is_living: si hay fecha de muerte, es False; si no, prioridad de rama
            if g.get("death_date") or rec.get("death_date"):
                g["is_living"] = False
            elif p_new < p_old and rec.get("is_living") is not None:
                g["is_living"] = rec["is_living"]

            if g.get("generation_from_proband") is None:
                g["generation_from_proband"] = rec.get("generation_from_proband")
            elif p_new < p_old and rec.get("generation_from_proband") is not None:
                g["generation_from_proband"] = rec["generation_from_proband"]

            # bio_notes: combinar si son distintos y no contenidos
            b_old = (g.get("bio_notes") or "").strip()
            b_new = (rec.get("bio_notes") or "").strip()
            if b_new and b_new not in b_old:
                if p_new < p_old and len(b_new) >= len(b_old) * 0.6:
                    g["bio_notes"] = f"{b_new} | {b_old}" if b_old else b_new
                else:
                    g["bio_notes"] = f"{b_old} | {b_new}" if b_old else b_new

            # confidence: tomar el mayor respaldo entre registros equivalentes
            c_old = CONFIDENCE_RANK.get(g.get("confidence"), 0)
            c_new = CONFIDENCE_RANK.get(rec.get("confidence"), 0)
            if c_new > c_old:
                g["confidence"] = rec["confidence"]

            g["is_sephardic_ancestry_line"] = bool(
                g.get("is_sephardic_ancestry_line") or rec.get("is_sephardic_ancestry_line")
            )
            g["lineage_tags"] = list(dict.fromkeys(g["lineage_tags"] + (rec.get("lineage_tags") or [])))
            g["sources"] = merge_sources(g["sources"], rec.get("sources") or [])

            if rec["_father_qtid"]:
                g["_father_qtids"].append(rec["_father_qtid"])
            if rec["_mother_qtid"]:
                g["_mother_qtids"].append(rec["_mother_qtid"])
            if rec["_father_text"]:
                g["_father_texts"].append(rec["_father_text"])
            if rec["_mother_text"]:
                g["_mother_texts"].append(rec["_mother_text"])
            g["_spouse_qtids"].extend(rec["_spouse_qtids"])
            g["_spouse_texts"].extend(rec["_spouse_texts"])

            if p_new < p_old:
                g["_best_prio"] = p_new
                g["_branch_id"] = rec["_branch_id"]

            qtid_to_group[rec["_qtid"]] = target_idx

    return groups, qtid_to_group


def apply_explicit_bridges(groups: list[dict], qtid_to_group: dict[str, int]):
    """
    Paso 3: Conecta los puentes documentados entre ramas (Gen 4->5->6 y Colonial->Medieval).
    """
    by_cname: dict[str, list[int]] = defaultdict(list)
    for idx, g in enumerate(groups):
        by_cname[canonical_name_key(g.get("full_name"))].append(idx)

    def find_idx(name: str, expected_gen: int | None = None) -> int | None:
        cands = by_cname.get(canonical_name_key(name), [])
        for c in cands:
            if expected_gen is None or groups[c].get("generation_from_proband") == expected_gen:
                return c
        return cands[0] if cands else None

    bridges = [
        # (child_name, child_gen, father_name, mother_name)
        ("Pablo Cámara Ávila", 4, "Néstor Cámara Arjona", "María Paula Ávila Ayala"),
        ("Leopoldina Gómez Bolio", 4, "Pío Agustín Gómez Herrera", "Juana Petronila del Rosario Bolio Ramón"),
        ("Porfirio Antonio Rivas Cámara", 4, "José Lorenzo Rivas Meneses", "Martina Cámara y Pérez"),
        ("María Leonor Encalada Gutiérrez", 4, "Primo Wenceslao Encalada Vallado",
         "Amalia Manuela Francisca de Paula Gutiérrez de la Concha Molina"),
        ("Carlos Arellano Ruelas", 14, "Íñigo de Arellano y Mendoza", "Ana de las Ruelas"),
        ("Francisca Montejo y Castillo", 14, "Francisco de Montejo el Mozo", "María Andrea del Castillo y Sanabria"),
        ("Claudia Marcela Porte Petit González", 1, "Adalberto Porte Petit González", "Marcela González Azuela"),
    ]

    for child_n, child_g, dad_n, mom_n in bridges:
        cidx = find_idx(child_n, child_g)
        if cidx is None:
            continue
        didx = find_idx(dad_n)
        midx = find_idx(mom_n)
        if didx is not None and groups[cidx].get("_father_idx") is None:
            groups[cidx]["_father_idx"] = didx
        if midx is not None and groups[cidx].get("_mother_idx") is None:
            groups[cidx]["_mother_idx"] = midx

    # Reglas de auditoría (#30):
    # 1. Claudia Marcela Porte Petit González: confirmed (padres confirmados por el usuario)
    cmpp = find_idx("Claudia Marcela Porte Petit González", 1)
    if cmpp is not None:
        groups[cmpp]["confidence"] = "confirmed"

    # 2. Santiago Bolio Justiniani: mantener hypothesis como enlace al probando
    sbj = find_idx("Santiago Bolio Justiniani")
    if sbj is not None:
        groups[sbj]["confidence"] = "hypothesis"

    # 3. Desconectar salto multigeneracional CAM_025 (Gen 18) -> CAM_026 (Gen 22)
    fcam = find_idx("Fernando Alonso Gómez Ruiz de la Cámara", 18)
    gcam = find_idx("Gonzalo de la Cámara", 22)
    if fcam is not None and gcam is not None and groups[fcam].get("_father_idx") == gcam:
        groups[fcam]["_father_idx"] = None
        groups[fcam]["_unresolved_refs"].append("salto_multigen:Gonzalo de la Cámara (Gen 22)")


def resolve_all_links(groups: list[dict], qtid_to_group: dict[str, int]):
    by_cname: dict[str, list[int]] = defaultdict(list)
    for idx, g in enumerate(groups):
        by_cname[canonical_name_key(g.get("full_name"))].append(idx)

    def match_text_to_group(text: str, child_gen: int | None, expected_sex: str | None = None) -> int | None:
        if not text:
            return None
        ck = canonical_name_key(text)
        cands = by_cname.get(ck, [])
        if not cands:
            return None
        for c in cands:
            if expected_sex and groups[c].get("sex") not in (None, "U", expected_sex):
                continue
            cg = groups[c].get("generation_from_proband")
            if child_gen is not None and cg is not None and abs(cg - child_gen) <= 2:
                return c
        return cands[0]

    for idx, g in enumerate(groups):
        g.setdefault("_father_idx", None)
        g.setdefault("_mother_idx", None)
        g["_spouse_idxs"] = set()
        g["_unresolved_refs"] = []

        # Padres por qtid
        for fq in g["_father_qtids"]:
            if fq in qtid_to_group:
                g["_father_idx"] = qtid_to_group[fq]
                break
        for mq in g["_mother_qtids"]:
            if mq in qtid_to_group:
                g["_mother_idx"] = qtid_to_group[mq]
                break

        # Padres por texto
        if g["_father_idx"] is None:
            for ft in g["_father_texts"]:
                m = match_text_to_group(ft, g.get("generation_from_proband"), "M")
                if m is not None and m != idx:
                    g["_father_idx"] = m
                    break
                elif ft:
                    g["_unresolved_refs"].append(f"father:{ft}")

        if g["_mother_idx"] is None:
            for mt in g["_mother_texts"]:
                m = match_text_to_group(mt, g.get("generation_from_proband"), "F")
                if m is not None and m != idx:
                    g["_mother_idx"] = m
                    break
                elif mt:
                    g["_unresolved_refs"].append(f"mother:{mt}")

        # Cónyuges por qtid
        for sq in g["_spouse_qtids"]:
            if sq in qtid_to_group and qtid_to_group[sq] != idx:
                g["_spouse_idxs"].add(qtid_to_group[sq])

        # Cónyuges por texto
        for st in g["_spouse_texts"]:
            m = match_text_to_group(st, g.get("generation_from_proband"))
            if m is not None and m != idx:
                g["_spouse_idxs"].add(m)
            elif st:
                g["_unresolved_refs"].append(f"spouse:{st}")

    # Aplicar puentes explícitos
    apply_explicit_bridges(groups, qtid_to_group)

    # Simetrizar cónyuges
    for idx, g in enumerate(groups):
        for sidx in list(g["_spouse_idxs"]):
            groups[sidx]["_spouse_idxs"].add(idx)


def compute_ahnentafel(groups: list[dict], proband_idx: int) -> dict[int, int]:
    """Calcula Ahnentafel solo para ancestros directos conectados sin saltos a I0001."""
    ahn: dict[int, int] = {proband_idx: 1}
    queue = [(proband_idx, 1)]
    visited_pairs = set()
    while queue:
        curr, num = queue.pop(0)
        fidx = groups[curr].get("_father_idx")
        midx = groups[curr].get("_mother_idx")
        if fidx is not None:
            fnum = num * 2
            if fidx not in ahn or fnum < ahn[fidx]:
                ahn[fidx] = fnum
            if (fidx, fnum) not in visited_pairs:
                visited_pairs.add((fidx, fnum))
                queue.append((fidx, fnum))
        if midx is not None:
            mnum = num * 2 + 1
            if midx not in ahn or mnum < ahn[midx]:
                ahn[midx] = mnum
            if (midx, mnum) not in visited_pairs:
                visited_pairs.add((midx, mnum))
                queue.append((midx, mnum))
    return ahn


def format_gedcom_date(d: str | None) -> str | None:
    if not d:
        return None
    s = str(d).strip()
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        y, mo, da = m.groups()
        mon = MONTH_MAP.get(mo, "")
        if mon:
            return f"{int(da)} {mon} {y}"
        return y
    m2 = re.fullmatch(r"(\d{4})-(\d{2})", s)
    if m2:
        y, mo = m2.groups()
        mon = MONTH_MAP.get(mo, "")
        return f"{mon} {y}".strip()
    m3 = re.fullmatch(r"(?:ca\.?\s*|~\s*)(\d{3,4})", s, re.IGNORECASE)
    if m3:
        return f"ABT {m3.group(1)}"
    m4 = re.fullmatch(r"<\s*(\d{3,4})", s)
    if m4:
        return f"BEF {m4.group(1)}"
    m5 = re.fullmatch(r">\s*(\d{3,4})", s)
    if m5:
        return f"AFT {m5.group(1)}"
    m6 = re.search(r"\b(\d{3,4})\b", s)
    if m6:
        if any(w in s.lower() for w in ("ca", "aprox", "hacia", "~", "entre")):
            return f"ABT {m6.group(1)}"
        return m6.group(1)
    return None


def gedcom_name(p: dict) -> str:
    given = (p.get("given_names") or "").strip()
    sp = (p.get("surname_paternal") or "").strip()
    sm = (p.get("surname_maternal") or "").strip()
    surname = " ".join(x for x in (sp, sm) if x)
    if given or surname:
        return f"{given} /{surname}/".strip()
    return f"{p.get('full_name', 'Unknown')} //"


def write_gedcom_line(lines: list[str], level: int, tag: str, value: str = ""):
    if not value:
        lines.append(f"{level} {tag}")
        return
    # Limpiar saltos de línea y dividir texto largo con CONC/CONT
    clean = value.replace("\r\n", "\n").replace("\r", "\n")
    parts = clean.split("\n")
    first = True
    for part in parts:
        chunk = part
        while len(chunk) > 200:
            sub = chunk[:200]
            chunk = chunk[200:]
            if first:
                lines.append(f"{level} {tag} {sub}")
                first = False
            else:
                lines.append(f"{level + 1} CONC {sub}")
        if first:
            lines.append(f"{level} {tag} {chunk}")
            first = False
        else:
            lines.append(f"{level + 1} CONT {chunk}")


def century_from_year(y: int | None) -> int | None:
    if not y or y <= 0:
        return None
    return (y - 1) // 100 + 1


def roman_century(c: int) -> str:
    vals = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
            (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
            (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
    res = []
    n = c
    for v, sym in vals:
        while n >= v:
            res.append(sym)
            n -= v
    return "".join(res)


def main():
    branches = load_all_branches()
    records = resolve_intra_branch(branches)
    groups, qtid_to_group = merge_records(records)
    resolve_all_links(groups, qtid_to_group)

    # Localizar probando
    proband_idx = None
    for idx, g in enumerate(groups):
        if canonical_name_key(g.get("full_name")) == "jorge eduardo camara porte petit":
            proband_idx = idx
            break
    if proband_idx is None:
        raise RuntimeError("No se encontró al probando Jorge Eduardo Cámara Porte Petit")

    ahn_map = compute_ahnentafel(groups, proband_idx)

    # Orden determinístico: I0001 = probando, luego por gen, ahnentafel, nombre
    def sort_key(idx: int):
        if idx == proband_idx:
            return (-1, -1, "")
        g = groups[idx]
        gen = g.get("generation_from_proband")
        gen_k = gen if gen is not None else 999
        ahn_k = ahn_map.get(idx, 999999999)
        return (gen_k, ahn_k, norm_text(g.get("full_name")))

    ordered_idxs = sorted(range(len(groups)), key=sort_key)
    idx_to_id = {old_idx: f"I{new_pos + 1:04d}" for new_pos, old_idx in enumerate(ordered_idxs)}

    # Construir lista de individuos con IDs canónicos
    individuals = []
    id_to_ind = {}
    for old_idx in ordered_idxs:
        g = groups[old_idx]
        cid = idx_to_id[old_idx]
        f_id = idx_to_id[g["_father_idx"]] if g["_father_idx"] is not None else None
        m_id = idx_to_id[g["_mother_idx"]] if g["_mother_idx"] is not None else None
        sp_ids = sorted(idx_to_id[s] for s in g["_spouse_idxs"])

        ind = {
            "id": cid,
            "merged_temp_ids": g["_merged_temp_ids"],
            "branch_primary": g["_branch_id"],
            "branches_present": g["_branches"],
            "full_name": g.get("full_name"),
            "given_names": g.get("given_names"),
            "surname_paternal": g.get("surname_paternal"),
            "surname_maternal": g.get("surname_maternal"),
            "sex": g.get("sex") or "U",
            "birth_date": g.get("birth_date"),
            "birth_place": g.get("birth_place"),
            "death_date": g.get("death_date"),
            "death_place": g.get("death_place"),
            "is_living": bool(g.get("is_living", False)),
            "generation_from_proband": g.get("generation_from_proband"),
            "ahnentafel": ahn_map.get(old_idx),
            "relationship_to_proband": g.get("relationship_to_proband"),
            "lineage_tags": g.get("lineage_tags", []),
            "is_sephardic_ancestry_line": bool(g.get("is_sephardic_ancestry_line", False)),
            "father_id": f_id,
            "mother_id": m_id,
            "spouse_ids": sp_ids,
            "children_ids": [],
            "family_as_child_id": None,
            "families_as_spouse_ids": [],
            "confidence": g.get("confidence") or "hypothesis",
            "bio_notes": g.get("bio_notes"),
            "sources": g.get("sources", []),
            "external_refs_unresolved": sorted(set(g["_unresolved_refs"])),
        }
        individuals.append(ind)
        id_to_ind[cid] = ind

    # Poblar children_ids
    for ind in individuals:
        for pid in (ind["father_id"], ind["mother_id"]):
            if pid and ind["id"] not in id_to_ind[pid]["children_ids"]:
                id_to_ind[pid]["children_ids"].append(ind["id"])

    # Construir familias F0001...
    pair_to_children: dict[tuple[str | None, str | None], list[str]] = defaultdict(list)
    for ind in individuals:
        f_id = ind["father_id"]
        m_id = ind["mother_id"]
        if f_id or m_id:
            pair_to_children[(f_id, m_id)].append(ind["id"])

    # Añadir parejas de cónyuges sin hijos registrados
    existing_pairs = set(pair_to_children.keys())
    for ind in individuals:
        for sp_id in ind["spouse_ids"]:
            sp = id_to_ind[sp_id]
            if ind["sex"] == "M" or (ind["sex"] == "U" and sp["sex"] == "F"):
                pair = (ind["id"], sp_id)
            elif sp["sex"] == "M" or (sp["sex"] == "U" and ind["sex"] == "F"):
                pair = (sp_id, ind["id"])
            else:
                pair = tuple(sorted([ind["id"], sp_id]))
            if pair not in existing_pairs:
                # Verificar si ya existe una familia con ambos padres
                pair_to_children[pair] = []
                existing_pairs.add(pair)

    # Ordenar familias determinísticamente
    sorted_pairs = sorted(pair_to_children.keys(), key=lambda x: (x[0] or "ZZZZ", x[1] or "ZZZZ"))
    families = []
    for fidx, (husb, wife) in enumerate(sorted_pairs, start=1):
        fid = f"F{fidx:04d}"
        ch_ids = sorted(pair_to_children[(husb, wife)])
        fam = {
            "id": fid,
            "husband_id": husb,
            "wife_id": wife,
            "children_ids": ch_ids,
        }
        families.append(fam)
        if husb:
            id_to_ind[husb]["families_as_spouse_ids"].append(fid)
            if wife and wife not in id_to_ind[husb]["spouse_ids"]:
                id_to_ind[husb]["spouse_ids"].append(wife)
        if wife:
            id_to_ind[wife]["families_as_spouse_ids"].append(fid)
            if husb and husb not in id_to_ind[wife]["spouse_ids"]:
                id_to_ind[wife]["spouse_ids"].append(husb)
        for ch in ch_ids:
            id_to_ind[ch]["family_as_child_id"] = fid

    # Calcular estadísticas
    unique_sources = set()
    by_branch = defaultdict(int)
    by_confidence = defaultdict(int)
    by_century = defaultdict(int)
    gens = []
    centuries = []

    for ind in individuals:
        by_branch[ind["branch_primary"]] += 1
        by_confidence[ind["confidence"]] += 1
        if ind["generation_from_proband"] is not None:
            gens.append(ind["generation_from_proband"])
        y = extract_year(ind.get("birth_date")) or extract_year(ind.get("death_date"))
        c = century_from_year(y)
        if c:
            centuries.append(c)
            by_century[f"s. {roman_century(c)}"] += 1
        for s in ind["sources"]:
            unique_sources.add((norm_text(s.get("title")), (s.get("url_or_citation") or "").strip()))

    stats = {
        "total_individuals": len(individuals),
        "total_families": len(families),
        "total_unique_sources": len(unique_sources),
        "min_generation": min(gens) if gens else 0,
        "max_generation": max(gens) if gens else 0,
        "earliest_century": f"s. {roman_century(min(centuries))}" if centuries else None,
        "latest_century": f"s. {roman_century(max(centuries))}" if centuries else None,
        "ahnentafel_count": len(ahn_map),
        "sephardic_line_count": sum(1 for i in individuals if i["is_sephardic_ancestry_line"]),
        "by_branch": dict(sorted(by_branch.items())),
        "by_confidence": dict(sorted(by_confidence.items())),
        "by_century": dict(sorted(by_century.items())),
    }

    output = {
        "metadata": {
            "project": "Árbol Genealógico Cámara Porte Petit",
            "proband_id": "I0001",
            "proband_name": id_to_ind["I0001"]["full_name"],
            "compiled_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "schema_version": "1.0.0",
            "source_branches": [bid for bid, _ in branches],
        },
        "stats": stats,
        "individuals": individuals,
        "families": families,
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    # Exportar GEDCOM 5.5.1 UTF-8
    ged_lines = [
        "0 HEAD",
        "1 SOUR ARBOL_CAMARA_PORTE_PETIT",
        "2 VERS 1.0",
        "2 NAME Compilador Genealógico Cámara Porte Petit",
        "1 DEST ANY",
        f"1 DATE {datetime.now(timezone.utc).strftime('%d %b %Y').upper()}",
        "1 SUBM @SUBM1@",
        "1 FILE arbol_camara_porte_petit.ged",
        "1 GEDC",
        "2 VERS 5.5.1",
        "2 FORM LINEAGE-LINKED",
        "1 CHAR UTF-8",
        "0 @SUBM1@ SUBM",
        "1 NAME Proyecto Genealógico Cámara Porte Petit",
    ]

    # Catálogo de fuentes @S####@
    src_key_to_sid = {}
    src_catalog = []
    for ind in individuals:
        for s in ind["sources"]:
            key = (norm_text(s.get("title")), (s.get("url_or_citation") or "").strip())
            if key not in src_key_to_sid:
                sid = f"S{len(src_catalog) + 1:04d}"
                src_key_to_sid[key] = sid
                src_catalog.append((sid, s))

    for ind in individuals:
        ged_lines.append(f"0 @{ind['id']}@ INDI")
        write_gedcom_line(ged_lines, 1, "NAME", gedcom_name(ind))
        sex = ind["sex"] if ind["sex"] in ("M", "F") else "U"
        ged_lines.append(f"1 SEX {sex}")

        bdate = format_gedcom_date(ind.get("birth_date"))
        bplac = ind.get("birth_place")
        if bdate or bplac:
            ged_lines.append("1 BIRT")
            if bdate:
                ged_lines.append(f"2 DATE {bdate}")
            if bplac:
                write_gedcom_line(ged_lines, 2, "PLAC", bplac)

        ddate = format_gedcom_date(ind.get("death_date"))
        dplac = ind.get("death_place")
        if ddate or dplac or (not ind["is_living"] and ind.get("death_date")):
            ged_lines.append("1 DEAT")
            if ddate:
                ged_lines.append(f"2 DATE {ddate}")
            if dplac:
                write_gedcom_line(ged_lines, 2, "PLAC", dplac)

        if ind["family_as_child_id"]:
            ged_lines.append(f"1 FAMC @{ind['family_as_child_id']}@")
        for fid in ind["families_as_spouse_ids"]:
            ged_lines.append(f"1 FAMS @{fid}@")

        note_parts = [
            f"Rama: {ind['branch_primary']}",
            f"Confianza: {ind['confidence']}",
            f"Generación: {ind['generation_from_proband']}",
        ]
        if ind.get("ahnentafel"):
            note_parts.append(f"Ahnentafel: {ind['ahnentafel']}")
        if ind.get("bio_notes"):
            note_parts.append(f"Notas: {ind['bio_notes']}")
        write_gedcom_line(ged_lines, 1, "NOTE", " | ".join(note_parts))

        used_sids = set()
        for s in ind["sources"]:
            key = (norm_text(s.get("title")), (s.get("url_or_citation") or "").strip())
            sid = src_key_to_sid[key]
            if sid not in used_sids:
                used_sids.add(sid)
                ged_lines.append(f"1 SOUR @{sid}@")

    for fam in families:
        ged_lines.append(f"0 @{fam['id']}@ FAM")
        if fam["husband_id"]:
            ged_lines.append(f"1 HUSB @{fam['husband_id']}@")
        if fam["wife_id"]:
            ged_lines.append(f"1 WIFE @{fam['wife_id']}@")
        for ch in fam["children_ids"]:
            ged_lines.append(f"1 CHIL @{ch}@")

    for sid, s in src_catalog:
        ged_lines.append(f"0 @{sid}@ SOUR")
        write_gedcom_line(ged_lines, 1, "TITL", s.get("title") or "Fuente sin título")
        if s.get("url_or_citation"):
            write_gedcom_line(ged_lines, 1, "NOTE", f"[{s.get('type', 'unknown')}] {s['url_or_citation']}")

    ged_lines.append("0 TRLR")

    with open(OUT_GED, "w", encoding="utf-8") as f:
        f.write("\n".join(ged_lines) + "\n")

    print(f"Compilado exitosamente: {OUT_JSON} ({stats['total_individuals']} individuos, {stats['total_families']} familias)")
    print(f"Exportado GEDCOM 5.5.1: {OUT_GED} ({len(src_catalog)} fuentes)")


if __name__ == "__main__":
    main()
