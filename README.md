# Dravya

**An invoice is easy to forge. A tonne of raw material is not.**

Dravya tells a lender whether a factory could physically have made the goods on its export invoices. It takes the plant's material purchases, stock and sales, applies the chemistry of its process, and works out the most it could have produced.

Built for the GIFT IFIH Young Builders' Program 2.0.

- **Live demo:** https://jashpasad.github.io/dravya/
- **Pitch deck:** [Dravya-Pitch-Deck.pdf](Dravya-Pitch-Deck.pdf)
- **Full proposal and sources:** [Dravya-Project-Proposal.pdf](Dravya-Project-Proposal.pdf)

## How it works

1. **Read.** Code checks signed e-invoices and reads clear scans. Doubtful numbers go to a person.
2. **Match.** A recipe finder links bill names to 23 draft recipes, each checked atom by atom.
3. **Solve.** A linear program finds the most valuable sales the plant could have supported.
4. **Ask.** A letter names the missing material, tonnes and month. Then the check runs again.

No AI touches the verdict. "Physically impossible" is said only after the exporter confirms that nothing is missing.

## What testing shows

| Test | Result |
|---|---|
| Five simulation runs, 15,000 honest synthetic exporters | None called impossible |
| Invoiced volume inflated by 20% (synthetic) | 89% caught, against 26% for a model without fraud labels |
| Six periods of a listed drug maker's published accounts | Version 1 wrongly rejected three. The current version asks or supports |
| Genuine e-invoices signed by the government's test system | 7 of 7 passed. Altered copies failed |
| 1,000 synthetic paper bills | 856 accepted, all exact. 144 sent to a person |

## What it cannot do yet

- It is weak below about 10% volume inflation and cannot see inflated prices.
- A colluding supplier of finished goods can get past it.
- A model trained on fraud labels matches or beats it in most of our fraud tests.
- No live bill from a business has been tested, and no engineer has approved the recipes.
- No lender or audit firm has committed to using it.

## Run it

Python 3.12 or later. Install [Tesseract](https://tesseract-ocr.github.io/) for the scan reader, then:

```bash
pip install -r requirements.txt
cd code/prototype
python run_folder.py demo_folder
```

That reads a sample folder of signed bills and one photographed bill, then prints a verdict and a request letter. Every company in it is invented.

| Folder | Contents |
|---|---|
| `code/prototype` | Bill readers, recipe library, solver, request writer and their tests |
| `code/simulation` | Simulation, the published-accounts check and saved results |
| `code/first-version` | The first engine, kept for comparison |

To repeat the simulation, run `python sim2.py 1` to `python sim2.py 5` in `code/simulation`, then `python agg.py`.

To repeat the signed-bill check, clone [india-compliance](https://github.com/resilient-tech/india-compliance) and [gst-e-invoicing](https://github.com/Mittal-Analytics/gst-e-invoicing) into one folder, then run `python genuine.py THAT_FOLDER`.

Published tonnages come from Granules India's annual reports. Nothing here suggests any wrongdoing by the company.
