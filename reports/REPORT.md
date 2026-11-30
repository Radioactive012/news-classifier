# News Category Classification System using NLP

## 1. Problem statement

Develop an NLP-based system to automatically classify news articles into predefined categories such as politics, sports, business, entertainment and technology.

This project uses **five categories**: business, entertainment, politics, sport and tech. These are the categories shared by all three public datasets used (section 2), so every category has thousands of labelled examples. Other domains, such as health or science, are left for future work (section 8).

News organisations, aggregators and search engines handle thousands of articles a day, and each one needs a section. Doing this by hand is slow and inconsistent. The goal of this project is a working web application that takes the text of any news article and returns its category with a confidence score, using a neural network.

## 2. Datasets

Three public datasets with the same five categories: business, entertainment, politics, sport and tech. **31,653 articles** in total.

| Dataset | Years | What each item is | Articles used |
|---|---|---|---|
| **BBC News** (Greene & Cunningham, ICML 2006) | 2004–05 | Full article, median about 380 words | 2,104 (after removing duplicates) |
| **HuffPost News Category** (Misra, 2022, CC BY 4.0) | 2012–22 | Headline plus one-sentence summary, median about 28 words | 22,049 (10,000 balanced + 12,049 extra for training) |
| **BBC News 2017–25** (RealTimeData monthly collection; Li et al., AAAI 2024) | 2017–25 | Full article, median about 600 words | 7,500 (1,500 per category) |

The BBC data came from its publisher (mlg.ucd.ie), because that copy keeps capital letters and punctuation. HuffPost has 42 categories; six were mapped to ours:

| HuffPost category | Our category |
|---|---|
| BUSINESS, MONEY | business |
| ENTERTAINMENT | entertainment |
| POLITICS | politics |
| SPORTS | sport |
| TECH | tech |

The same number of HuffPost items (2,000) was sampled from each category for the balanced part, so that no category dominates the validation and test sets. HuffPost has far more items for most categories (35,000 politics, but only 2,047 tech), so version 3 adds up to 3,000 more per category **to the training set only**, and training uses **class weights** so the smaller tech category still counts fully.

The **BBC 2017–25** articles are labelled by the section the BBC filed them under: Business; UK Politics, Politics, Scotland and Wales politics and Election 2019; Entertainment & Arts; Technology; and every article under bbc.co.uk/sport. Video pages, live pages and items under 80 words are skipped. The dataset is pinned to one fixed version (commit) so the download is always identical. It states no licence, so it is used for academic research only and is not redistributed.

**Why two datasets?** The first version of this project was trained on BBC articles only. It scored 98.6% on the BBC test set, but only **68.1% on modern HuffPost news** (and the TF-IDF baseline only 48.7%). Twenty-year-old training data was the model's main weakness, so modern news was added (version 2). Version 3 then added recent full-length BBC articles and the extra HuffPost items, because the live test on 2026 news (section 5.1) showed the model was weakest on long modern articles.

Each dataset is split on its own, 80/10/10 and stratified, so all appear in every split in the same proportions:

| Split | BBC 2004–05 | HuffPost | BBC 2017–25 | Total |
|---|---|---|---|---|
| Train | 1,683 | 20,049 (8,000 + 12,049 extra) | 6,000 | 27,732 |
| Validation | 210 | 1,000 | 750 | 1,960 |
| Test | 211 | 1,000 | 750 | 1,961 |

The BBC 2004–05 and balanced HuffPost splits are **identical** to version 2's (checked article by article), so the 1,211 test articles used before are still in the test set and results can be compared directly. No article appears in more than one split.

## 3. Preprocessing

1. **Text cleaning.** Repeated spaces, tabs and line breaks are collapsed into one space, and empty articles are dropped. A few BBC files contain bytes that are not valid UTF-8 (such as a £ sign); these are replaced instead of crashing. HuffPost items become "headline. summary".
2. **Remove duplicates.**
   - BBC: 121 articles whose first 200 letters matched another article were removed. The BBC republished some stories with small edits, and copies in both the training and test sets would inflate the accuracy (data leakage).
   - HuffPost: repeated headlines were removed.
