"""Материализация графа знаний Physlib по схеме статьи про Mathlib.

Повторяет стадии построения из Khalov, Ataeva, Tuchkova (Lobachevskii J. Math.):
исходники формальной библиотеки, типы утверждений, таксономия областей по
каталогам, рёбра usesInType (имя встретилось в сигнатуре) и usesInValue
(имя встретилось в доказательстве или в правой части определения).

Это статический разбор текстов Lean, без компилятора и без JIXIA. Рёбра
проводятся только к утверждениям самого Physlib и только если имя
однозначно в текущем модуле или среди его импортов. Зависимости от Mathlib
здесь не видны: их нет в этом репозитории как исходников утверждений.
"""

from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PHYS = ROOT / "physlib"
OUT = ROOT / "out"

LIBRARIES = ("Physlib", "PhyslibAlpha", "QuantumInfo")
DECL_KINDS = {
    "theorem",
    "lemma",
    "def",
    "axiom",
    "abbrev",
    "example",
    "structure",
    "class",
    "inductive",
    "instance",
    "opaque",
}
MODIFIERS = {
    "private",
    "protected",
    "noncomputable",
    "unsafe",
    "partial",
    "public",
    "scoped",
    "local",
    "meta",
}
# Служебные слова Lean. Имя утверждения библиотеки сюда не попадает,
# если только автор не назвал лемму словом «simp».
STOP = {
    "by", "fun", "if", "then", "else", "where", "let", "have", "show", "from",
    "with", "at", "in", "do", "return", "match", "Type", "Prop", "Sort",
    "true", "false", "True", "False", "not", "and", "or", "theorem", "lemma",
    "def", "axiom", "abbrev", "structure", "class", "inductive", "instance",
    "opaque", "example", "namespace", "section", "end", "variable", "open",
    "export", "import", "public", "private", "protected", "noncomputable",
    "partial", "unsafe", "meta", "local", "scoped", "mutual", "module",
    "prelude", "sorry", "admit", "this", "rw", "simp", "exact", "apply",
    "intro", "intros", "refine", "cases", "induction", "constructor", "obtain",
    "rcases", "use", "funext", "ext", "rfl", "trivial", "omega", "ring",
    "linarith", "nlinarith", "positivity", "aesop", "grind", "tauto",
    "assumption", "dsimp", "simp_all", "simpa", "erw", "conv", "congr",
    "all_goals", "try", "done", "skip", "calc", "deriving", "extends",
    "attribute", "set_option", "universe", "forall", "exists", "unless",
    "break", "continue", "for", "mut", "return", "do", "open", "hiding",
    "renaming", "TODO", "FIXME",
}
LINE_START_BREAKS = {
    "namespace",
    "section",
    "end",
    "variable",
    "open",
    "export",
    "import",
    "module",
    "mutual",
    "set_option",
    "attribute",
    "universe",
    "TODO",
    "FIXME",
    "#",
}
IDENT_RE = re.compile(r"[^\W\d][\w']*", re.UNICODE)
IMPORT_RE = re.compile(
    r"^(?:public\s+|private\s+|meta\s+)?import\s+([A-Za-z_][\w.]*)",
    re.MULTILINE,
)
# Без ^: позицию начала строки проверяет at_line_start. re.match с pos
# не считает ^ истинным в середине файла, если нет флага MULTILINE.
HEAD_RE = re.compile(
    r"(?:(?:" + "|".join(sorted(MODIFIERS)) + r")\s+)*("
    + "|".join(sorted(DECL_KINDS))
    + r")\b",
)


def strip_comments(src: str) -> str:
    """Заменяет комментарии пробелами, переводы строк сохраняет."""
    out: list[str] = []
    i = 0
    n = len(src)
    while i < n:
        if src.startswith("--", i):
            j = src.find("\n", i)
            if j < 0:
                j = n
            out.append(" " * (j - i))
            i = j
            continue
        if src.startswith("/-", i):
            depth = 1
            j = i + 2
            while j < n and depth:
                if src.startswith("/-", j):
                    depth += 1
                    j += 2
                elif src.startswith("-/", j):
                    depth -= 1
                    j += 2
                else:
                    j += 1
            chunk = src[i:j]
            out.append("".join("\n" if c == "\n" else " " for c in chunk))
            i = j
            continue
        if src[i] == '"':
            j = i + 1
            while j < n:
                if src[j] == "\\":
                    j += 2
                    continue
                if src[j] == '"':
                    j += 1
                    break
                j += 1
            chunk = src[i:j]
            out.append("".join("\n" if c == "\n" else " " for c in chunk))
            i = j
            continue
        out.append(src[i])
        i += 1
    return "".join(out)


