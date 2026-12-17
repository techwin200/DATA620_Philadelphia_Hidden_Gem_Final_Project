# Finding Philadelphia's Hidden Gems

DATA 620 Web Analytics, Final Project. Kerwin Charles, December 2026.

Text and network analysis of Yelp restaurant reviews to find Philadelphia restaurants that the people who visit them love, but that few people know about.

## Files

| File | What it is |
|---|---|
| `Hidden_Gems_Philadelphia.ipynb` | The project notebook, with all code and outputs |
| `Hidden_Gems_Philadelphia.pdf` | The notebook exported as a PDF report |
| `yelp_filter.py` | Filters the raw Yelp files down to Philadelphia restaurants (run by the notebook) |
| `requirements.txt` | Python packages |
| `DATA620_Final_Project_Proposal_Charles.pdf` | The project proposal |

## Data

The project uses the [Yelp Open Dataset](https://www.yelp.com/dataset) (academic dataset, January 2022 release). Yelp's terms allow academic, non-commercial use but **not redistribution**, so the data is not in this repository (`yelp_dataset/` and `data_cache/` are in `.gitignore`).

To reproduce the project:

1. Download the dataset from Yelp and unzip it into a folder named `yelp_dataset/` next to the notebook. It should contain `yelp_academic_dataset_business.json`, `..._review.json`, `..._user.json` and the others.
2. Install the packages: `pip install -r requirements.txt`
3. Run the notebook from top to bottom (about 6 minutes on a laptop, plus a few minutes the first time). The first run calls `yelp_filter.py`, which writes the Philadelphia subset to `data_cache/`. Later runs reuse it.

## What the notebook does

1. **What "hidden gem" means to reviewers:** a phrase search shows the label goes mostly to restaurants that already have many reviews.
2. **Do stars match the words?** A TF-IDF ridge regression predicts each review's stars from its text, scored with 5-fold cross-fitting (before 2018) and out of time (2018–2019). Disagreements are measured for reviews, reviewers and restaurants.
3. **Gem score:** quality (reviewer-adjusted "fair" stars plus the text score) against visibility (review count plus network reach), from reviews before 2018 only.
4. **Networks:** the reviewer–restaurant two-mode network and its restaurant projection (PageRank, Louvain communities), and the reviewers' friend network.
5. **What gem reviews say:** weighted log-odds of words (Monroe et al., 2008) and LDA topics, with UMass coherence to choose the number of topics.
6. **Validation:** the scores are tested on 2018–2019 reviews that no score saw, against baselines (raw stars, shrunk stars).

## Note on sharing

Yelp's terms say that public presentation or publication of results from the dataset needs Yelp's review first; disclosures for academic work are allowed. The notebook output names individual restaurants, so check before posting it publicly.