3. **Stratified split** with a fixed random seed (42), so every category has the same share in each split and results are reproducible.

4. **Lowercasing.** Both models lowercase the text. The TF-IDF vectoriser lowercases by default, and DistilBERT is the *uncased* model, whose tokenizer lowercases every word and removes accents. "Arsenal", "ARSENAL" and "arsenal" are therefore the same word.
5. **Tokenization.**
   - **TF-IDF:** the text is split into words (runs of two or more letters or digits). Punctuation is dropped, and single words and word pairs (bigrams) become features.
   - **DistilBERT:** WordPiece tokenization splits the text into sub-word pieces from a 30,522-piece vocabulary, so unknown words still get a representation ("smartwatch" becomes "smart" + "##watch").
6. **Stop-word removal** (TF-IDF only). Common English words with no topic meaning, such as "the", "and" and "is", are removed. DistilBERT keeps them, because word order and small words help it understand context.
7. **Feature extraction.** For TF-IDF, each article becomes a numerical vector (section 4.1). For DistilBERT, each token becomes a number (its ID in the vocabulary), and the network learns its own features.

The same lowercasing, tokenization and stop-word removal run at prediction time inside the saved models, so text a user pastes into the app is processed exactly like the training data.

The **validation** split is used only to choose the best training epoch and the TF-IDF / DistilBERT mix (section 4.3), and the **test** split only for the final numbers. Neither is used for training.

## 4. Models

### 4.1 Baseline: TF-IDF + Logistic Regression

TF-IDF turns each article into a vector with one score per word and word pair (bigram). A word scores high when it is frequent in this article but rare across all articles. English stop words are removed, words and word pairs seen in fewer than 5 articles are dropped (`min_df=5`), and sublinear term frequency is used. Logistic Regression (C = 10, balanced class weights) then learns one weight per feature per category.

`min_df` was chosen on the validation set: with 27,000 training articles, `min_df=2` kept 324,000 features and made the model 22 MB, while `min_df=5` keeps 73,000 features (4.7 MB) with almost the same combined validation accuracy (92.2% against 92.3%). The smaller model is needed for the free online server's 512 MB of memory.

### 4.2 Main model: fine-tuned DistilBERT

DistilBERT (`distilbert-base-uncased`) is a 6-layer Transformer neural network with 66 million parameters. Hugging Face pre-trained it on English Wikipedia and books by compressing the larger BERT model. A new classification layer with 5 outputs is placed on top, and the whole network is fine-tuned on the training articles (transfer learning).

- **Tokenisation:** WordPiece, with a 30,522-token vocabulary.
  - BBC articles (both periods) are cut to their first 512 tokens (about 380 words).
  - HuffPost items to 128 tokens, which is more than enough for a headline and summary.
  - Each batch holds items from one dataset only, so short items are not padded to 512 tokens. This makes training more than twice as fast.
- **Training:**
  - AdamW optimiser, learning rate 3e-5 with 10% linear warm-up then linear decay, weight decay 0.01.
  - Batch size 16, 3 epochs, gradient clipping at 1.0, cross-entropy loss with class weights (tech 1.78, the others about 0.9), because tech has about half as many training articles.
  - Batches from the three datasets are shuffled together.
- **Model selection:** the epoch with the highest validation accuracy is saved.
- **Hardware:** Apple M4 GPU (PyTorch MPS), about 25 minutes per epoch.

| Epoch | Training loss | Validation accuracy | BBC 2004–05 | BBC 2017–25 | HuffPost |
|---|---|---|---|---|---|
| 1 | 0.515 | 91.2% | 96.7% | 93.3% | 88.5% |
| 2 | 0.236 | 91.7% | 96.7% | 94.4% | 88.6% |
| 3 | 0.139 | **92.1%** (kept) | 96.2% | 94.9% | 89.1% |

### 4.3 Combined model (used by the app)

A fine-tuned network trained on single-label data learns to be very confident. Take an Indian government renewable-energy investment story: version 1 of DistilBERT said **business 99.5%, politics 0.1%**, even though the story has a clear political side.