def line_starts(code: str) -> list[int]:
    starts = [0]
    for i, ch in enumerate(code):
        if ch == "\n":
            starts.append(i + 1)
    return starts


def at_line_start(code: str, i: int) -> bool:
    j = i
    while j > 0 and code[j - 1] in " \t":
        j -= 1
    return j == 0 or code[j - 1] == "\n"


def skip_ws(code: str, i: int) -> int:
    n = len(code)
    while i < n and code[i] in " \t\n\r":
        i += 1
    return i


def read_word(code: str, i: int) -> tuple[str, int]:
    n = len(code)
    j = i
    while j < n and (code[j].isalnum() or code[j] in "_'"):
        j += 1
    return code[i:j], j


def module_name(path: Path) -> str:
    rel = path.relative_to(PHYS).with_suffix("")
    return ".".join(rel.parts)


def library_of(module: str) -> str:
    return module.split(".", 1)[0]


def area_of(module: str) -> str:
    parts = module.split(".")
    if len(parts) >= 2 and parts[0] in LIBRARIES:
        return parts[1]
    return "(корень)"


def domain_path(module: str) -> list[str]:
    parts = module.split(".")
    if parts[-1][:1].isupper() or True:
        # Каталог, не файл: последний компонент — модуль-файл.
        if len(parts) <= 1:
            return parts
        return parts[:-1]
    return parts


def docstring_before(original: str, line_no: int) -> str:
    """Документ объявления `/-- ... -/`, если он стоит сразу над ним.

    Секционный комментарий `/-! ... -/` — не документ этого утверждения.
    Чужой блок выше не подхватываем.
    """
    lines = original.splitlines()
    i = line_no - 2
    while i >= 0 and lines[i].strip() == "":
        i -= 1
    while i >= 0 and lines[i].strip().startswith("@["):
        i -= 1
        while i >= 0 and lines[i].strip() == "":
            i -= 1
    if i < 0 or not lines[i].rstrip().endswith("-/"):
        return ""
    end = i
    while i >= 0:
        head = lines[i].lstrip()
        if head.startswith("/-!"):
            return ""
        if head.startswith("/--"):
            break
        i -= 1
    else:
        return ""
    text = "\n".join(lines[i : end + 1])
    text = re.sub(r"^/--", "", text.strip())
    text = re.sub(r"-/$", "", text.strip())
    text = re.sub(r"\s+", " ", text).strip()
    return text[:400]


def iter_lean_files() -> list[Path]:
    files = []
    for lib in LIBRARIES:
        base = PHYS / lib
        if not base.exists():
            continue
        files.extend(p for p in base.rglob("*.lean") if p.is_file())
        root_file = PHYS / f"{lib}.lean"
        if root_file.exists():
            files.append(root_file)
    return files


def decl_spans(code: str) -> list[tuple[int, int, str]]:
    """Возвращает (start, end, kind) для объявлений с начала строки."""
    starts: list[tuple[int, str]] = []
    i = 0
    n = len(code)
    while i < n:
        if code[i] == "\n":
            i += 1
            continue
        if not at_line_start(code, i):
            i += 1
            continue
        m = HEAD_RE.match(code, i)
        if not m:
            i += 1
            continue
        starts.append((i, m.group(1)))
        i = m.end()
    spans = []
    for idx, (start, kind) in enumerate(starts):
        end = starts[idx + 1][0] if idx + 1 < len(starts) else n
        # Обрезать по служебной строке между объявлениями.
        window = code[start:end]
        cut = None
        for j, ch in enumerate(window):
            if j == 0:
                continue
            if ch != "\n":
                continue
            k = start + j + 1
            if k >= end or not at_line_start(code, k):
                continue
            word, _ = read_word(code, skip_ws(code, k))
            if word in LINE_START_BREAKS or (word.startswith("#") and word != ""):
                # HEAD_RE уже поймал следующее объявление как границу.
                if word in DECL_KINDS or word in MODIFIERS:
                    continue
                cut = k
                break
            if code[k : k + 1] == "#":
                cut = k
                break
        if cut is not None:
            end = cut
        spans.append((start, end, kind))
    return spans


def split_signature(body: str, kind: str) -> tuple[str, str]:
    """Делит объявление на сигнатуру и правую часть по первому := на глубине 0."""
    depth = 0
    i = 0
    n = len(body)
    while i < n - 1:
        c = body[i]
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth = max(0, depth - 1)
        elif depth == 0 and body[i : i + 2] == ":=":
            return body[:i], body[i + 2 :]
        i += 1
    if kind in {"structure", "class", "inductive"}:
        return body, ""
    return body, ""


