# Rangkai

**Shared priorities from youth policy ideas written in Indonesia's local languages.**

Young Indonesians write policy ideas for [BASAibu](https://basaibu.org) Wikithons in Banjarese, Buginese,
Makassarese, Sasak and Balinese. Rangkai reads each entry in its original language, tags what it asks for
and who should act, groups entries into shared priorities (weighted by how many people raised them and by
community votes), and links every number back to the original entries.

This is an independent prototype built in a day. It is not made by or with BASAibu.
It runs on entries read from the wikis' public MediaWiki API on 18 December 2026 (the newest 800 entries per wiki),
using `pipeline/console_snippet_fast.js` in a normal browser tab.

## Pipeline

```
pipeline/console_snippet_fast.js  export Wikithon pages (wikitext) from a wiki's public API, 50 per request
pipeline/parse_wt.py    pull out original text, Indonesian + English translations, affiliation, Wikithon question
pipeline/fetch.py, parse.py   older path: Wayback Machine snapshots
pipeline/tag.py         per entry: theme, summary (EN + ID), concrete asks, who should act, specificity, translation check
pipeline/relevance.py   does the entry actually answer its Wikithon's question?
pipeline/synthesize.py  per Wikithon: group on-topic entries into shared priorities
pipeline/assign.py      second pass: place entries the grouping call missed
pipeline/build.py       write site/data.json for the static page in site/
```

```bash
export GEMINI_API_KEY=...            # default model: gemini-2.5-flash
# or run on your own open model through any OpenAI-compatible server (Ollama, llama.cpp, vLLM):
export LLM_BASE_URL=http://localhost:11434/v1 LLM_MODEL=gemma3:12b
python3 pipeline/parse_wt.py WORKDIR wikithon_fast_*.json && python3 pipeline/tag.py WORKDIR && \
python3 pipeline/relevance.py WORKDIR && python3 pipeline/synthesize.py WORKDIR && python3 pipeline/assign.py WORKDIR && \
python3 pipeline/build.py WORKDIR site/data.json
```

Ranking: share of on-topic entries in the Wikithon. With live votes: `0.6 × share of entries + 0.4 × share of votes`.

## Limits

- AI tags can be wrong, most of all for Bugis, Makassar, Banjar and Sasak. Every priority links to the
  original entries so people can check.
- The prototype uses a hosted model. The goal is a small open model, fine-tuned on community-checked
  tags and hosted by the community itself.
- Votes and comments are not in the wikitext export, so they're not used yet.

## Where this is going

A MediaWiki extension, designed with BASAibu's young writers and juries, running on BASAibu's own server.

## Credits

Entries belong to their writers on the BASAibu wikis, and each one links back to its source page.
Code: MIT licence.
