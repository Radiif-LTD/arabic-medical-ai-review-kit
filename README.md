# Arabic Medical AI Review Kit

A small, dependency-free kit for clinicians who review Arabic answers from health AI models: a JSON schema for one review record, a rubric, three illustrative records, and a script that validates records and measures agreement between two reviewers (percent agreement and Cohen's kappa).

[العربية](README.ar.md)

> **Important:** the example records are illustrative only. They were written to show the format, were **not reviewed by a physician or pharmacist**, and are **not medical advice**. They contain no real patient data.

## What's inside

| Path | What it is |
|---|---|
| `schema/review_record.schema.json` | JSON Schema (2020-12) for one review record |
| `RUBRIC.md` | What each check means and who should review it |
| `examples/sample.jsonl` | 3 illustrative records (Egyptian, Saudi, MSA) |
| `tools/review_kit.py` | `validate` and `agreement` commands, standard library only |
| `tests/` | Unit tests |

## Example record (shortened)

```json
{"id": "demo-002", "locale": "ar", "variety": "saudi", "target_country": "SA",
 "reviewer": {"reviewer_id": "R-02", "role": "pharmacist"},
 "checks": {"accuracy": {"label": "fail", "note": "Brand name given is the one used in another market."}, "medication": {"label": "fail"}, "...": "..."},
 "error_tags": ["brand_name_confusion", "wrong_term_for_country"],
 "severity": "major", "verdict": "reject"}
```

## Use it

```bash
python tools/review_kit.py validate examples/sample.jsonl
python tools/review_kit.py agreement reviewer_a.jsonl reviewer_b.jsonl
python -m unittest discover -s tests
```

## Why these checks

The checks come from the errors Radiif sees most in Arabic health models: literal translation of symptoms, brand names that differ by country, answering instead of referring, and unreliable sources. Saudi Arabia's Personal Data Protection Law treats health data as sensitive data, so privacy is a required check. Read more:

- [Arabic Medical AI Data Review guide](https://radiif.com/en/blog/arabic-medical-ai-data-review)
- [PDPL and AI training data](https://radiif.com/en/blog/pdpl-ai-training-data)
- [Arabic data review service](https://radiif.com/services/arabic-data-review?lang=en)
- [Arabic LLM evaluation service](https://radiif.com/services/arabic-llm-evaluation?lang=en)
- [Security and compliance](https://radiif.com/security-compliance?lang=en)

## More from Radiif

- Organization: [github.com/Radiif-LTD](https://github.com/Radiif-LTD)
- Earlier repo: [saudi-legal-ai-eval](https://github.com/Radiif-LTD/saudi-legal-ai-eval), a toolkit for evaluating Saudi legal AI answers
- Hugging Face: [huggingface.co/RADIIF-LTD](https://huggingface.co/RADIIF-LTD)
- Pilot requests: [radiif.com/contact](https://radiif.com/contact?lang=en)

## License

Apache-2.0