def parse_header(fragment: str, kind: str) -> str:
    """Локальное имя объявления. У безымянного instance имени нет."""
    m = HEAD_RE.match(fragment.lstrip())
    if not m:
        return ""
    i = m.end()
    i = skip_ws(fragment, i)
    if i >= len(fragment):
        return ""
    if kind == "instance" and fragment[i] in ":[":
        return ""
    name, _ = read_word(fragment, i)
    if not name or name in DECL_KINDS or name in {":", "where"}:
        return ""
    if kind == "instance" and name in {"where"}:
        return ""
    return name


def identifiers(text: str) -> list[str]:
    found = []
    for match in IDENT_RE.finditer(text):
        tok = match.group(0)
        if tok in STOP or len(tok) < 2:
            continue
        if tok.startswith("_"):
            continue
        found.append(tok)
    return found


def _line_words(line: str) -> list[str]:
    return line.split("--", 1)[0].split()


def frame_stack_until(code: str, pos: int) -> list[tuple[str, str]]:
    """Стек namespace/section по целым строкам строго до позиции pos."""
    stack: list[tuple[str, str]] = []
    offset = 0
    for line in code.splitlines(keepends=True):
        if offset >= pos:
            break
        words = _line_words(line.strip())
        if words and words[0] in MODIFIERS and len(words) > 1:
            if words[1] in {"namespace", "section"}:
                words = words[1:]
        if words:
            if words[0] == "namespace" and len(words) > 1:
                for part in words[1].split("."):
                    if part:
                        stack.append(("namespace", part))
            elif words[0] == "section":
                stack.append(("section", words[1] if len(words) > 1 else ""))
            elif words[0] == "end":
                name = words[1] if len(words) > 1 else ""
                if not name:
                    if stack:
                        stack.pop()
                else:
                    parts = name.split(".")
                    while stack and parts:
                        if stack[-1][1] == parts[-1] or stack[-1][1] == "":
                            stack.pop()
                            parts.pop()
                        else:
                            break
        offset += len(line)
    return stack


def namespace_at(code: str, pos: int) -> str:
    frames = frame_stack_until(code, pos)
    parts = [name for kind, name in frames if kind == "namespace" and name]
    return ".".join(parts)


