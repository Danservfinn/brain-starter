from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import html
import json
import os
import re
import shutil
import sys
from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from importlib import resources
from pathlib import Path
from typing import Any, Iterable

from . import __version__

REQUIRED_DIRS = [
    "raw/assets",
    "raw/cleaned",
    "raw/sources",
    "entities",
    "projects",
    "infrastructure",
    "concepts",
    "analyses",
    "docs/plans",
    "folds",
    "dashboards",
    "scripts",
    "graphify-out",
    "operations/inbox",
    "operations/tasks",
    "operations/receipts",
    "operations/telemetry",
    "queue",
    "status",
    "receipts",
]

REQUIRED_FILES = ["AGENTS.md", "CLAUDE.md", "HERMES.md", "index.md", "home.md", "hot.md", "todo.md", "log.md"]
AGENT_REQUIRED_DIRS = [
    "operations/inbox",
    "operations/tasks",
    "operations/receipts",
    "operations/telemetry",
    "queue",
    "status",
    "receipts",
]
AGENT_REQUIRED_FILES = ["AGENTS.md", "CLAUDE.md", "HERMES.md", "config/brain-kit.toml"]
WORK_SCOPE_FILE = "WORK-SCOPE.md"
WORK_SCOPE_APPEND_MARKER = "## Work-Scoped Vault Rules"
FRONTMATTER_REQUIRED = ["type", "status", "updated", "created", "sources", "tags"]
FRONTMATTER_DIR_TYPES = {
    "entities": "entity",
    "projects": "project",
    "infrastructure": "infrastructure",
    "concepts": "concept",
    "analyses": "analysis",
}
EXEMPT_FRONTMATTER = {
    "AGENTS.md",
    "CLAUDE.md",
    "HERMES.md",
    "index.md",
    "home.md",
    "hot.md",
    "todo.md",
    "log.md",
    "README.md",
    WORK_SCOPE_FILE,
}
GRAPH_INCLUDE_DIRS = ["entities", "projects", "infrastructure", "concepts", "analyses", "docs", "folds"]
AGENT_CHOICES = ["codex", "claude", "hermes", "all", "none"]
PRIVACY_TIERS = ["public", "public_safe", "private", "hard_private", "mixed"]
WIKILINK_RE = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]+)?(?:\|[^\]]+)?\]\]")
HEADING_RE = re.compile(r"^(#{1,3})\s+(.+?)\s*$", re.M)
TAG_RE = re.compile(r"(?<!\w)#([A-Za-z][A-Za-z0-9_-]{2,})")
SENSITIVE_PATH_RE = re.compile(
    r"(hard-private|secret|secrets|credential|credentials|token|password|passwd|api[-_]?key|\.env|private|tax|irs|bank|financial|medical|legal)",
    re.I,
)
SECRET_CONTENT_RE = re.compile(
    r"(sk-[A-Za-z0-9_-]{16,}|gh[pousr]_[A-Za-z0-9_]{20,}|BEGIN (RSA |EC |OPENSSH |PGP )?PRIVATE KEY|ANTHROPIC_API_KEY\s*=|OPENAI_API_KEY\s*=|MOONSHOT_API_KEY\s*=)",
    re.I,
)


@dataclass
class CheckResult:
    errors: list[str]
    warnings: list[str]

    @property
    def ok(self) -> bool:
        return not self.errors


def today() -> str:
    return dt.date.today().isoformat()


def now_utc() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def root_path(value: str | Path) -> Path:
    return Path(value).expanduser().resolve()


def slugify(value: str, fallback: str = "item") -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", value.lower()).strip("-")
    return slug or fallback


def node_id(*parts: str) -> str:
    raw = "_".join(parts)
    return re.sub(r"[^a-zA-Z0-9_]+", "_", raw).strip("_").lower()[:180] or "node"


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def render_template(text: str, values: dict[str, str]) -> str:
    for key, value in values.items():
        text = text.replace("{{" + key + "}}", value)
    return text


def copy_template_tree(dest: Path, values: dict[str, str], force: bool) -> tuple[int, int]:
    base = resources.files("llm_brain_kit").joinpath("template")
    written = 0
    skipped = 0

    def walk(src: Any, rel: Path) -> None:
        nonlocal written, skipped
        if src.is_dir():
            (dest / rel).mkdir(parents=True, exist_ok=True)
            for child in src.iterdir():
                walk(child, rel / child.name)
            return
        target = dest / rel
        if target.exists() and not force:
            skipped += 1
            return
        data = src.read_bytes()
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        else:
            write_text(target, render_template(text, values))
        written += 1

    walk(base, Path())
    return written, skipped


def bundled_skill_names() -> list[str]:
    base = resources.files("llm_brain_kit").joinpath("skills")
    if not base.is_dir():
        return []
    return sorted(child.name for child in base.iterdir() if child.is_dir() and child.joinpath("SKILL.md").is_file())


def default_skill_dest(target: str) -> Path:
    home = Path.home()
    if target == "claude":
        return home / ".claude" / "skills"
    if target == "codex":
        return home / ".codex" / "skills"
    raise ValueError(f"unknown skills target: {target}")


def install_skill_tree(dest_root: Path, names: list[str], force: bool) -> tuple[int, int, list[Path]]:
    base = resources.files("llm_brain_kit").joinpath("skills")
    written = 0
    skipped = 0
    installed: list[Path] = []
    for name in names:
        src_dir = base.joinpath(name)
        if not src_dir.is_dir():
            raise SystemExit(f"Unknown bundled skill: {name}")
        dest_dir = dest_root / name
        dest_dir.mkdir(parents=True, exist_ok=True)
        installed.append(dest_dir)
        for src in src_dir.iterdir():
            if not src.is_file():
                continue
            dst = dest_dir / src.name
            if dst.exists() and not force:
                skipped += 1
                continue
            dst.write_bytes(src.read_bytes())
            written += 1
    return written, skipped, installed


