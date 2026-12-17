# Rangkai

**Shared priorities from youth policy ideas written in Indonesia's local languages.**

Young Indonesians write policy ideas for [BASAibu](https://basaibu.org) Wikithons in Banjarese, Buginese,
Makassarese, Sasak and Balinese. Rangkai reads each entry in its original language, tags what it asks for
and who should act, groups entries into shared priorities (weighted by how many people raised them and by
community votes), and links every number back to the original entries.

This is an independent prototype built in a day. It is not made by or with BASAibu.
It runs on public Wayback Machine snapshots of the BASAsulsel and BASAkalimantan wikis, so it shows past
Wikithons, not live data.

## Pipeline

```
pipeline/fetch.py       download archived Wikithon pages (slow, polite: ~1 request / 5 s)
pipeline/parse.py       pull out original text, Indonesian + English translations, age, affiliation, votes
pipeline/tag.py         per entry: theme, summary (EN + ID), concrete asks, who should act, specificity, translation check
pipeline/synthesize.py  per Wikithon: group entries into shared priorities and score them
pipeline/build.py       write site/data.json for the static page in site/
```

```bash
export GEMINI_API_KEY=...            # default model: gemini-2.5-flash
# or run on your own open model through any OpenAI-compatible server (Ollama, llama.cpp, vLLM):
export LLM_BASE_URL=http://localhost:11434/v1 LLM_MODEL=gemma3:12b
python3 pipeline/parse.py WORKDIR && python3 pipeline/tag.py WORKDIR && \
python3 pipeline/synthesize.py WORKDIR && python3 pipeline/build.py WORKDIR site/data.json
```

Scoring: `0.6 × share of entries + 0.4 × share of votes` within a Wikithon.

## Limits

- AI tags can be wrong, most of all for Bugis, Makassar, Banjar and Sasak. Every priority links to the
  original entries so people can check.
- The prototype uses a hosted model. The goal is a small open model, fine-tuned on community-checked
  tags and hosted by the community itself.
- Comments on entries load by JavaScript and are not in the archive, so only votes are used.

## Where this is going

A MediaWiki extension, designed with BASAibu's young writers and juries, running on BASAibu's own server.

## Credits

Entries belong to their writers on the BASAibu wikis, and each one links back to its source page.
Code: MIT licence.