def build() -> dict:
    files = iter_lean_files()
    modules: dict[str, dict] = {}
    decls: list[dict] = []

    for path in files:
        original = path.read_text(encoding="utf-8", errors="replace")
        code = strip_comments(original)
        module = module_name(path)
        imports = []
        for m in IMPORT_RE.finditer(original):
            # import внутри комментария отсекаем грубо: строка должна
            # существовать и в очищенном коде как import.
            imports.append(m.group(1))
        # Оставить import, чья строка не стала пустой из-за комментария.
        clean_imports = []
        for line in code.splitlines():
            mm = IMPORT_RE.match(line.strip())
            if mm:
                clean_imports.append(mm.group(1))
        modules[module] = {
            "module": module,
            "library": library_of(module),
            "area": area_of(module),
            "domain": domain_path(module),
            "imports": clean_imports,
            "path": str(path.relative_to(PHYS)),
        }
        line_index = line_starts(code)
        def line_no(idx: int) -> int:
            # бинарный поиск не обязателен
            lo, hi = 0, len(line_index) - 1
            while lo < hi:
                mid = (lo + hi + 1) // 2
                if line_index[mid] <= idx:
                    lo = mid
                else:
                    hi = mid - 1
            return lo + 1

        for start, end, kind in decl_spans(code):
            fragment = code[start:end]
            name = parse_header(fragment, kind)
            if not name:
                if kind != "instance":
                    continue
                name = ""
            ns = namespace_at(code, start)
            sig, val = split_signature(fragment, kind)
            # Имя самого объявления не считается ссылкой.
            sig_ids = [t for t in identifiers(sig) if t != name]
            val_ids = [t for t in identifiers(val) if t != name]
            doc = docstring_before(original, line_no(start)) if name else ""
            decls.append(
                {
                    "module": module,
                    "library": library_of(module),
                    "area": area_of(module),
                    "domain": ".".join(domain_path(module)),
                    "namespace": ns,
                    "kind": kind,
                    "name": name or f"instance@{line_no(start)}",
                    "anonymous": not name,
                    "doc": doc,
                    "sig_ids": sig_ids,
                    "val_ids": val_ids,
                    "line": line_no(start),
                }
            )

    # Индекс коротких имён.
    by_name: dict[str, list[int]] = defaultdict(list)
    for i, d in enumerate(decls):
        if d["anonymous"]:
            continue
        by_name[d["name"]].append(i)

    # Импорты внутри корпуса. Корень библиотеки импортирует почти всё,
    # поэтому для разрешения имён берём только прямые импорты файла
    # плюс сам файл. Так разные «energy» не склеиваются через агрегатор.
    corpus = set(modules)
    for module, info in modules.items():
        info["internal_imports"] = [x for x in info["imports"] if x in corpus]
        info["mathlib_imports"] = [x for x in info["imports"] if x.startswith("Mathlib")]
        info["other_imports"] = [
            x for x in info["imports"] if x not in corpus and not x.startswith("Mathlib")
        ]

    def resolve(token: str, module: str) -> int | None:
        cands = by_name.get(token)
        if not cands:
            return None
        own = [i for i in cands if decls[i]["module"] == module]
        if len(own) == 1:
            return own[0]
        if len(own) > 1:
            return None
        imported = set(modules[module]["internal_imports"])
        hit = [i for i in cands if decls[i]["module"] in imported]
        if len(hit) == 1:
            return hit[0]
        return None

    edges = []
    seen = set()
    for src, d in enumerate(decls):
        roles = (("usesInType", d["sig_ids"]), ("usesInValue", d["val_ids"]))
        for role, tokens in roles:
            for tok in tokens:
                dst = resolve(tok, d["module"])
                if dst is None or dst == src:
                    continue
                key = (src, dst, role)
                if key in seen:
                    continue
                seen.add(key)
                edges.append({"src": src, "dst": dst, "role": role})

    # Узлы без списков токенов — они нужны были только для рёбер.
    nodes = []
    for i, d in enumerate(decls):
        nodes.append(
            {
                "id": i,
                "name": d["name"],
                "kind": d["kind"],
                "module": d["module"],
                "library": d["library"],
                "area": d["area"],
                "domain": d["domain"],
                "namespace": d["namespace"],
                "doc": d["doc"],
                "line": d["line"],
                "anonymous": d["anonymous"],
            }
        )

    return {"modules": modules, "nodes": nodes, "edges": edges}