def work_scope_text() -> str:
    return """# Work Brain Scope

This vault is for employer-approved work context only. Treat its contents as employer-controlled work product.

## Rules

- Keep this vault separate from any personal Brain vault.
- Do not store personal finance, legal, medical, tax, credentials, or private personal material.
- Do not store secrets, tokens, passwords, private keys, `.env` files, session cookies, or customer credentials.
- Do not push this vault to a personal GitHub account or personal sync service.
- Customer data, regulated data, private communications, proprietary documents, tickets, emails, and source code may be stored only when employer policy explicitly permits it and the vault stays local-only.
- Do not enable external publishing, external LLM ingestion, or remote sync without explicit employer approval.
- If a file is ambiguous, leave it out and ask before ingesting it.

## Links

- [[home]]
- [[index]]
- [[privacy-tiers]]
"""


def work_scope_agents_append() -> str:
    return f"""

{WORK_SCOPE_APPEND_MARKER}

This is a work-scoped Brain vault. Treat all contents as employer-controlled work product.

- Keep this vault separate from any personal Brain vault.
- Never copy personal/private data into this vault.
- Never copy secrets, `.env` files, credentials, private keys, session cookies, or customer credentials into this vault.
- Do not publish, sync, or push this vault to personal infrastructure.
- Customer context, proprietary docs, tickets, emails, source code, regulated data, and private work communications are allowed only when employer policy permits local-only storage.
- Keep permitted customer/work data local to this device unless employer policy explicitly approves another destination.
- If the safety or ownership boundary is unclear, stop and ask.
"""


def apply_work_scope(root: Path, force: bool) -> tuple[bool, bool]:
    scope_path = root / WORK_SCOPE_FILE
    wrote_scope = False
    if force or not scope_path.exists():
        write_text(scope_path, work_scope_text())
        wrote_scope = True

    agents_path = root / "AGENTS.md"
    existing = read_text(agents_path) if agents_path.exists() else ""
    appended_agents = False
    if WORK_SCOPE_APPEND_MARKER not in existing:
        write_text(agents_path, existing.rstrip() + work_scope_agents_append())
        appended_agents = True
    return wrote_scope, appended_agents


def parse_frontmatter(path: Path) -> dict[str, Any] | None:
    text = read_text(path)
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---", 4)
    if end == -1:
        return None
    raw = text[4:end].strip()
    data: dict[str, Any] = {}
    for line in raw.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip()
        if value.startswith("[") and value.endswith("]"):
            inner = value[1:-1].strip()
            data[key] = [item.strip().strip("'\"") for item in inner.split(",") if item.strip()]
        elif value.lower() in {"true", "false"}:
            data[key] = value.lower() == "true"
        else:
            try:
                data[key] = int(value)
            except ValueError:
                data[key] = value.strip("'\"")
    return data


def markdown_files(root: Path) -> list[Path]:
    ignored = {".git", ".obsidian", "graphify-out", "__pycache__"}
    out = []
    for p in root.rglob("*.md"):
        if any(part in ignored for part in p.relative_to(root).parts):
            continue
        out.append(p)
    return sorted(out)


def first_heading(path: Path) -> str:
    for line in read_text(path).splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return path.stem.replace("-", " ").title()


def frontmatter_description(path: Path) -> str:
    text = read_text(path)
    lines = text.splitlines()
    for line in lines:
        if line and not line.startswith("---") and not line.startswith("#") and not line.startswith(">"):
            return line.strip()[:140]
    return first_heading(path)


def wikilink_target(path: Path) -> str:
    return path.stem


def build_index_text(root: Path) -> str:
    sections: dict[str, list[str]] = defaultdict(list)
    for dirname, label in [
        ("entities", "Entities"),
        ("projects", "Projects"),
        ("infrastructure", "Infrastructure"),
        ("concepts", "Concepts"),
        ("analyses", "Analyses"),
    ]:
        folder = root / dirname
        if not folder.exists():
            continue
        for path in sorted(folder.glob("*.md")):
            sections[label].append(f"- [[{wikilink_target(path)}]] - {frontmatter_description(path)}")

    parts = [
        "# Index",
        "",
        "Master catalog of wiki pages. Regenerate with `brain-kit index . --write`.",
        "",
        "## Operating Pages",
        "",
        "- [[home]] - Strategic dashboard",
        "- [[hot]] - Read-first operating cache",
        "- [[todo]] - Task rollups",
        "- [[log]] - Chronological operation log",
        "",
    ]
    for label in ["Entities", "Projects", "Infrastructure", "Concepts", "Analyses"]:
        parts.extend([f"## {label}", ""])
        parts.extend(sections.get(label) or ["- No pages yet."])
        parts.append("")
    return "\n".join(parts).rstrip() + "\n"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def load_manifest(root: Path) -> dict[str, Any]:
    path = root / "raw/.manifest.json"
    if path.exists():
        manifest = json.loads(read_text(path))
        manifest.setdefault("version", 1)
        manifest.setdefault("schema_version", "brain-source-capture-manifest/v1")
        manifest.setdefault("sources", [])
        return manifest
    return {"version": 1, "schema_version": "brain-source-capture-manifest/v1", "created": now_utc(), "sources": []}