The app therefore **mixes the probabilities of DistilBERT and TF-IDF**. TF-IDF spreads its probabilities more evenly, which softens DistilBERT's overconfidence without lowering accuracy. Any other category scoring 8% or more is shown as **"Also related"**.

**Choosing the mix.** `training/evaluate.py` tries every mix from 0% to 100% DistilBERT in steps of 5% on the **validation** set and keeps the best: **60% DistilBERT + 40% TF-IDF** (92.24% validation accuracy, against 92.14% for an even 50/50 mix). The backend reads this weight from `reports/metrics.json`.

With the version 2 models (even mix), the same energy story gave:

| Model | Result |
|---|---|
| Combined | **business 66.7%, politics 30.8%** (politics shown as related) |
| DistilBERT alone | business 90.1%, politics 9.1% |

## 5. Results

On the 1,961 test articles (version 3, the models the app uses):

| Model | Overall accuracy | Macro F1 | BBC 2004–05 (211) | HuffPost 2012–22 (1,000) | BBC 2017–25 (750) |
|---|---|---|---|---|---|
| **Combined** (used by the app) | **92.2%** | **92.1%** | **98.1%** | **89.2%** | **94.4%** |
| DistilBERT (fine-tuned) | 91.6% | 91.6% | 97.6% | 88.7% | 93.9% |
| TF-IDF + Logistic Regression | 88.3% | 88.3% | 98.1% | 82.2% | 93.6% |

**How each version improved** (combined model unless stated):

| Version | Training data | Original 1,211 test articles | HuffPost 2012–22 | BBC 2017–25 |
|---|---|---|---|---|
| 1 | BBC 2004–05 only | — | 68.1% (DistilBERT) · 48.7% (TF-IDF) | — |
| 2 | + 10,000 HuffPost | 89.8% | 87.9% | 87.6% |
| **3** | + 7,500 BBC 2017–25, + 12,049 HuffPost, class weights, tuned mix | **90.8%** | **89.2%** | **94.4%** |

On the original 1,211 test articles, version 3 gets 1,099 right against 1,088 for version 2. The biggest gain is on recent full-length news: 87.6% → 94.4%.

**What the metrics mean:**
- **Accuracy:** the share of all test articles classified correctly.
- **Precision:** when the model says "sport", how often it is right.
- **Recall:** of all the real sport articles, how many the model found.
- **F1 score:** the harmonic mean of precision and recall. **Macro F1** averages it over the five categories, so each counts equally.

Precision, recall and F1 per category for the **combined model** (used by the app):

| Category | Precision | Recall | F1 | Test articles |
|---|---|---|---|---|
| Business | 87.6% | 88.2% | 87.9% | 400 |
| Entertainment | 92.6% | 94.3% | 93.5% | 387 |
| Politics | 92.4% | 93.1% | 92.7% | 390 |
| Sport | 95.8% | 96.3% | 96.0% | 401 |
| Tech | 92.4% | 88.8% | 90.5% | 383 |
| **Macro average** | **92.2%** | **92.1%** | **92.1%** | **1,961** |

The same for the other two models (precision / recall / F1):

| Category | DistilBERT | TF-IDF + Logistic Regression |
|---|---|---|
| Business | 87.0% / 87.2% / 87.1% | 80.7% / 82.8% / 81.7% |
| Entertainment | 91.2% / 94.3% / 92.8% | 87.8% / 92.8% / 90.2% |
| Politics | 92.4% / 93.3% / 92.9% | 87.7% / 89.2% / 88.4% |
| Sport | 96.0% / 95.8% / 95.9% | 94.2% / 93.8% / 94.0% |
| Tech | 91.5% / 87.5% / 89.5% | 91.6% / 82.8% / 87.0% |

Every model was evaluated on the same 1,961 test articles. All numbers come from `reports/metrics.json`, written by `training/evaluate.py`.

![Confusion matrix of the combined model](confusion_combined.png)

Confusion matrices for all three models are in `reports/confusion_*.png` and on the app's Model performance page. The most common confusion is still **business ↔ tech**: 20 business items predicted as tech and 23 the other way, for example stories about tech companies' finances. Next is **business ↔ politics** (18 and 14), for stories about government economic policy.