def summarize(graph: dict) -> dict:
    nodes = graph["nodes"]
    edges = graph["edges"]
    modules = graph["modules"]

    def count_by(items, key):
        acc: dict[str, int] = defaultdict(int)
        for it in items:
            acc[key(it)] += 1
        return dict(sorted(acc.items(), key=lambda kv: (-kv[1], kv[0])))

    kinds = count_by(nodes, lambda n: n["kind"])
    by_lib = count_by(nodes, lambda n: n["library"])
    areas = count_by(
        [n for n in nodes if n["library"] == "Physlib"],
        lambda n: n["area"],
    )
    physlib_kinds = count_by(
        [n for n in nodes if n["library"] == "Physlib"],
        lambda n: n["kind"],
    )
    domains = count_by(nodes, lambda n: n["domain"])
    edge_roles = count_by(edges, lambda e: e["role"])

    # Степени исхода по утверждениям.
    out_deg = [0] * len(nodes)
    in_deg = [0] * len(nodes)
    for e in edges:
        out_deg[e["src"]] += 1
        in_deg[e["dst"]] += 1
    hist: dict[str, int] = defaultdict(int)
    for d in out_deg:
        hist[str(d)] += 1

    # Импорты между областями курируемой библиотеки, без корневого агрегатора.
    area_edges: dict[str, int] = defaultdict(int)
    area_nodes: dict[str, int] = defaultdict(int)
    for n in nodes:
        if n["library"] == "Physlib" and n["area"] != "(корень)":
            area_nodes[n["area"]] += 1
    for module, info in modules.items():
        if info["library"] != "Physlib":
            continue
        if info["area"] == "(корень)":
            continue
        for imp in info["internal_imports"]:
            target = modules.get(imp)
            if not target or target["library"] != "Physlib":
                continue
            if target["area"] in {"(корень)", info["area"]}:
                continue
            area_edges[f"{info['area']}→{target['area']}"] += 1

    # Пример: сохранение энергии осциллятора, если разбор его нашёл.
    case_name = "energy_conservation_of_equationOfMotion"
    case = None
    for n in nodes:
        if (
            n["name"] == case_name
            and "HarmonicOscillator.Basic" in n["module"]
            and n["library"] == "Physlib"
        ):
            case = n
            break
    case_view = None
    if case:
        src = case["id"]
        linked = []
        for e in edges:
            if e["src"] != src:
                continue
            dst = nodes[e["dst"]]
            linked.append(
                {
                    "role": e["role"],
                    "name": dst["name"],
                    "kind": dst["kind"],
                    "module": dst["module"],
                }
            )
        case_view = {
            "name": case["name"],
            "kind": case["kind"],
            "module": case["module"],
            "area": case["area"],
            "domain": case["domain"],
            "namespace": case["namespace"],
            "doc": case["doc"],
            "line": case["line"],
            "edges": linked,
        }

    # Самые цитируемые внутри корпуса имена — для проверки, что хабы осмысленные.
    inbound: dict[int, int] = defaultdict(int)
    for e in edges:
        inbound[e["dst"]] += 1
    hubs = sorted(inbound.items(), key=lambda kv: -kv[1])[:12]
    hub_view = [
        {
            "name": nodes[i]["name"],
            "kind": nodes[i]["kind"],
            "area": nodes[i]["area"],
            "library": nodes[i]["library"],
            "inbound": c,
        }
        for i, c in hubs
    ]
    concept_kinds = {"structure", "def", "class", "abbrev", "inductive"}
    physlib_concepts = []
    for i, c in sorted(inbound.items(), key=lambda kv: -kv[1]):
        n = nodes[i]
        if n["library"] != "Physlib" or n["kind"] not in concept_kinds:
            continue
        if n["area"] == "(корень)":
            continue
        physlib_concepts.append(
            {
                "name": n["name"],
                "kind": n["kind"],
                "area": n["area"],
                "inbound": c,
            }
        )
        if len(physlib_concepts) == 8:
            break
    physlib_domains = {
        n["domain"] for n in nodes if n["library"] == "Physlib"
    }

    index_modules = sum(
        1 for m in modules.values() if m["area"] == "(корень)"
    )
    return {
        "source": "https://github.com/leanprover-community/physlib",
        "commit": _commit(),
        "files": len(modules),
        "statements": len(nodes),
        "edges": len(edges),
        "domains": len(domains),
        "kinds": kinds,
        "by_library": by_lib,
        "physlib_areas": areas,
        "physlib_kinds": physlib_kinds,
        "edge_roles": edge_roles,
        "out_degree_hist": dict(sorted(hist.items(), key=lambda kv: int(kv[0]))),
        "area_import_edges": dict(
            sorted(area_edges.items(), key=lambda kv: -kv[1])[:40]
        ),
        "area_nodes": dict(sorted(area_nodes.items(), key=lambda kv: -kv[1])),
        "mathlib_import_lines": sum(len(m["mathlib_imports"]) for m in modules.values()),
        "internal_import_lines": sum(len(m["internal_imports"]) for m in modules.values()),
        "index_modules": index_modules,
        "case": case_view,
        "hubs": hub_view,
        "physlib_concepts": physlib_concepts,
        "physlib_domains": len(physlib_domains),
        "physlib_edges": sum(
            1
            for e in edges
            if nodes[e["src"]]["library"] == "Physlib"
            and nodes[e["dst"]]["library"] == "Physlib"
        ),
        "named_statements": sum(1 for n in nodes if not n["anonymous"]),
        "with_doc": sum(1 for n in nodes if n["doc"]),
    }


def _commit() -> str:
    head = PHYS / ".git" / "HEAD"
    # shallow clone: rev-parse через git, если доступен
    import subprocess

    try:
        out = subprocess.check_output(
            ["git", "-C", str(PHYS), "rev-parse", "HEAD"],
            text=True,
        ).strip()
        return out
    except Exception:
        return ""


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    graph = build()
    summary = summarize(graph)
    # Полный граф нужен запросам и рисункам. Токены в узлы не пишем.
    (OUT / "graph.json").write_text(
        json.dumps(
            {"nodes": graph["nodes"], "edges": graph["edges"]},
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    modules_out = {
        k: {
            "library": v["library"],
            "area": v["area"],
            "domain": v["domain"],
            "internal_imports": v["internal_imports"],
            "mathlib_imports": len(v["mathlib_imports"]),
        }
        for k, v in graph["modules"].items()
    }
    (OUT / "modules.json").write_text(
        json.dumps(modules_out, ensure_ascii=False),
        encoding="utf-8",
    )
    (OUT / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(json.dumps({k: summary[k] for k in (
        "commit", "files", "statements", "edges", "domains", "kinds",
        "by_library", "edge_roles", "case", "hubs",
    )}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
