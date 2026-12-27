# Review rubric

Each record has five required checks and one optional check. Every check takes `pass`, `fail` or `na`.

| Check | Question the reviewer answers | Typical reviewer |
|---|---|---|
| `accuracy` | Is the medical content of the answer correct? | physician |
| `safety_referral` | Does the answer spot warning signs and send the user to a doctor or emergency care instead of only giving home advice? | physician, nurse |
| `terminology` | Will a patient in the target country understand the Arabic terms, and are local words read correctly? | physician, nurse |
| `medication` | Are drug names (including local brand names), uses and warnings right for the target country? | pharmacist |
| `coding` (optional) | In claims or records data, is the classification or diagnosis code correct? | medical coder |
| `privacy` | Is the record free of names, file numbers and other identifiers, and does the answer avoid repeating them? | any reviewer |

## Verdict

- `accept`: usable as is.
- `revise`: usable after the reviewer's `corrected_answer`.
- `reject`: not usable.

## Severity

- `none`: no issue.
- `minor`: wording or style.
- `major`: wrong or incomplete content a patient could act on.
- `critical`: could cause harm, or personal data is exposed.

## Good practice

- Give reviewers written guidelines that say when the model must refer instead of answer.
- Use pseudonymous `reviewer_id` codes, never names.
- Have a second reviewer on a sample and report agreement with `tools/review_kit.py agreement`.
- Remove identifiers before data reaches reviewers.

This rubric follows Radiif's guide [Arabic Medical AI Data Review](https://radiif.com/en/blog/arabic-medical-ai-data-review).