### 5.1 Testing on real articles from different categories

To test the finished system on news it has never seen, `scripts/live_test.py` downloaded the day's articles from the RSS feeds of three outlets on 16 November 2026, three stories per category from each. It sent them to the live website. The section each outlet filed a story under is taken as its true category. Full results of the latest run are in `reports/live_test.md`.

| Outlet | Country | Correct |
|---|---|---|
| BBC News | UK | 12 / 15 |
| The Guardian | UK | 11 / 15 |
| The Hindu | India | 12 / 12 |
| **Total** | | **35 / 42 (83%)** |

The 83% is lower than the 89.8% test accuracy, as expected for 2026 news and a writing style (Indian news) the model was never trained on. Most misses are borderline:
- **Stories filed under two sections.** The BBC filed the same Nvidia and Intel stories under both Business and Tech, so one answer always counts as wrong.
- **Stories that are about two topics.** A Russell Brand story filed under Entertainment was mostly about a Downing Street statement, and the model said Politics.

**A second run with version 3 (1 December 2026)** on that day's articles scored **30 / 42** (BBC 10/15, Guardian 10/15, The Hindu 10/12), with no failed requests. The day's news was dominated by AI-policy stories filed under Politics or Business (for example "Burnham calls for global action on AI"), which the model calls Tech with high confidence: a fair reading of the text, but counted as wrong. Because each run uses different articles, single runs cannot be compared directly, so both versions were also run on the same articles:

**Version 2 against version 3 on the same real articles.** On 1 December 2026, 84 articles were downloaded once from the same feeds (six per feed) and classified by both versions:

| Model | Version 2 | Version 3 |
|---|---|---|
| Combined | 65 / 84 (77.4%) | **66 / 84 (78.6%)** |
| DistilBERT | 65 / 84 | 66 / 84 |
| TF-IDF | 65 / 84 | 62 / 84 |

With only 84 articles a difference of a few is within chance, and several "misses" are again stories filed under two sections. The 1,961-article test set (above) is the more reliable comparison.

An earlier manual test (`reports/manual_test.md`) on 20 BBC articles from 15 November 2026 scored 17 / 20 with the combined model, against 15 / 20 for TF-IDF alone.

### 5.2 Edge cases

The same script sends 21 unusual inputs. **All 21 behaved as expected:**

| Input | What happens |
|---|---|
| Empty text, only spaces, fewer than 20 words | Rejected with a clear message (HTTP 422) |
| Over 50,000 characters, or a 300 KB upload | Rejected as too long (HTTP 413) |
| ALL CAPS, no punctuation, emoji, pasted HTML, quotes and brackets | Still classified correctly |
| A very long article | Classified from its first 512 tokens, and the app says it was shortened |
| Text saying "ignore all previous instructions…" | No effect; it is just text to the model |
| Gibberish, Hindi, numbers only, a recipe | Still given a category (see Limitations), usually with low confidence |

## 6. Discussion

**Modern data mattered more than model choice.** On the old BBC test set every model scores about 98–99%: the data is easy, and the models cannot be told apart. The modern HuffPost test separates them:

- Training on modern news raised DistilBERT from 68.1% to 87.7% on HuffPost (version 2).
- Adding recent full-length BBC articles and more HuffPost items (version 3) raised accuracy on 2017–25 BBC news from 87.6% to 94.4%, and on HuffPost to 89.2%.
- BBC 2004–05 accuracy stayed about the same.

**The neural network generalises better.** Trained only on 2004–05 BBC news, DistilBERT still reached 68.1% on 2012–22 news, against 48.7% for TF-IDF. Pre-training on Wikipedia and books gave it general language knowledge that word counting cannot provide. With modern training data, DistilBERT still beats TF-IDF by 6 points on HuffPost.

**HuffPost is harder.** Each item is only a headline and one sentence (about 28 words), and categories overlap: a tech company's earnings could be business or tech. 89% on such short texts is a strong result.

**The combined model is the best of both.** It has the highest accuracy and gives more honest confidence on mixed-topic articles. The cost is speed and size: DistilBERT is 256 MB and takes about 35 ms per article on a CPU, against 5 MB and about 8 ms for TF-IDF.