def save_manifest(root: Path, manifest: dict[str, Any]) -> None:
    manifest["updated"] = now_utc()
    write_text(root / "raw/.manifest.json", json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")


def collect_graph_sources(root: Path, max_file_bytes: int) -> list[Path]:
    files: list[Path] = []
    for dirname in GRAPH_INCLUDE_DIRS:
        folder = root / dirname
        if not folder.exists():
            continue
        for path in sorted(folder.rglob("*.md")):
            rel = path.relative_to(root)
            if SENSITIVE_PATH_RE.search(str(rel)):
                continue
            try:
                if path.stat().st_size > max_file_bytes:
                    continue
            except FileNotFoundError:
                continue
            text = read_text(path)[:200_000]
            if SECRET_CONTENT_RE.search(text):
                continue
            files.append(path)
    return files


def add_node(nodes: dict[str, dict[str, Any]], nid: str, label: str, kind: str, source_file: str, loc: str = "") -> None:
    nodes.setdefault(
        nid,
        {
            "id": nid,
            "label": label[:160],
            "file_type": kind,
            "source_file": source_file,
            "source_location": loc,
            "confidence_score": 1.0,
        },
    )


def add_edge(edges: list[dict[str, Any]], src: str, tgt: str, relation: str, source_file: str, loc: str = "", weight: float = 1.0) -> None:
    edges.append(
        {
            "source": src,
            "target": tgt,
            "relation": relation,
            "confidence": "EXTRACTED",
            "confidence_score": 1.0,
            "source_file": source_file,
            "source_location": loc,
            "weight": weight,
        }
    )


def assign_communities(nodes: dict[str, dict[str, Any]], edges: list[dict[str, Any]]) -> dict[str, set[str]]:
    adj: dict[str, set[str]] = defaultdict(set)
    for edge in edges:
        src = str(edge["source"])
        tgt = str(edge["target"])
        adj[src].add(tgt)
        adj[tgt].add(src)
    seen: set[str] = set()
    communities: dict[str, set[str]] = {}
    cid = 0
    for nid in sorted(nodes):
        if nid in seen:
            continue
        q = deque([nid])
        seen.add(nid)
        members: set[str] = set()
        while q:
            cur = q.popleft()
            members.add(cur)
            for nxt in adj.get(cur, set()):
                if nxt not in seen:
                    seen.add(nxt)
                    q.append(nxt)
        communities[str(cid)] = members
        for member in members:
            nodes[member]["community"] = cid
        cid += 1
    return communities


def build_graph(root: Path, max_file_bytes: int) -> tuple[dict[str, Any], dict[str, Any]]:
    files = collect_graph_sources(root, max_file_bytes)
    nodes: dict[str, dict[str, Any]] = {}
    edges: list[dict[str, Any]] = []

    for path in files:
        rel = path.relative_to(root).as_posix()
        text = read_text(path)
        doc = node_id("doc", rel)
        add_node(nodes, doc, rel, "document", rel, "L1")

        fm = parse_frontmatter(path) or {}
        for tag in fm.get("tags", []) if isinstance(fm.get("tags"), list) else []:
            tid = node_id("tag", str(tag))
            add_node(nodes, tid, "#" + str(tag), "tag", rel, "frontmatter")
            add_edge(edges, doc, tid, "tagged", rel, "frontmatter", 0.7)

        for match in list(HEADING_RE.finditer(text))[:40]:
            line = text.count("\n", 0, match.start()) + 1
            label = match.group(2).strip().strip("#")
            hid = node_id("heading", rel, label)
            add_node(nodes, hid, label, "heading", rel, f"L{line}")
            add_edge(edges, doc, hid, "has_heading", rel, f"L{line}", 0.8)

        for match in list(WIKILINK_RE.finditer(text))[:120]:
            target = match.group(1).strip()
            if not target or SENSITIVE_PATH_RE.search(target):
                continue
            line = text.count("\n", 0, match.start()) + 1
            tid = node_id("wiki", target)
            add_node(nodes, tid, target, "wikilink", rel, f"L{line}")
            add_edge(edges, doc, tid, "wikilinks_to", rel, f"L{line}", 1.0)

        for match in list(TAG_RE.finditer(text))[:60]:
            tag = match.group(1)
            line = text.count("\n", 0, match.start()) + 1
            tid = node_id("tag", tag)
            add_node(nodes, tid, "#" + tag, "tag", rel, f"L{line}")
            add_edge(edges, doc, tid, "tagged", rel, f"L{line}", 0.6)

    communities = assign_communities(nodes, edges)
    graph = {"nodes": list(nodes.values()), "links": edges}
    summary = {
        "generated_at": now_utc(),
        "brain_root": str(root),
        "curated_source_count": len(files),
        "source_files": [p.relative_to(root).as_posix() for p in files],
        "nodes": len(nodes),
        "edges": len(edges),
        "communities": len(communities),
        "token_cost": {"input": 0, "output": 0},
        "secret_scan": {"passed": True, "findings": []},
    }
    return graph, summary


def secret_scan_tree(root: Path) -> dict[str, Any]:
    findings: list[dict[str, str]] = []
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        text = read_text(path)[:3_000_000]
        for match in SECRET_CONTENT_RE.finditer(text):
            findings.append({"path": str(path), "match": match.group(0)[:80]})
    return {"passed": not findings, "findings": findings}


def graph_report(graph: dict[str, Any], summary: dict[str, Any]) -> str:
    nodes = graph["nodes"]
    links = graph["links"]
    degree: Counter[str] = Counter()
    for edge in links:
        degree[str(edge["source"])] += 1
        degree[str(edge["target"])] += 1
    by_id = {str(n["id"]): n for n in nodes}
    top = degree.most_common(15)
    communities = Counter(str(n.get("community", "unknown")) for n in nodes)
    parts = [
        "# Brain Graphify Generated Index",
        "",
        "This is a deterministic, local, no-network graph index. Markdown remains the source of truth.",
        "",
        "## Summary",
        "",
        f"- Generated: `{summary['generated_at']}`",
        f"- Sources: `{summary['curated_source_count']}`",
        f"- Nodes: `{summary['nodes']}`",
        f"- Edges: `{summary['edges']}`",
        f"- Communities: `{summary['communities']}`",
        f"- Token cost: `{summary['token_cost']}`",
        "",
        "## Top Nodes",
        "",
    ]
    if top:
        for nid, count in top:
            node = by_id.get(nid, {"label": nid, "file_type": ""})
            parts.append(f"- `{count}` - {node.get('label')} ({node.get('file_type')})")
    else:
        parts.append("- No edges yet.")
    parts.extend(["", "## Communities", ""])
    for cid, count in communities.most_common():
        parts.append(f"- community `{cid}`: `{count}` nodes")
    parts.extend(["", "## Source Files", ""])
    for source in summary["source_files"][:200]:
        parts.append(f"- `{source}`")
    return "\n".join(parts).rstrip() + "\n"


def graph_html(graph: dict[str, Any], summary: dict[str, Any]) -> str:
    nodes = graph["nodes"]
    links = graph["links"]
    degree: Counter[str] = Counter()
    for edge in links:
        degree[str(edge["source"])] += 1
        degree[str(edge["target"])] += 1
    rows = sorted(nodes, key=lambda n: (-degree[str(n["id"])], str(n["label"]).lower()))[:300]
    list_items = "\n".join(
        f"<li><strong>{html.escape(str(n['label']))}</strong> <code>{html.escape(str(n.get('file_type', '')))}</code> degree={degree[str(n['id'])]}</li>"
        for n in rows
    )
    data = html.escape(json.dumps({"summary": summary, "nodes": nodes[:500], "links": links[:1000]}, indent=2))
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Brain Graph</title>
  <style>
    body {{ font-family: ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; margin: 2rem; line-height: 1.5; color: #17202a; }}
    code, pre {{ background: #f4f6f8; border-radius: 4px; padding: 0.1rem 0.25rem; }}
    pre {{ padding: 1rem; overflow: auto; }}
    .stats {{ display: flex; gap: 1rem; flex-wrap: wrap; }}
    .stat {{ border: 1px solid #d8dee4; border-radius: 8px; padding: 0.75rem 1rem; min-width: 8rem; }}
  </style>
</head>
<body>
  <h1>Brain Graph</h1>
  <p>Generated locally by <code>brain-kit</code>. Markdown remains the source of truth.</p>
  <section class="stats">
    <div class="stat"><strong>{summary['nodes']}</strong><br>nodes</div>
    <div class="stat"><strong>{summary['edges']}</strong><br>edges</div>
    <div class="stat"><strong>{summary['communities']}</strong><br>communities</div>
    <div class="stat"><strong>{summary['curated_source_count']}</strong><br>sources</div>
  </section>
  <h2>Top Nodes</h2>
  <ol>{list_items}</ol>
  <h2>Graph JSON Preview</h2>
  <pre>{data}</pre>
</body>
</html>
"""


def load_graph(root: Path, graph_path: str | None = None) -> tuple[dict[str, Any], dict[str, Any]]:
    graph_file = Path(graph_path).expanduser().resolve() if graph_path else root / "graphify-out/graph.json"
    summary_file = graph_file.parent / "summary.json"
    if not graph_file.exists():
        raise SystemExit(f"Missing graph: {graph_file}. Run `brain-kit graphify {root} --promote` first.")
    graph = json.loads(read_text(graph_file))
    summary = json.loads(read_text(summary_file)) if summary_file.exists() else {}
    return graph, summary


def graph_indexes(graph: dict[str, Any]) -> tuple[dict[str, dict[str, Any]], dict[str, set[str]], list[dict[str, Any]]]:
    nodes = {str(n["id"]): n for n in graph.get("nodes", []) if "id" in n}
    links = graph.get("links", [])
    adj: dict[str, set[str]] = defaultdict(set)
    for edge in links:
        src = str(edge.get("source") or "")
        tgt = str(edge.get("target") or "")
        if src and tgt:
            adj[src].add(tgt)
            adj[tgt].add(src)
    return nodes, adj, links


def score_match(node: dict[str, Any], query: str) -> tuple[int, str]:
    q = query.lower().strip()
    label = str(node.get("label", "")).lower()
    nid = str(node.get("id", "")).lower()
    source = str(node.get("source_file", "")).lower()
    hay = " ".join([label, nid, source, str(node.get("file_type", "")).lower()])
    if not q:
        return 0, ""
    if label == q or nid == q:
        return 1000, "exact"
    if q in label:
        return 800, "label"
    if q in source:
        return 650, "source"
    terms = [t for t in re.split(r"\W+", q) if t]
    hits = sum(1 for t in terms if t in hay)
    if hits:
        return 100 * hits, f"{hits}/{len(terms)} terms"
    return 0, ""


def find_nodes(nodes: dict[str, dict[str, Any]], query: str, limit: int) -> list[tuple[int, str, dict[str, Any]]]:
    matches = []
    for node in nodes.values():
        score, reason = score_match(node, query)
        if score:
            matches.append((score, reason, node))
    matches.sort(key=lambda item: (-item[0], str(item[2].get("label", "")).lower()))
    return matches[:limit]


def node_line(node: dict[str, Any], degree: int | None = None) -> str:
    bits = [str(node.get("label") or node.get("id"))]
    if node.get("file_type"):
        bits.append(f"type={node['file_type']}")
    if node.get("community") is not None:
        bits.append(f"community={node['community']}")
    if node.get("source_file"):
        loc = ":" + str(node.get("source_location")) if node.get("source_location") else ""
        bits.append(f"source={node['source_file']}{loc}")
    if degree is not None:
        bits.append(f"degree={degree}")
    return " | ".join(bits)


def resolve_node(nodes: dict[str, dict[str, Any]], query: str) -> dict[str, Any] | None:
    if query in nodes:
        return nodes[query]
    matches = find_nodes(nodes, query, 1)
    return matches[0][2] if matches else None


def check_vault(root: Path) -> CheckResult:
    errors: list[str] = []
    warnings: list[str] = []

    for dirname in REQUIRED_DIRS:
        if not (root / dirname).is_dir():
            errors.append(f"missing directory: {dirname}")
    for filename in REQUIRED_FILES:
        if not (root / filename).is_file():
            errors.append(f"missing file: {filename}")

    index_text = read_text(root / "index.md") if (root / "index.md").exists() else ""
    for path in markdown_files(root):
        rel = path.relative_to(root).as_posix()
        if path.name in EXEMPT_FRONTMATTER or rel.startswith("raw/") or rel.startswith("folds/README"):
            continue
        fm = parse_frontmatter(path)
        if fm is None:
            errors.append(f"missing frontmatter: {rel}")
            continue
        for key in FRONTMATTER_REQUIRED:
            if key not in fm:
                errors.append(f"missing `{key}` in frontmatter: {rel}")
        top = rel.split("/", 1)[0]
        expected = FRONTMATTER_DIR_TYPES.get(top)
        if expected and fm.get("type") != expected:
            errors.append(f"frontmatter type for {rel} should be `{expected}`, got `{fm.get('type')}`")
        if "updated" in fm and str(fm["updated"]) != today():
            warnings.append(f"updated is not today for {rel}: {fm['updated']}")
        links = WIKILINK_RE.findall(read_text(path))
        if len(links) < 2:
            warnings.append(f"low outbound wikilink count ({len(links)}): {rel}")
        if path.parent.name in FRONTMATTER_DIR_TYPES and f"[[{path.stem}]]" not in index_text:
            warnings.append(f"not listed in index.md: {rel}")

    return CheckResult(errors=errors, warnings=warnings)


def cmd_init(args: argparse.Namespace) -> int:
    root = root_path(args.path)
    values = {
        "vault_name": args.name,
        "owner": args.owner,
        "today": today(),
        "package_version": __version__,
        "agent_mode": args.agent,
    }
    root.mkdir(parents=True, exist_ok=True)
    written, skipped = copy_template_tree(root, values, args.force)
    work_scope = None
    if args.work:
        work_scope = apply_work_scope(root, args.force)
    print(f"Initialized {root}")
    print(f"written={written} skipped={skipped}")
    if work_scope is not None:
        print(f"work_scope_file={'written' if work_scope[0] else 'kept'} agents_rules={'appended' if work_scope[1] else 'present'}")
    print(f"agent={args.agent}")
    print(f"Next: brain-kit doctor {root}")
    return 0


def cmd_doctor(args: argparse.Namespace) -> int:
    root = root_path(args.path)
    result = check_vault(root)
    print(f"Brain root: {root}")
    if result.errors:
        print("\nErrors:")
        for item in result.errors:
            print(f"- {item}")
    if result.warnings:
        print("\nWarnings:")
        for item in result.warnings:
            print(f"- {item}")
    if result.ok:
        print("\nOK")
    return 0 if result.ok else 1


def check_agent_contract(root: Path) -> CheckResult:
    errors: list[str] = []
    warnings: list[str] = []

    for dirname in AGENT_REQUIRED_DIRS:
        if not (root / dirname).is_dir():
            errors.append(f"missing agent directory: {dirname}")
    for filename in AGENT_REQUIRED_FILES:
        if not (root / filename).is_file():
            errors.append(f"missing agent file: {filename}")

    config_path = root / "config/brain-kit.toml"
    config = read_text(config_path) if config_path.exists() else ""
    for section in ["[vault]", "[privacy]", "[agent]"]:
        if section not in config:
            errors.append(f"missing config section: {section}")

    agents = read_text(root / "AGENTS.md") if (root / "AGENTS.md").exists() else ""
    claude = read_text(root / "CLAUDE.md") if (root / "CLAUDE.md").exists() else ""
    hermes = read_text(root / "HERMES.md") if (root / "HERMES.md").exists() else ""
    if "brain-kit agent doctor" not in agents:
        warnings.append("AGENTS.md does not mention `brain-kit agent doctor`")
    if "brain-kit agent doctor" not in claude:
        warnings.append("CLAUDE.md does not mention `brain-kit agent doctor`")
    if "operations/inbox" not in hermes or "operations/receipts" not in hermes:
        errors.append("HERMES.md must document operations inbox and receipts")

    return CheckResult(errors=errors, warnings=warnings)


def cmd_agent_doctor(args: argparse.Namespace) -> int:
    root = root_path(args.root)
    result = check_agent_contract(root)
    print(f"Brain root: {root}")
    if result.errors:
        print("\nErrors:")
        for item in result.errors:
            print(f"- {item}")
    if result.warnings:
        print("\nWarnings:")
        for item in result.warnings:
            print(f"- {item}")
    if result.ok:
        print("\nAgent contract OK")
    return 0 if result.ok else 1


def privacy_audit_tree(root: Path) -> CheckResult:
    errors: list[str] = []
    warnings: list[str] = []
    ignored = {".git", "__pycache__", ".pytest_cache", ".mypy_cache", "build", "dist"}

    for path in sorted(root.rglob("*")):
        rel_path = path.relative_to(root)
        rel = rel_path.as_posix()
        if any(part in ignored for part in rel_path.parts):
            continue
        if SENSITIVE_PATH_RE.search(rel):
            warnings.append(f"sensitive local-only path: {rel}")
        if not path.is_file():
            continue
        text = read_text(path)[:3_000_000]
        for match in SECRET_CONTENT_RE.finditer(text):
            errors.append(f"secret-looking content in {rel}: {match.group(0)[:80]}")

    return CheckResult(errors=errors, warnings=warnings)


def cmd_privacy_audit(args: argparse.Namespace) -> int:
    root = root_path(args.root)
    result = privacy_audit_tree(root)
    print(f"Brain root: {root}")
    if result.errors:
        print("\nErrors:")
        for item in result.errors:
            print(f"- {item}")
    if result.warnings:
        print("\nWarnings:")
        for item in result.warnings:
            print(f"- {item}")
    if result.ok:
        print("\nPrivacy audit OK")
    return 0 if result.ok else 1


def cmd_index(args: argparse.Namespace) -> int:
    root = root_path(args.path)
    text = build_index_text(root)
    if args.write:
        write_text(root / "index.md", text)
        print(root / "index.md")
    else:
        print(text, end="")
    return 0


def cmd_raw_add(args: argparse.Namespace) -> int:
    root = root_path(args.root)
    src = root_path(args.source)
    if not src.exists() or not src.is_file():
        raise SystemExit(f"not a file: {src}")
    sid = args.id or slugify(src.stem, "source")
    dest = src
    if not args.no_copy:
        dest = root / "raw" / f"{sid}{src.suffix}"
        dest.parent.mkdir(parents=True, exist_ok=True)
        if src != dest:
            shutil.copy2(src, dest)
    rel = dest.relative_to(root).as_posix() if str(dest).startswith(str(root)) else str(dest)
    captured_at = now_utc()
    digest = sha256(dest)
    manifest = load_manifest(root)
    manifest.setdefault("sources", [])
    entry = {
        "id": sid,
        "schema_version": "brain-source-capture-manifest/v1",
        "source_id": sid,
        "source_type": args.kind,
        "privacy_tier": args.privacy_tier,
        "path": rel,
        "kind": args.kind,
        "captured_at": captured_at,
        "source_url": args.url or "",
        "sha256": digest,
        "raw_artifacts": [
            {
                "path": rel,
                "sha256": digest,
                "role": "primary_raw",
            }
        ],
        "pages_touched": [],
        "links_added": [],
        "timestamps": {
            "captured_at": captured_at,
        },
        "verification": {
            "status": "captured",
            "checks": ["sha256"],
            "limitations": [],
            "redactions": [],
        },
        "cleaned_path": "",
        "status": "captured",
        "wiki_pages": [],
        "notes": args.notes or "",
    }
    manifest["sources"] = [e for e in manifest["sources"] if e.get("id") != sid]
    manifest["sources"].append(entry)
    save_manifest(root, manifest)
    print(json.dumps(entry, indent=2))
    return 0


def cmd_fold(args: argparse.Namespace) -> int:
    root = root_path(args.path)
    month = args.month or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m")
    log = root / "log.md"
    lines = read_text(log).splitlines() if log.exists() else []
    selected = [line for line in lines if month in line]
    body = [
        "---",
        "type: analysis",
        "status: active",
        f"updated: {today()}",
        f"created: {today()}",
        "sources: 1",
        "tags: [brain, fold, log]",
        "---",
        "",
        f"# {month} Brain Log Fold",
        "",
        "## Source",
        "",
        f"- [[log]] entries containing `{month}`",
        "- [[home]] for current strategic state",
        "",
        "## Rollup",
        "",
        "- TODO: Summarize the month into durable themes after reviewing the entries below.",
        "",
        "## Source Entries",
        "",
    ]
    body.extend(selected or ["- No matching log entries found."])
    body.extend(["", "## Links", "", "- [[home]]", "- [[index]]", ""])
    text = "\n".join(body)
    if args.write:
        out = root / "folds" / f"{month}-log-fold.md"
        write_text(out, text)
        print(out)
    else:
        print(text)
    return 0


def cmd_graphify(args: argparse.Namespace) -> int:
    root = root_path(args.path)
    out_dir = root / "graphify-out" if args.promote else root_path(args.stage_root)
    graph, summary = build_graph(root, args.max_file_bytes)
    out_dir.mkdir(parents=True, exist_ok=True)
    write_text(out_dir / "graph.json", json.dumps(graph, indent=2, sort_keys=True) + "\n")
    write_text(out_dir / "summary.json", json.dumps(summary, indent=2, sort_keys=True) + "\n")
    write_text(out_dir / "GRAPH_REPORT.md", graph_report(graph, summary))
    write_text(out_dir / "graph.html", graph_html(graph, summary))
    scan = secret_scan_tree(out_dir)
    if not scan["passed"]:
        print(json.dumps({"out_dir": str(out_dir), "secret_scan": scan}, indent=2))
        return 1
    print(
        json.dumps(
            {
                "out_dir": str(out_dir),
                "promoted": args.promote,
                "nodes": summary["nodes"],
                "edges": summary["edges"],
                "communities": summary["communities"],
                "secret_scan": scan,
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_graph_info(args: argparse.Namespace) -> int:
    root = root_path(args.root)
    graph, summary = load_graph(root, args.graph)
    nodes, adj, links = graph_indexes(graph)
    print(f"graph: {args.graph or root / 'graphify-out/graph.json'}")
    print(f"nodes: {len(nodes)}")
    print(f"edges: {len(links)}")
    if summary:
        print(f"generated_at: {summary.get('generated_at')}")
        print(f"curated_sources: {summary.get('curated_source_count')}")
        print(f"communities: {summary.get('communities')}")
        print(f"token_cost: {summary.get('token_cost')}")
        print(f"secret_scan_passed: {summary.get('secret_scan', {}).get('passed')}")
    print(f"isolated_nodes: {sum(1 for nid in nodes if not adj.get(nid))}")
    return 0


def cmd_graph_search(args: argparse.Namespace) -> int:
    root = root_path(args.root)
    graph, _ = load_graph(root, args.graph)
    nodes, adj, _ = graph_indexes(graph)
    matches = find_nodes(nodes, args.query, args.limit)
    if not matches:
        print(f"No matches for: {args.query}")
        return 1
    for score, reason, node in matches:
        print(f"[{score} {reason}] {node_line(node, len(adj.get(str(node['id']), set())))}")
    return 0


def cmd_graph_neighbors(args: argparse.Namespace) -> int:
    root = root_path(args.root)
    graph, _ = load_graph(root, args.graph)
    nodes, adj, links = graph_indexes(graph)
    node = resolve_node(nodes, args.query)
    if not node:
        print(f"No node found for: {args.query}")
        return 1
    nid = str(node["id"])
    print(f"Node: {node_line(node, len(adj.get(nid, set())))}")
    rels = []
    for edge in links:
        src = str(edge.get("source") or "")
        tgt = str(edge.get("target") or "")
        if src == nid or tgt == nid:
            other = tgt if src == nid else src
            if other in nodes:
                rels.append((str(edge.get("relation") or "related"), nodes[other]))
    rels.sort(key=lambda item: (item[0], str(item[1].get("label", "")).lower()))
    for relation, other in rels[: args.limit]:
        print(f"- {relation}: {node_line(other, len(adj.get(str(other['id']), set())))}")
    return 0


def cmd_graph_top(args: argparse.Namespace) -> int:
    root = root_path(args.root)
    graph, _ = load_graph(root, args.graph)
    nodes, adj, _ = graph_indexes(graph)
    rows = sorted(((len(adj.get(nid, set())), node) for nid, node in nodes.items()), key=lambda item: (-item[0], str(item[1].get("label", "")).lower()))
    for degree, node in rows[: args.limit]:
        print(node_line(node, degree))
    return 0


def cmd_graph_communities(args: argparse.Namespace) -> int:
    root = root_path(args.root)
    graph, _ = load_graph(root, args.graph)
    nodes, adj, _ = graph_indexes(graph)
    groups: dict[Any, list[dict[str, Any]]] = defaultdict(list)
    for node in nodes.values():
        groups[node.get("community", "unknown")].append(node)
    ranked = sorted(groups.items(), key=lambda item: (-len(item[1]), str(item[0])))
    for community, members in ranked[: args.limit]:
        type_counts = Counter(str(m.get("file_type") or "unknown") for m in members)
        top_members = sorted(members, key=lambda m: (-len(adj.get(str(m["id"]), set())), str(m.get("label", "")).lower()))[: args.members]
        print(f"community={community} size={len(members)} types={dict(type_counts)}")
        for member in top_members:
            print(f"  - {node_line(member, len(adj.get(str(member['id']), set())))}")
    return 0


def edge_relation(links: list[dict[str, Any]], a: str, b: str) -> str:
    for edge in links:
        src = str(edge.get("source") or "")
        tgt = str(edge.get("target") or "")
        if (src == a and tgt == b) or (src == b and tgt == a):
            return str(edge.get("relation") or "related")
    return "related"


def cmd_graph_path(args: argparse.Namespace) -> int:
    root = root_path(args.root)
    graph, _ = load_graph(root, args.graph)
    nodes, adj, links = graph_indexes(graph)
    start = resolve_node(nodes, args.start)
    goal = resolve_node(nodes, args.goal)
    if not start:
        print(f"No start node found for: {args.start}")
        return 1
    if not goal:
        print(f"No goal node found for: {args.goal}")
        return 1
    start_id = str(start["id"])
    goal_id = str(goal["id"])
    q = deque([(start_id, [start_id])])
    seen = {start_id}
    found: list[str] | None = None
    while q:
        cur, path = q.popleft()
        if cur == goal_id:
            found = path
            break
        if len(path) - 1 >= args.max_depth:
            continue
        for nxt in sorted(adj.get(cur, set())):
            if nxt not in seen:
                seen.add(nxt)
                q.append((nxt, [*path, nxt]))
    if not found:
        print(f"No path within depth {args.max_depth}: {args.start} -> {args.goal}")
        return 1
    for idx, nid in enumerate(found):
        prefix = "START" if idx == 0 else "END" if idx == len(found) - 1 else f" {idx}  "
        print(f"{prefix}: {node_line(nodes[nid], len(adj.get(nid, set())))}")
        if idx < len(found) - 1:
            print(f"      --{edge_relation(links, nid, found[idx + 1])}-->")
    return 0


def cmd_skills_list(args: argparse.Namespace) -> int:
    for name in bundled_skill_names():
        print(name)
    return 0


def cmd_skills_install(args: argparse.Namespace) -> int:
    target = args.target
    dest = root_path(args.dest) if args.dest else default_skill_dest(target)
    names = bundled_skill_names() if args.skills == ["all"] else args.skills
    written, skipped, installed = install_skill_tree(dest, names, args.force)
    print(f"target={target}")
    print(f"dest={dest}")
    print(f"written={written} skipped={skipped}")
    for path in installed:
        print(path)
    return 0


def add_root_graph_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--root", default=".", help="Brain root")
    parser.add_argument("--graph", help="Path to graph.json")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="brain-kit", description="Create and maintain an LLM wiki brain.")
    p.add_argument("--version", action="version", version=f"brain-kit {__version__}")
    sub = p.add_subparsers(dest="command", required=True)

    init = sub.add_parser("init", help="Create a new brain vault")
    init.add_argument("path")
    init.add_argument("--name", default="LLM Brain")
    init.add_argument("--owner", default=os.environ.get("USER", "Owner"))
    init.add_argument("--agent", choices=AGENT_CHOICES, default="all", help="Agent profile for the starter vault")
    init.add_argument("--work", action="store_true", help="Initialize as a work-scoped vault with employer-data guardrails")
    init.add_argument("--force", action="store_true", help="Overwrite existing template files")
    init.set_defaults(func=cmd_init)

    doctor = sub.add_parser("doctor", help="Validate a brain vault")
    doctor.add_argument("path", nargs="?", default=".")
    doctor.set_defaults(func=cmd_doctor)

    lint = sub.add_parser("lint", help="Alias for doctor")
    lint.add_argument("path", nargs="?", default=".")
    lint.set_defaults(func=cmd_doctor)

    index = sub.add_parser("index", help="Generate index.md")
    index.add_argument("path", nargs="?", default=".")
    index.add_argument("--write", action="store_true")
    index.set_defaults(func=cmd_index)

    agent = sub.add_parser("agent", help="Validate agent-facing Brain contracts")
    agent_sub = agent.add_subparsers(dest="agent_command", required=True)
    agent_doctor = agent_sub.add_parser("doctor", help="Validate Codex/Claude/Hermes-ready vault files")
    agent_doctor.add_argument("--root", default=".", help="Brain root")
    agent_doctor.set_defaults(func=cmd_agent_doctor)

    privacy = sub.add_parser("privacy", help="Privacy and publish-safety checks")
    privacy_sub = privacy.add_subparsers(dest="privacy_command", required=True)
    privacy_audit = privacy_sub.add_parser("audit", help="Scan for secret-looking content and sensitive local-only paths")
    privacy_audit.add_argument("--root", default=".", help="Brain root")
    privacy_audit.set_defaults(func=cmd_privacy_audit)

    raw = sub.add_parser("raw", help="Raw source manifest commands")
    raw_sub = raw.add_subparsers(dest="raw_command", required=True)
    raw_add = raw_sub.add_parser("add", help="Register a raw source")
    raw_add.add_argument("source")
    raw_add.add_argument("--root", default=".")
    raw_add.add_argument("--id")
    raw_add.add_argument("--kind", default="file", choices=["web", "pdf", "repo", "chat", "file", "media", "other"])
    raw_add.add_argument("--privacy-tier", default="private", choices=PRIVACY_TIERS)
    raw_add.add_argument("--url", default="")
    raw_add.add_argument("--notes", default="")
    raw_add.add_argument("--no-copy", action="store_true")
    raw_add.set_defaults(func=cmd_raw_add)

    fold = sub.add_parser("fold", help="Create a monthly log fold")
    fold.add_argument("path", nargs="?", default=".")
    fold.add_argument("--month", help="YYYY-MM month; defaults to current UTC month")
    fold.add_argument("--write", action="store_true")
    fold.set_defaults(func=cmd_fold)

    graphify = sub.add_parser("graphify", help="Build Graphify-style generated artifacts")
    graphify.add_argument("path", nargs="?", default=".")
    graphify.add_argument("--promote", action="store_true", help="Write to graphify-out/ instead of stage root")
    graphify.add_argument("--stage-root", default="/tmp/brain-kit-graphify-stage")
    graphify.add_argument("--max-file-bytes", type=int, default=300_000)
    graphify.set_defaults(func=cmd_graphify)

    graph = sub.add_parser("graph", help="Build/query generated graph artifacts")
    graph_sub = graph.add_subparsers(dest="graph_command", required=True)

    graph_build = graph_sub.add_parser("build", help="Build graph artifacts")
    graph_build.add_argument("path", nargs="?", default=".")
    graph_build.add_argument("--promote", action="store_true")
    graph_build.add_argument("--stage-root", default="/tmp/brain-kit-graphify-stage")
    graph_build.add_argument("--max-file-bytes", type=int, default=300_000)
    graph_build.set_defaults(func=cmd_graphify)

    info = graph_sub.add_parser("info", help="Show graph metadata")
    add_root_graph_args(info)
    info.set_defaults(func=cmd_graph_info)

    search = graph_sub.add_parser("search", help="Search graph nodes")
    search.add_argument("query")
    search.add_argument("--limit", type=int, default=10)
    add_root_graph_args(search)
    search.set_defaults(func=cmd_graph_search)

    neighbors = graph_sub.add_parser("neighbors", help="Show node neighbors")
    neighbors.add_argument("query")
    neighbors.add_argument("--limit", type=int, default=20)
    add_root_graph_args(neighbors)
    neighbors.set_defaults(func=cmd_graph_neighbors)

    top = graph_sub.add_parser("top", help="Show highest-degree nodes")
    top.add_argument("--limit", type=int, default=20)
    add_root_graph_args(top)
    top.set_defaults(func=cmd_graph_top)

    communities = graph_sub.add_parser("communities", help="Summarize communities")
    communities.add_argument("--limit", type=int, default=20)
    communities.add_argument("--members", type=int, default=5)
    add_root_graph_args(communities)
    communities.set_defaults(func=cmd_graph_communities)

    path = graph_sub.add_parser("path", help="Find shortest path between two node queries")
    path.add_argument("start")
    path.add_argument("goal")
    path.add_argument("--max-depth", type=int, default=6)
    add_root_graph_args(path)
    path.set_defaults(func=cmd_graph_path)

    skills = sub.add_parser("skills", help="List or install bundled Brain agent skills")
    skills_sub = skills.add_subparsers(dest="skills_command", required=True)

    skills_list = skills_sub.add_parser("list", help="List bundled skills")
    skills_list.set_defaults(func=cmd_skills_list)

    skills_install = skills_sub.add_parser("install", help="Install bundled skills into Claude Code or Codex")
    skills_install.add_argument("--target", choices=["claude", "codex"], default="claude")
    skills_install.add_argument("--dest", help="Override destination skills directory")
    skills_install.add_argument("--force", action="store_true", help="Overwrite existing skill files")
    skills_install.add_argument("skills", nargs="*", default=["all"], help="Skill names to install, or `all`")
    skills_install.set_defaults(func=cmd_skills_install)

    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
