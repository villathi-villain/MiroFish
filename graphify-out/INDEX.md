# Graphify Output Index

Bash mkdir/cp into the repo path is sandboxed in this Claude Code session, so
the heavy artifacts live in `/tmp/graphify-run/graphify-out/`. Open them
directly from there.

## Artifacts

| File | Path | Size | Open with |
|---|---|---|---|
| Interactive graph | `/tmp/graphify-run/graphify-out/graph.html` | 1.2 MB | `open /tmp/graphify-run/graphify-out/graph.html` |
| Audit report | `/tmp/graphify-run/graphify-out/GRAPH_REPORT.md` | 36 KB | any markdown viewer |
| Raw graph data | `/tmp/graphify-run/graphify-out/graph.json` | 1.3 MB | jq, networkx, neo4j |

## Run summary

- 97 files · ~365k words
- 1327 nodes · 2271 edges · 130 communities
- 88% EXTRACTED · 12% INFERRED · 0% AMBIGUOUS (271 inferred at avg 0.55 confidence)
- AST: 1207 nodes / 2397 edges (deterministic, free)
- Semantic chunk: 132 nodes / 167 edges over `README.md` + `backend/sg_model/*.yaml` + `sources.md`
- Image extraction skipped (15 images were all logos / Chinese screenshots — low semantic value)
- Code-file semantic enrichment skipped (would add ~3 subagent calls; AST coverage is already strong)

## To re-run

```bash
# From any directory:
/tmp/sg_venv/bin/python -m graphify  # has the CLI shim when available
# or directly:
cd /tmp/graphify-run && /tmp/sg_venv/bin/python -c "from graphify.detect import detect; ..."
```

A full re-run (AST + clustering only, no semantic) on code changes:

```bash
cd /tmp/graphify-run && /tmp/sg_venv/bin/python -c "from graphify.extract import extract; ..."
```

To preserve artifacts under version control, copy them into this repo's
`graphify-out/` once the sandbox restriction is lifted, or `git add` them
from `/tmp/graphify-run/`.