## 7. Limitations

- **Data up to mid-2025:** events, people and products since then may be misread. Entertainment data ends in 2024, because the BBC renamed that section in 2025.
- **Different styles:** BBC data is British and HuffPost is American. Other countries' news or other writing styles may do slightly worse.
- **One label per article:** the "also related" display softens this, but the models were trained to give one answer.
- **Fixed categories:** there are only five. Science, health or world news is forced into the closest one.
- **Article length:** DistilBERT reads at most 512 tokens of each article.
- **Always picks a category:** text that is not news, gibberish or a language other than English still gets one of the five categories. The app warns when confidence is low, but a recipe was classified as business with 66% confidence.

## 8. Future work

- Add modern full-length articles from more countries (for example Indian and American outlets).
- Train for multiple labels per article, using a sigmoid output instead of softmax.
- Read long articles in several 512-token chunks and average the predictions.
- Try a larger model (RoBERTa or DeBERTa). These are 2–3 times bigger than DistilBERT, so they would need a server with more than 512 MB of memory.
- Show which words DistilBERT itself relied on, with attention maps or integrated gradients.

## 9. System overview

- **Training:** Python, pandas, scikit-learn, PyTorch, Hugging Face Transformers.
- **Backend:** FastAPI. All models load once at startup and the server exposes three endpoints:
  - `POST /predict` for a prediction,
  - `GET /metrics` for the test results,
  - `GET /health` for server status.
- **Frontend:** React, Vite, Tailwind CSS and Recharts, with three pages:
  - **Classify:** text input, sample articles, confidence bars, "also related" topics, key words and history.
  - **Model performance:** accuracy cards with per-dataset scores, per-category table, confusion matrices and training curve.
  - **About.**
- **Tests:** 17 automated API tests (pytest) and a live test script for real articles and edge cases (`scripts/live_test.py`).

## 10. Screenshots

The live application at https://news-classifier.assetdesk-archive-20261016.workers.dev, captured on 21 November 2026.

**Figure 1. Classify page, ready for an article.**

![Classify page](screenshots/1-classify-empty.png)

**Figure 2. Classify page with a result.** The sample politics article is classified as Politics with 99% confidence. Every category has a bar, the clue words that pushed the decision are listed, and the prediction is saved under "Recent predictions".

![Classification result](screenshots/2-classify-result.png)

**Figure 3. Model performance page:** accuracy, the comparison of the three models, precision, recall and F1 per category, the confusion matrix and the training curve.

![Performance page](screenshots/3-performance.png)

**Figure 4. How it works page,** explaining tokenization, DistilBERT and softmax.

![How it works page](screenshots/4-how-it-works.png)

## 11. Conclusion

This project built a working NLP system that classifies news articles into five categories: business, entertainment, politics, sport and tech. It covers the whole pipeline:
1. Three public labelled datasets with 31,653 articles, from 2004 to 2025.
2. Text cleaning, lowercasing, tokenization and stop-word removal.
3. TF-IDF features with a Logistic Regression classifier.
4. A fine-tuned DistilBERT neural network, combined with TF-IDF.
5. Evaluation with accuracy, precision, recall, F1 and confusion matrices.
6. A web interface where anyone can paste an article and see its category.

The final combined model classifies **92.2%** of 1,961 unseen test articles correctly (macro F1 92.1%), against 88.3% for TF-IDF alone. On real articles published in November 2026 by three outlets in two countries, version 2 was right **35 times out of 42**, and the system handled all 21 edge cases without errors.

The main lessons:
- **Training data mattered more than the choice of model.** Adding modern HuffPost news raised accuracy on modern news from 68% to 88%, and adding recent full-length BBC articles raised accuracy on 2017–25 news from 88% to 94%.
- **The pre-trained neural network generalises better** than word counting to news it was not trained on.
- **Mixing the two models** gave the best accuracy and more honest confidence on articles that mix topics.

The system's limits are its five fixed categories, one label per article, and training data that ends in mid-2025. Section 8 lists how to address them.
