# 📰 News Category Classification System using NLP: The Complete Guide

This guide explains the whole project from zero. After reading it you should be able to explain to your teacher:
- **what** the project does,
- **how** every part works,
- **what tools** were used and **why**,
- **how it was built**, step by step, including the problems hit along the way,
- **how to use** the website and run it yourself.

> **Live website:** https://news-classifier.assetdesk-archive-20261016.workers.dev
> **Code:** https://github.com/Radioactive012/news-classifier
> **Formal report:** [reports/REPORT.md](reports/REPORT.md) · **Demo script:** [reports/DEMO.md](reports/DEMO.md)

---

## Contents

1. [The project in one minute](#1-the-project-in-one-minute)
2. [How it meets the milestone document](#2-how-it-meets-the-milestone-document)
3. [Basic words you need](#3-basic-words-you-need)
4. [The big picture: three parts](#4-the-big-picture-three-parts)
5. [Step 1: The data](#5-step-1-the-data)
6. [Step 2: Preprocessing](#6-step-2-preprocessing)
7. [Step 3: Model 1, TF-IDF + Logistic Regression](#7-step-3-model-1-tf-idf--logistic-regression)
8. [Step 4: Model 2, DistilBERT](#8-step-4-model-2-distilbert-the-neural-network)
9. [Step 5: The combined model](#9-step-5-the-combined-model-what-the-site-uses)
10. [Step 6: Evaluation and results](#10-step-6-evaluation-and-results)
11. [Step 7: The backend (FastAPI)](#11-step-7-the-backend-fastapi)
12. [Step 8: The frontend (the website)](#12-step-8-the-frontend-the-website)
13. [Step 9: Putting it online](#13-step-9-putting-it-online-deployment)
14. [Step 10: Testing](#14-step-10-testing)
15. [What happens when you click Classify](#15-what-happens-when-you-click-classify)
16. [How to use the website](#16-how-to-use-the-website)
17. [How to run it on your laptop](#17-how-to-run-it-on-your-laptop)
18. [Tools used, and why each one](#18-tools-used-and-why-each-one)
19. [How it was built: the story](#19-how-it-was-built-the-story)
20. [Limitations and future work](#20-limitations-and-future-work)
21. [Viva questions with answers](#21-viva-questions-with-answers)
22. [Folder map](#22-folder-map)
23. [Glossary](#23-glossary)

---

## 1. The project in one minute

**Problem:** News sites publish thousands of articles a day, and each one must go into the right section. Doing it by hand is slow. We built a system that does it automatically.

**What it does:** You paste a news article into a website. An AI reads it and tells you which of **5 categories** it belongs to:

| Category | Example headline |
|---|---|
| 💼 Business | "Supermarket profits fall as price war bites" |
| 🎬 Entertainment | "Debut film sweeps top prizes at awards night" |
| 🏛️ Politics | "Government faces rebellion over housing bill" |
| ⚽ Sport | "Late winner sends United into cup semi-final" |
| 💻 Tech | "New phone chip promises all-day AI features" |

It also shows **how sure** it is (for example "Politics 99%"), a bar for every category, any **related** second topic, and the **clue words** that led to the decision.

**How:** Two models are trained on **31,653 labelled news articles** from 2004 to 2025:
1. **TF-IDF + Logistic Regression:** a classic machine-learning model that counts words.
2. **DistilBERT:** a pre-trained Transformer neural network that we fine-tuned on news.

The website uses **both, mixed together** (60% DistilBERT, 40% TF-IDF). That combination scored best: **92.2% accuracy** on 1,961 test articles it had never seen.

**Key numbers to remember:**

| What | Number |
|---|---|
| Training data | 31,653 articles (BBC 2004–05: 2,104 · HuffPost: 22,049 · BBC 2017–25: 7,500) |
| Final accuracy (combined model) | **92.2%** (macro F1 92.1%) |
| DistilBERT alone / TF-IDF alone | 91.6% / 88.3% |
| Real articles from Nov–Dec 2026 (BBC, Guardian, The Hindu) | **35 / 42** (16 Nov) and **30 / 42** (1 Dec, a day full of AI-policy stories) |
| Edge cases handled correctly | **21 / 21** |
| Automated tests | 17, all passing |

### What's new in version 3 (1 December 2026)

The model was improved after testing on real 2026 news showed long modern articles were its weak spot.

| Change | Why | Effect |
|---|---|---|
| Added 7,500 recent full BBC articles (2017–25) | The only full-length articles it knew were from 2004–05 | Recent BBC news: **87.6% → 94.4%** |
| Used 12,049 more HuffPost items, with class weights | We had used only 2,000 per category; tech has fewer, so weights keep it fair | HuffPost: **87.9% → 89.2%** |
| Tuned the DistilBERT/TF-IDF mix on the validation set | 50/50 was a guess | **60/40** scored best |
| Kept the TF-IDF model small (`min_df=5`) | The bigger model risked crashing the free 512 MB server | 4.7 MB, same memory as before |

**Overall:** 89.8% → 90.8% on the same 1,211 test articles as before, and **92.2%** on the new 1,961-article test set. The test articles from version 2 were kept unchanged, so the comparison is fair. A bigger model (RoBERTa/DeBERTa) was considered and skipped: it would not fit the free server.

> **Viva line:** "Testing on real news showed where the model was weak, so I added recent full-length articles and more data, chose the model mix on the validation set, and checked the new model still fits the free server. Accuracy on recent news went from 88% to 94%."

---

## 2. How it meets the milestone document

Every point in the official milestone, and where to find it:

| Milestone requirement | What we did | Where |
|---|---|---|
| Collect a labelled news dataset | BBC News (2004–05), HuffPost News Category (2012–22) and BBC News (2017–25): 31,653 articles | Section 5, `training/prepare_data.py` |
| Text cleaning, tokenization, lowercasing, preprocessing | Whitespace cleanup, duplicate removal, lowercasing, tokenization, stop-word removal | Section 6 |
| Convert articles into numbers using TF-IDF | TF-IDF with single words and word pairs | Section 7, `training/train_baseline.py` |
| Train a suitable classification model | Logistic Regression on TF-IDF, **plus** a fine-tuned DistilBERT neural network, plus the two combined | Sections 7–9 |
| Evaluate with accuracy, precision, recall, F1, confusion matrix | All five, for all three models, on a held-out test set | Section 10, `reports/metrics.json` |
| Interface for entering news text and showing the category | A live website with 3 pages | Sections 12 and 16 |
| Test with articles from different categories | 42 real articles from 3 outlets, 5 categories, plus 21 edge cases | Section 14, `reports/live_test.md` |
| Final report: dataset, method, model, evaluation, screenshots, limitations, conclusion | All included | `reports/REPORT.md` |

> **"And other news domains":** the brief says categories *such as* politics, sports, business, entertainment and technology. We used exactly those five, because they are the categories both public datasets share, so each one has thousands of examples. More categories (health, science) are listed as future work.

---

## 3. Basic words you need

| Word | Plain English |
|---|---|
| **Machine learning (ML)** | Instead of writing rules ("if it says *goal*, it's sport"), you show the computer thousands of labelled examples and it finds the rules itself. |
| **NLP** | Natural Language Processing: AI that works with human language. This whole project is NLP. |
| **Dataset** | The examples used for learning. Ours: 31,653 articles, each with the correct category. |
| **Label** | The correct answer for an example, like "sport". |
| **Model** | What has learned: a file of numbers that turns an input (article) into an output (category). |
| **Training** | Showing examples, checking the model's guesses, adjusting its numbers to be less wrong, and repeating. |
| **Feature** | A number that describes the input. TF-IDF turns each article into tens of thousands of features. |
| **Neural network** | A model made of layers of simple maths units connected by millions of adjustable numbers (**weights** or **parameters**). |
| **Transformer** | The neural network design behind BERT, GPT and Claude. It reads all the words at once and uses *self-attention*. |
| **Inference / prediction** | Using an already-trained model on new input. This is what happens when you click "Classify". |
| **Classification** | Putting something into one of a fixed set of boxes. |

---

## 4. The big picture: three parts

```mermaid
flowchart LR
    A[You paste an article] --> B[Frontend<br/>the website, React]
    B -- "sends the text" --> C[Backend<br/>Python server, FastAPI]
    C --> D[AI models<br/>DistilBERT + TF-IDF]
    D -- "probabilities" --> C
    C -- "answer" --> B
    B --> E["Shows: Politics 99%"]
```

1. **The AI models**: the brain. Trained **once**, ahead of time, on old articles, then saved to files.
2. **The backend**: a Python server that loads the models and answers "what category is this text?"
3. **The frontend**: the website people see and click on.

> **Restaurant analogy:** the frontend is the waiter, the backend is the kitchen, the AI model is the chef, and training is the years the chef spent at cooking school before the restaurant opened.

The project was built in this order, and the rest of this guide follows it:

```mermaid
flowchart LR
    S1[1 · Data] --> S2[2 · Preprocessing] --> S3[3 · TF-IDF model] --> S4[4 · DistilBERT] --> S5[5 · Combined] --> S6[6 · Evaluation]
    S6 --> S7[7 · Backend] --> S8[8 · Website] --> S9[9 · Deployment] --> S10[10 · Testing]
```

---

## 5. Step 1: The data

**File:** `training/prepare_data.py`

### Where it comes from

| Dataset | Years | Each item is | How many used |
|---|---|---|---|
| **BBC News** (Greene & Cunningham, 2006) | 2004–05 | A full article, about 380 words | 2,104 |
| **HuffPost News Category** (Misra, 2022, CC BY 4.0 licence) | 2012–22 | A headline + one-sentence summary, about 28 words | 22,049 |
| **BBC News 2017–25** (Li et al., AAAI 2024) | 2017–25 | A full article, about 600 words | 7,500 (1,500 per category) |

- **BBC** is a classic dataset used in many research papers. We download the **original** copy from the publisher (mlg.ucd.ie), because other copies online had removed capital letters and punctuation. We want training text to look like what people will paste in.
- **HuffPost** has 42 categories. We keep the 6 that match ours: BUSINESS and MONEY both become "business", plus ENTERTAINMENT, POLITICS, SPORTS and TECH.
- We take **exactly 2,000 per category** from HuffPost for a balanced set, so no category dominates the test. HuffPost has about 35,000 politics items but only about 2,000 tech items. Version 3 also adds up to 3,000 more per category **to training only** (12,049 extra), with **class weights** so the smaller tech category still counts fully.
- **BBC 2017–25** is a research collection of every BBC article month by month. We label each article by the section the BBC filed it under (Business, Politics, Entertainment & Arts, Technology, Sport) and take 1,500 per category. It states no licence, so it is used for this academic project only and not shared.

**Safety check:** each downloaded file is checked against its known **SHA-256 fingerprint**. If anyone tampered with it, the script deletes it and stops.

### Why three datasets? (a great story for the viva)

**Version 1** of the project used only the BBC data. It scored **98.6%** on BBC test articles, which looked perfect. But when tested on **modern** news (HuffPost), DistilBERT got only **68%** and the TF-IDF model only **49%**.

Twenty-year-old news never mentions iPhones, Instagram, Netflix or Trump. Adding 10,000 modern HuffPost items fixed it:
- Modern-news accuracy went **68% → 88%** (DistilBERT) and **49% → 82%** (TF-IDF).
- BBC accuracy stayed the same.

**Version 3** went further. Testing on real 2026 news showed the model was weakest on long modern articles, because the only full-length articles it had seen were from 2004. Adding 7,500 recent BBC articles (2017–25) and more HuffPost items raised accuracy on recent BBC news from **87.6% → 94.4%**, and on HuffPost from 87.9% → 89.2%.

> **Lesson:** a high test score only means something if the test data looks like real-world data. Better data helped more than a better model.

### Splitting: train / validation / test

| Pile | Share | Articles | Used for | Analogy |
|---|---|---|---|---|
| **Train** | 80% (+ the extra HuffPost items) | 27,732 | The model learns from these | Textbook and homework |
| **Validation** | 10% | 1,960 | Choosing the best version and the best mix | Mock exam |
| **Test** | 10% | 1,961 | The final score, used once at the end | The real exam |

- **Stratified:** each pile has the same mix of categories.
- Each dataset is split separately, so all three appear in every pile. The 1,211 test articles from version 2 are still in the test set, unchanged, so old and new scores compare fairly.
- **Random seed 42:** the shuffle is identical every run, so results are **reproducible**.

> **The golden rule:** the model **never** learns from the test set. That is what makes the test score honest.

---

## 6. Step 2: Preprocessing

Computers can't read words, so text has to be cleaned and turned into numbers. These are the steps the milestone asks for:

| Step | What happens | Where |
|---|---|---|
| **1. Text cleaning** | Repeated spaces, tabs and line breaks become one space. Empty articles are dropped. Bad characters (a broken £ sign) are replaced instead of crashing. HuffPost items become "headline. summary". | `prepare_data.py` |
| **2. Duplicate removal** | 121 BBC articles were near-copies (the BBC republished stories with small edits) and were removed. Repeated HuffPost headlines were removed too. | `prepare_data.py` |
| **3. Lowercasing** | "Arsenal", "ARSENAL" and "arsenal" become the same word. TF-IDF lowercases by default; DistilBERT is the *uncased* model, so its tokenizer lowercases too. | Inside both models |
| **4. Tokenization** | Text is split into tokens. TF-IDF splits into words (2+ letters or digits) and word pairs. DistilBERT splits into **sub-word pieces**: "smartwatch" → "smart" + "##watch". | Inside both models |
| **5. Stop-word removal** | Common words with no topic meaning ("the", "and", "is") are removed for TF-IDF. DistilBERT keeps them, because small words help it understand context. | `train_baseline.py` |
| **6. Feature extraction** | TF-IDF turns each article into a vector of numbers. DistilBERT turns each token into a number (its ID in a 30,522-piece vocabulary). | Sections 7 and 8 |

> **Why remove duplicates? (data leakage)** If the same story were in both the training set and the test set, the model would have "seen the exam question before", and the test score would look better than it really is. Removing near-duplicates **before** splitting prevents this.

> **Important:** the lowercasing, tokenizing and stop-word steps are **saved inside the models**. Text someone pastes into the website goes through exactly the same processing as the training data did.

---

## 7. Step 3: Model 1, TF-IDF + Logistic Regression

**File:** `training/train_baseline.py`

This is the **baseline**: a simple, classic model we build first so we have something to compare the neural network against.

### Part A: TF-IDF turns words into numbers

- **TF (term frequency):** how often a word appears in **this** article.
- **IDF (inverse document frequency):** how **rare** the word is across **all** articles.
- **TF × IDF** is high when a word is common in this article but rare elsewhere, meaning it is **distinctive**.

> "the" appears in every article, so its score is about 0. "goalkeeper" appears a lot in this article but rarely overall, so it scores high, and it points to sport.

Our settings:
- Single words **and word pairs** (bigrams such as "prime minister", "interest rates").
- English stop words removed.
- Words seen in fewer than 5 articles are ignored (`min_df=5`), which removes typos and noise and keeps the model small enough for the free server (73,000 features, 4.7 MB).
- `class_weight="balanced"`: the smaller tech category counts as much as the others.
- `sublinear_tf`: a word appearing 20 times doesn't count 20× more than once, only a bit more.

### Part B: Logistic Regression makes the decision

For each category, Logistic Regression learns **one weight per word**. "goalkeeper" gets a big positive weight for sport, "profits" for business. To classify an article, it adds up the weights of its words for each category, turns the totals into probabilities, and the biggest wins. (Setting `C=10` controls how strictly it avoids overfitting.)

**Result:** **88.3%** accuracy overall (98.1% on old BBC, 82.2% on HuffPost, 93.6% on recent BBC). It trains in seconds, the file is 4.7 MB, and it predicts in milliseconds.

**Weakness:** it treats an article as a **bag of words** and ignores order and context. "Not good" and "good" look almost the same to it.

---

## 8. Step 4: Model 2, DistilBERT (the neural network)

**Files:** `training/train_bert.py`, `training/evaluate.py`

### What is DistilBERT?

- **BERT** is a famous language model made by Google in 2018. It is a **Transformer**, the same family as ChatGPT and Claude, but much smaller.
- **DistilBERT** is a smaller, faster copy of BERT made by Hugging Face. It keeps about 97% of BERT's ability at 60% of the size.
  - **6 layers**, **66 million parameters**.
  - Already **pre-trained** on English Wikipedia and thousands of books, so it already "understands" English.

### Transfer learning: pre-training vs fine-tuning

```mermaid
flowchart LR
    A["Pre-training (done by Hugging Face)<br/>Wikipedia + books<br/>learns English"] --> B["DistilBERT<br/>knows English,<br/>not our task"]
    B --> C["Fine-tuning (done by us)<br/>27,732 news articles<br/>about 75 minutes"]
    C --> D["Our model<br/>knows English AND<br/>news categories"]
```

> **Analogy:** pre-training is a person who went to school and reads well. Fine-tuning is two weeks of job training as a newspaper editor. We didn't teach English from scratch (that needs huge computers); we taught an English reader our specific job. This is **transfer learning**.

### How it reads an article

```mermaid
flowchart TD
    A["Article: 'Arsenal beat Chelsea 2-1...'"] --> B["1 · Tokenizer: word pieces<br/>[arsenal] [beat] [chelsea] [2] [-] [1]"]
    B --> C["2 · Token IDs + embeddings<br/>each piece becomes 768 numbers"]
    C --> D["3 · 6 Transformer layers<br/>self-attention: every word looks at every other word"]
    D --> E["4 · Classification layer<br/>5 raw scores"]
    E --> F["5 · Softmax<br/>scores become probabilities adding to 100%"]
    F --> G["Sport 99%, Business 0.4%, ..."]
```

- **Tokenizer:** splits text into pieces. It reads at most **512 tokens** (about 380 words); anything longer is cut.
- **Self-attention**, the key idea of Transformers: each word looks at all the others to understand itself in context. "Bank" next to "river" ≠ "bank" next to "interest rates". TF-IDF can't do this.
- **Classification layer:** a small layer we add on top, with 5 outputs, one per category.
- **Softmax:** turns the 5 raw scores into probabilities that add up to 100%.

### How training works

For each **batch** of 16 articles:
1. **Forward pass:** the model guesses.
2. **Loss:** measure how wrong it was, using **cross-entropy loss**. It is big when the model is confidently wrong and near 0 when it is confidently right.
3. **Backpropagation:** work out how each of the 66 million numbers should change to reduce the loss.
4. **Optimiser step (AdamW):** nudge all the numbers slightly in that direction.

One pass through all training articles is one **epoch**. We did 3.

| Setting (hyperparameter) | Value | Meaning |
|---|---|---|
| Epochs | 3 | Read the training set 3 times |
| Batch size | 16 | Learn from 16 articles at a time |
| Learning rate | 3e-5 | Size of each nudge. Too big and it forgets English; too small and it learns slowly |
| Warm-up | first 10% of steps | Start with tiny nudges, grow to full size, then shrink to 0 |
| Max length | 512 tokens (BBC), 128 (HuffPost) | HuffPost items are short, so 128 is plenty |
| Class weights | tech 1.78, others about 0.9 | Tech has half as many training articles, so its mistakes count more |
| Device | Apple M4 GPU (MPS) | About 25 minutes per epoch |

**Speed trick:** batches are padded to the same length. A short headline in a batch with a long BBC article would be padded to 512 tokens and waste time, so each batch holds only BBC or only HuffPost items. Training ran more than twice as fast.

**Keeping the best version:** after every epoch we check accuracy on the **validation** set and keep the best:

| Epoch | Training loss | Validation accuracy |
|---|---|---|
| 1 | 0.515 | 91.2% |
| 2 | 0.236 | 91.7% |
| 3 | 0.139 | **92.1% ← kept** |

> **Overfitting:** if validation accuracy had dropped while training loss kept falling, the model would be memorising the training articles instead of learning. Keeping the best validation epoch protects against this.

**Result:** **91.6%** test accuracy (97.6% on old BBC, 88.7% on HuffPost, 93.9% on recent BBC).

---

## 9. Step 5: The combined model (what the site uses)

### The problem we found: overconfidence

We tested an article about the **Indian government's renewable-energy investment programme**. It is mostly business, with a clear political side. Version 1 of DistilBERT said **business 99.5%, politics 0.1%**.

**Why?** Every training article had exactly **one** label, so the network learned to always be nearly 100% sure. This is called being **overconfident** (badly calibrated).

**First attempt:** *temperature scaling*, a standard fix that softens the scores. It barely helped (99.5% → 98.6%).

**The fix: an ensemble.** Mix the probabilities of DistilBERT and TF-IDF:

```
combined = 0.6 × DistilBERT probabilities + 0.4 × TF-IDF probabilities
```

**How 0.6 was chosen:** `evaluate.py` tries every mix from 0% to 100% DistilBERT (in steps of 5%) on the **validation** set and keeps the best one. 60/40 scored 92.24%, an even 50/50 mix 92.14%. Using the validation set, not the test set, keeps the final test score honest.

- DistilBERT brings understanding of context.
- TF-IDF spreads its probabilities more evenly, which makes the confidence more honest.

| Model | Business | Politics |
|---|---|---|
| Version 1 DistilBERT | 99.5% | 0.1% |
| Version 2 DistilBERT | 90.1% | 9.1% |
| **Version 2 combined** | **66.7%** | **30.8%** |

Accuracy went **up** (DistilBERT alone 91.6% → combined 92.2%), and the site can now show **"Also related"** topics: any other category scoring **8% or more**.

> **Viva line:** "The neural network was overconfident on mixed-topic articles because it was trained on single-label data. I combined it with the TF-IDF model. Accuracy didn't drop, the confidence became realistic, and the app can show a second related topic."

---

## 10. Step 6: Evaluation and results

**File:** `training/evaluate.py` → writes `reports/metrics.json` and the confusion matrix images.

### The metrics, explained simply

| Metric | Question it answers |
|---|---|
| **Accuracy** | Out of all test articles, what % were correct? |
| **Precision** | When the model says "sport", how often is it really sport? |
| **Recall** | Of all the real sport articles, how many did the model find? |
| **F1 score** | One number balancing precision and recall (their harmonic mean). |
| **Macro F1** | The average F1 over the 5 categories, each counted equally. |
| **Confusion matrix** | A 5×5 grid. Rows = the true category, columns = the prediction. The diagonal is correct; everything else is a mistake. |

### Overall results (1,961 test articles never seen in training)

| Model | Accuracy | Macro F1 | BBC 2004–05 (211) | HuffPost (1,000) | BBC 2017–25 (750) |
|---|---|---|---|---|---|
| **Combined** (used by the site) | **92.2%** | **92.1%** | **98.1%** | **89.2%** | **94.4%** |
| DistilBERT | 91.6% | 91.6% | 97.6% | 88.7% | 93.9% |
| TF-IDF + Logistic Regression | 88.3% | 88.3% | 98.1% | 82.2% | 93.6% |

### How each version improved (combined model)

| Version | What changed | Original 1,211 test articles | Recent BBC 2017–25 |
|---|---|---|---|
| 1 | BBC 2004–05 only | (68% on modern news) | — |
| 2 | + 10,000 HuffPost | 89.8% | 87.6% |
| **3** | + 7,500 recent BBC, + 12,049 HuffPost, class weights, tuned mix | **90.8%** | **94.4%** |

### Per category (combined model)

| Category | Precision | Recall | F1 |
|---|---|---|---|
| Business | 87.6% | 88.2% | 87.9% |
| Entertainment | 92.6% | 94.3% | 93.5% |
| Politics | 92.4% | 93.1% | 92.7% |
| Sport | 95.8% | 96.3% | 96.0% |
| Tech | 92.4% | 88.8% | 90.5% |

### How to read these results

- **Sport is easiest** (very distinctive words: goal, match, coach). **Business is hardest.**
- The most common mistake is **business ↔ tech** (20 business articles called tech, 23 the other way). These are stories like "Apple's profits jump", which are genuinely both.
- **Why is old BBC 98% but overall 92%?** BBC articles are long and easy; every model scores about 98% there. HuffPost items are a headline plus one sentence (about 28 words), and their categories overlap. 89% on such short texts is strong.
- **The neural network's real advantage** shows on hard, modern text: DistilBERT beats TF-IDF by 6.5 points on HuffPost.

The confusion matrix is in `reports/confusion_combined.png` and on the website's Performance page.

---

## 11. Step 7: The backend (FastAPI)

**Files:** `backend/main.py` (the web server) and `backend/classifier.py` (loads models, makes predictions)

A **backend** is a program on a server that answers requests. Ours is Python with **FastAPI**. When it starts, it **loads the models into memory once** (not on every click, which would be slow).

### The API (the "menu" the website orders from)

| Endpoint | What it does |
|---|---|
| `POST /predict` | Send `{"text": "..."}`. Get back the category, confidence, all 5 probabilities, related topics, clue words, word count, whether the text was cut, and the time taken. |
| `GET /health` | "Are you alive, and which models are loaded?" Powers the "AI ready" dot. |
| `GET /metrics` | The test results, for the Performance page. |

### Input checks (so bad input gets a clear message, not a crash)

| Input | Response |
|---|---|
| Empty text or fewer than 20 words | **422** "The text is too short… Paste at least 20 words" |
| More than 50,000 characters | **413** "The article is too long" |
| A request body over 200 KB | **413**, rejected before it is even read |
| Over 512 tokens | Accepted. Only the first 512 tokens are read, and the site says so |

### Clue words (explainable AI)

The "clue words" come from the TF-IDF model: for each word in your text, its TF-IDF score × its learned weight for the winning category. The highest are shown. This is a simple form of **explainable AI**: showing *why* the model decided.

> **Tip for the demo:** run the backend locally and open http://localhost:8000/docs. FastAPI generates an interactive page where you can try the API in the browser.

---

## 12. Step 8: The frontend (the website)

**Folder:** `frontend/`
- **React:** builds the page out of reusable components.
- **Vite:** runs the site while developing and bundles it for production.
- **Tailwind CSS:** styling.
- **Recharts:** draws the training chart.

**Design:** a playful "pop newspaper" look. Cream paper with faint newsprint dots, thick black outlines, chunky shadows, and one colour per category (⚽ lime, 🏛️ red, 💼 blue, 💻 purple, 🎬 pink).

### The three pages

1. **🔍 Classify (home):**
   - A text box with a word counter.
   - 5 sample articles, written for this project so they are not in the training data.
   - While the AI works, it shows its real steps: tokens → DistilBERT → TF-IDF → mix.
   - The result lands like a rubber stamp, with confetti at 80%+ confidence.
   - Below the result: a bar for every category, "Also related" chips, clue words, and the time taken.
   - A warning when confidence is under 60% ("might cover more than one topic").
   - "Recent predictions" saved in your browser.
2. **📊 Performance:**
   - The final grade (92.2%), with a score for each of the three datasets.
   - "Why this model?", comparing all three models.
   - "The glow-up": 68% → 88% after adding modern data.
   - Precision, recall and F1 per category.
   - The confusion matrix.
   - The training chart.
3. **🧠 How it works:** the problem statement, the three steps illustrated, the datasets, the three models, limitations and tools.

**Quality details:**
- Clear error messages instead of blank pages.
- A status pill (Connecting → Waking up the AI → AI ready).
- Works on phones.
- Respects the "reduce motion" accessibility setting.

---

## 13. Step 9: Putting it online (deployment)

Everything is hosted **for free**:

```mermaid
flowchart LR
    U[Visitor's browser] --> W["Cloudflare Worker (free)<br/>serves the website<br/>+ forwards /api requests"]
    W -- "/api/predict" --> R["Render free server<br/>FastAPI + AI models"]
    H["Hugging Face<br/>model files"] -. "downloaded at build" .-> R
    C["Cloudflare cron<br/>every 10 min"] -. "keep-awake ping" .-> R
```

| Piece | Where | Why |
|---|---|---|
| Website | **Cloudflare Workers** (free) | Fast worldwide and free. A small script (`frontend/worker.js`) also forwards `/api/*` to the AI server, so the browser talks to only one address. That fixed the site being blocked in Brave, which blocks cross-site requests. |
| AI server | **Render** free plan (512 MB memory, Singapore) | Free Python hosting. Its setup is in `render.yaml`. |
| Model files | **Hugging Face** | Too big for GitHub (256 MB). Render downloads them at build time, pinned to one exact version and checked by SHA-256 fingerprint. |

### Problem 1: the model was too big for 512 MB

The normal PyTorch version needs about 800 MB of memory. We:
1. **Exported** DistilBERT to **ONNX**, a standard model format that a much lighter engine (ONNX Runtime) can run without PyTorch.
2. **Quantised** it to **int8**: each weight is stored in 1 byte instead of 4, so the model shrank from **256 MB to 67 MB**.

Accuracy stayed the same: the compressed version 3 model scores **92.4%** on the test set, against 92.2% for the full one (the small difference comes from slightly different tokenizer settings). This shows a model can shrink 4× with almost no loss.

### Problem 2: the server kept crashing ("out of memory")

During live testing, Render's logs showed the server being killed for using over 512 MB. Memory grew with every request. The fixes:
- Run **one prediction at a time** on a single dedicated thread.
- After each prediction, **hand freed memory back to Linux** (`malloc_trim`).
- Limit Linux's memory pools (`MALLOC_ARENA_MAX=2`).
- Build the TF-IDF word list **once**, not on every request.

Memory now peaks at about 415 MB and settles at about 250 MB, with no more crashes.

### Problem 3: the free server falls asleep

Render's free server **sleeps after 15 minutes** without visitors, and waking takes about a minute. Two fixes:
1. A **Cloudflare cron trigger** pings the server **every 10 minutes**, so it never sleeps.
2. As a backup, if it is ever asleep, the site shows a **"Waking up the AI…"** window and the browser pings Render directly to wake it. The window closes itself when the AI answers.

### Security

- Size limits on every request (in both the Worker and the server).
- The AI server only accepts requests from our own website (CORS).
- Downloads are checked by fingerprint.
- Dependencies were scanned with `pip-audit` and `npm audit` (no known vulnerabilities).
- GitHub secret scanning and Dependabot are on.
- No API keys or passwords anywhere in the code.

---

## 14. Step 10: Testing

| Test | What it checks | Result |
|---|---|---|
| **Held-out test set** | 1,961 articles never used in training | 92.2% accuracy |
| **Automated API tests** (`pytest backend/tests`) | Correct predictions, "also related" topics, error messages, size limits | 17 / 17 pass |
| **Live real-world test** (`python scripts/live_test.py`) | Today's articles from BBC, The Guardian and The Hindu, sent to the live site | **35 / 42** on 16 Nov (version 2), **30 / 42** on 1 Dec (version 3) |
| **Old vs new on the same articles** | 84 articles from 1 Dec, classified by both versions | version 2: 65 / 84, version 3: **66 / 84** |
| **Edge cases** (same script) | Empty text, too short, too long, ALL CAPS, no punctuation, emoji, pasted HTML, Hindi, gibberish, a recipe, prompt-injection text… | **21 / 21** behave correctly |

**Why lower on live news than the 92.2% test score?** It is late-2026 news, newer than any training data, and partly Indian writing. Most misses are borderline: the BBC filed the same Nvidia story under **both** Business and Tech, so one answer always counts as "wrong", and on 1 December many Politics stories were about AI policy, which the model reads as Tech. Each run uses different articles, so to compare versions fairly we ran both on the **same** 84 articles.

**A testing lesson:** at first The Hindu scored only 5/12. That was a bug in the **test script**: it grabbed the website's menus and newsletter boxes (which mention "technology") instead of the article. After fixing the script to read only the article body, The Hindu scored **12/12**. Always check the test before blaming the model.

Full results are in `reports/live_test.md`.

---

## 15. What happens when you click Classify

```mermaid
sequenceDiagram
    participant You
    participant Site as Website (browser)
    participant CF as Cloudflare Worker
    participant API as FastAPI on Render
    participant AI as DistilBERT + TF-IDF
    You->>Site: Paste article, click "Classify it!"
    Site->>CF: POST /api/predict {text}
    CF->>CF: Check size (max 200 KB)
    CF->>API: POST /predict {text}
    API->>API: Check 20+ words, under 50,000 chars
    API->>AI: Tokenize → DistilBERT → softmax
    API->>AI: TF-IDF → Logistic Regression
    AI-->>API: Two sets of 5 probabilities
    API->>API: Mix them 60/40, pick the winner, find clue words
    API-->>CF: {category: "politics", confidence: 0.99, ...}
    CF-->>Site: same answer
    Site-->>You: 🏛️ POLITICS 99% stamp, bars, clue words
```

On the live site this takes about **1 second**.

---

## 16. How to use the website

1. **Open** https://news-classifier.assetdesk-archive-20261016.workers.dev
2. **Check the status pill** (top right):
   - 🟢 **AI ready**: go ahead.
   - 🟡 **Waking up the AI…**: the free server is starting. Wait about a minute; a window shows progress and closes itself.
   - 🔴 **AI offline**: the server is down. Use the local version (section 17).
3. **Try a sample:** click **Sport**, **Politics**, **Business**, **Tech** or **Entertainment** under "Try a sample", then click **✨ Classify it!** (or press ⌘/Ctrl + Enter).
4. **Try a real article:** open any news site, copy the headline and the text (**at least 20 words**; more is better), paste it, and classify.
5. **Read the result:**
   - The **stamp** is the category and how sure the AI is.
   - The **bars** show the probability for every category.
   - **Also related** is a second topic scoring 8% or more.
   - **Clue words** are the words that pushed the decision.
   - **"Not very sure"** means confidence is under 60%; the article may mix topics or not be news.
6. **Performance page:** how accurate the AI is, with all the metrics and the confusion matrix.
7. **How it works page:** a visual explanation, useful while presenting.

**Tips for the demo:**
- Paste **real news**. Recipes, gibberish or non-English text still get one of the 5 categories (see limitations).
- A **mixed article** (for example, a government investment programme) shows "Also related" nicely.
- Open the site a minute before presenting so the status is 🟢.
- The full 3-minute demo script is in [reports/DEMO.md](reports/DEMO.md).

---

## 17. How to run it on your laptop

Useful as a **backup** if the internet or the free server fails during the demo.

**One command** (the models are already trained on the Mac):

```bash
cd news-classifier
./start.sh
```

Then open **http://localhost:8000**.

**Retrain everything from scratch:**

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python training/prepare_data.py     # download, clean, split the data
python training/train_baseline.py   # TF-IDF + Logistic Regression (seconds)
python training/train_bert.py       # fine-tune DistilBERT (about 75 min on an M4 Mac)
python training/evaluate.py         # test set results → reports/metrics.json
```

**Run the tests:**

```bash
pytest backend/tests        # 17 automated tests
python scripts/live_test.py # live site: today's real articles + 21 edge cases
```

---

## 18. Tools used, and why each one

| Tool | Used for | Why this one |
|---|---|---|
| **Python** | Everything on the AI side | The standard language for AI and data science |
| **pandas** | Reading and cleaning the data tables | Simplest way to handle CSV data |
| **scikit-learn** | TF-IDF, Logistic Regression, data split, all metrics | The standard classic-ML library; reliable and well documented |
| **PyTorch** | Training the neural network | The most widely used deep-learning library |
| **Hugging Face Transformers** | The pre-trained DistilBERT model and tokenizer | Gives a world-class pre-trained model in one line |
| **DistilBERT** | The neural network | 40% smaller and 60% faster than BERT, almost as accurate; trains on a laptop |
| **ONNX Runtime** | Running the model online | Runs the model in a fraction of the memory, without PyTorch |
| **FastAPI** | The backend API | Simple, fast, and generates interactive `/docs` |
| **React + Vite** | The website | Modern, component-based, fast to develop |
| **Tailwind CSS** | Styling | Quick, consistent design |
| **Recharts** | Training chart | Simple React charts |
| **pytest** | Automated tests | The standard Python test tool |
| **Git + GitHub** | Version control | Every change recorded and backed up |
| **Cloudflare Workers** | Hosting the website | Free, fast, and can forward API calls |
| **Render** | Hosting the AI server | Free Python hosting |
| **Hugging Face Hub** | Storing the model files | Free hosting for large model files |

**Why not just use ChatGPT or another AI API?** It would cost money per request, need an API key, and, most importantly, we would not have built or trained anything. We couldn't show training, a test set, precision, recall or a confusion matrix. Training our own model **is** the machine-learning work this project is about.

---

## 19. How it was built: the story

This is the order things happened. It's a good way to answer "how did you build it?"

1. **Planning.** Read the problem statement, chose 5 categories, chose a classic model (TF-IDF) as a baseline and a neural network (DistilBERT) as the main model, and planned the phases: data → models → evaluation → backend → frontend → testing → report.
2. **Data (version 1).** Downloaded the BBC News dataset, removed 121 near-duplicates, and made a stratified 80/10/10 split.
3. **Baseline.** Trained TF-IDF + Logistic Regression: about 98% on BBC.
4. **DistilBERT.** Fine-tuned it with a plain PyTorch training loop on the Mac's GPU. It also scored about 98–99% on BBC.
5. **Found a problem:** a real Indian government investment article came back "business 99.5%", with no hint of politics, and the models did badly on modern news (68% and 49%).
6. **Improved the data (version 2).** Added 10,000 modern HuffPost items. Modern-news accuracy rose to 88%.
7. **Fixed overconfidence.** Tried temperature scaling (it barely helped), then built the **combined** model. Best accuracy and honest confidence, with "Also related" topics.
8. **Evaluation.** Wrote `evaluate.py` to calculate accuracy, precision, recall, F1 and confusion matrices for all three models on the same test set.
9. **Backend.** Built the FastAPI server with input checks and 17 automated tests.
10. **Frontend.** Built the React website. First a plain version, then redesigned it into the "pop newspaper" style. Simplified it based on feedback: removed a news ticker, removed a 3-model picker (kept only the best model), and removed a mini-game.
11. **Deployment.** Website on Cloudflare, AI on Render. Shrank the model with ONNX + int8 to fit in 512 MB. Added the Worker proxy (Brave fix), the wake-up window and the keep-awake ping.
12. **Security check.** Scanned dependencies for known vulnerabilities, added size limits, then made the GitHub repo public.
13. **Real-world testing.** Tested 42 live articles and 21 edge cases. This found the out-of-memory crash, which was fixed (section 13).
14. **Report.** Wrote `reports/REPORT.md` with all metrics, screenshots, limitations and a conclusion.
15. **Version 3 (more and newer data).** Live testing showed long modern articles were the weak spot, so we added 7,500 recent BBC articles (2017–25) and 12,049 more HuffPost items, used class weights, and chose the best mix on the validation set. Test accuracy rose to 92.2%; on recent BBC news from 87.6% to 94.4%.

> **If your teacher asks whether you used AI tools:** be honest. AI coding assistants were used to help write and review code, the way developers use them professionally. What matters is that you understand every decision in this guide: why three datasets, why a baseline, why the combined model, why ONNX. Those are the parts to be able to explain in your own words.

---

## 20. Limitations and future work

**Limitations** (mention these yourself; examiners like it):
1. **Data up to mid-2025.** It may not know newer events, people or products.
2. **One label per article.** "Tech company's profits fall" is both tech and business; "Also related" helps but doesn't fully solve it.
3. **Only 5 categories.** A health or science story is forced into the closest one.
4. **Always picks a category.** Gibberish, a recipe or Hindi text still gets a label (a recipe came back "business 66%"). Low confidence triggers a warning, but not always.
5. **512-token limit.** Only the first ~380 words of very long articles are read.
6. **Writing style.** Trained on British (BBC) and American (HuffPost) news; other countries' news may be slightly harder.
7. **Free hosting.** The server has 512 MB of memory and handles one prediction at a time.

**Future work:**
- More categories (health, science, world) and more modern full-length articles.
- **Multi-label** classification (sigmoid instead of softmax), so one article can be both business and tech.
- An "**not news / not English**" detector to reject off-topic input.
- Read long articles in 512-token chunks and average them.
- Try larger models (RoBERTa, DeBERTa).
- Show which words DistilBERT itself focused on (attention maps).

---

## 21. Viva questions with answers

**Q: What does your project do?**
It classifies news articles into business, entertainment, politics, sport or tech, using NLP. A fine-tuned DistilBERT neural network is combined with a TF-IDF + Logistic Regression model, and it runs on a live website.

**Q: What dataset did you use, and why two?**
BBC News (2004–05, 2,104 full articles), HuffPost (2012–22, 22,049 headlines) and BBC News (2017–25, 7,500 full articles). With old BBC alone the model scored only 68% on modern news, because it had never seen modern topics. Adding HuffPost raised that to 88%, and adding recent BBC articles raised accuracy on 2017–25 news from 88% to 94%.

**Q: What preprocessing did you do?**
Text cleaning (whitespace, bad characters), duplicate removal to avoid data leakage, lowercasing, tokenization (words for TF-IDF, WordPiece sub-words for DistilBERT), stop-word removal for TF-IDF, and feature extraction with TF-IDF.

**Q: What is TF-IDF?**
Term frequency × inverse document frequency. A word scores high when it is frequent in this article but rare across all articles, meaning it is distinctive. It turns each article into a vector of numbers.

**Q: Why Logistic Regression?**
It's simple, fast, works very well on TF-IDF features, and its weights are easy to interpret. That's how we get the clue words.

**Q: Why use a baseline at all?**
To prove the neural network is worth it. Without a baseline, "91.6%" has no context. DistilBERT beat it by 3 points overall and 6.5 points on modern headlines.

**Q: What is DistilBERT? Did you train it from scratch?**
A smaller, faster version of Google's BERT Transformer: 6 layers and 66 million parameters. No, we used **transfer learning**: it was pre-trained on Wikipedia and books, and we fine-tuned it on our news for 3 epochs.

**Q: What is self-attention?**
Each word looks at every other word to decide how much each matters for understanding it. That's how the model knows "bank" means different things in different sentences.

**Q: What is a token?**
A word or a piece of a word. DistilBERT has a 30,522-token vocabulary, and rare words are split into known pieces.

**Q: What is softmax?**
A function that turns raw scores into probabilities between 0 and 1 that add up to 1.

**Q: What loss function and optimiser did you use?**
Cross-entropy loss and the AdamW optimiser, learning rate 3e-5 with 10% warm-up and linear decay, batch size 16, 3 epochs.

**Q: What is the difference between validation and test sets?**
Validation is used during training to pick the best epoch. Test is used once at the end for an honest score. The model never learns from either.

**Q: What is overfitting, and how did you avoid it?**
When a model memorises training data and does worse on new data. We checked validation accuracy after every epoch and kept the best one. We also removed duplicates so test articles weren't secretly in the training set.

**Q: What is data leakage?**
When information from the test set gets into training, making the score look better than it is. We removed 121 near-duplicate BBC articles **before** splitting to prevent it.

**Q: Explain precision, recall and F1.**
Precision: when it says sport, how often is it right? Recall: of all real sport articles, how many did it find? F1 balances the two. Our combined model's macro F1 is 92.1%.

**Q: What does the confusion matrix show?**
Rows are true categories, columns are predictions. The diagonal is correct. Our most common mistake is business ↔ tech, for stories like tech companies' earnings that are genuinely both.

**Q: What is the combined model, and why use it?**
An **ensemble**: a 60/40 mix of DistilBERT's and TF-IDF's probabilities, with the mix chosen on the validation set. It has the best accuracy (92.2%) and fixes DistilBERT's overconfidence on mixed-topic articles, so the site can show "Also related" topics.

**Q: Why DistilBERT and not BERT or GPT?**
DistilBERT is 40% smaller and 60% faster than BERT with almost the same accuracy, and it trains on a laptop. GPT-style models are built to generate text and are far larger; for picking one of 5 labels, a fine-tuned encoder is the right tool.

**Q: How does the website talk to the model?**
The browser sends an HTTP POST request with the article as JSON to `/api/predict`. The Cloudflare Worker forwards it to the FastAPI server on Render, which runs both models and returns JSON with the category and probabilities.

**Q: How did you fit a 256 MB model on a free 512 MB server?**
Exported it to ONNX and quantised it to int8 (1 byte per weight instead of 4). That made it 67 MB with no loss in accuracy (92.4% compressed vs 92.2% full).

**Q: How did you test it?**
A held-out test set of 1,961 articles, 17 automated API tests, and a live test on 42 real articles from BBC, The Guardian and The Hindu (35 correct), plus 21 edge cases (all handled).

**Q: What are the limitations?**
Training data ends in mid-2025, one label per article, only 5 categories, it always picks a category even for non-news, and it reads only the first 512 tokens.

**Q: What would you improve?**
Multi-label classification, more categories, a non-news detector, chunking long articles, and a larger model.

---

## 22. Folder map

```
news-classifier/
├── PROJECT_GUIDE.md         ← this guide
├── README.md                setup and run instructions
├── training/                builds the AI (run once)
│   ├── prepare_data.py        download, clean, de-duplicate, split
│   ├── train_baseline.py      TF-IDF + Logistic Regression
│   ├── train_bert.py          fine-tune DistilBERT
│   ├── evaluate.py            test-set metrics + confusion matrices
│   ├── export_onnx.py         shrink DistilBERT for the online server
│   └── common.py              shared code (paths, saving metrics)
├── backend/                 the API server
│   ├── main.py                endpoints, input checks, size limits
│   ├── classifier.py          loads models, predicts, finds clue words
│   └── tests/test_api.py      17 automated tests
├── frontend/                the website
│   ├── src/pages/             Classify, Performance, About ("How it works")
│   ├── src/components/        LoadingWindow (wake-up window)
│   ├── worker.js              Cloudflare Worker: API forwarding + keep-awake
│   └── wrangler.jsonc         Cloudflare settings
├── scripts/
│   ├── live_test.py           real articles + edge cases on the live site
│   ├── fetch_live_articles.py today's BBC articles, run locally
│   └── download_models.py     fetch and verify models on Render
├── reports/
│   ├── REPORT.md              the formal project report
│   ├── DEMO.md                3-minute demo script
│   ├── metrics.json           every number
│   ├── confusion_*.png        confusion matrices
│   ├── live_test.md           live test results
│   └── screenshots/           screenshots of the site
├── docs/                    the earlier Obsidian notes
├── render.yaml              AI server setup on Render
├── start.sh                 run everything locally with one command
├── data/    (not on GitHub) the datasets
└── models/  (not on GitHub) the trained models, too big for GitHub
```

---

## 23. Glossary

- **API:** a set of URLs one program uses to talk to another.
- **Backpropagation:** working out how to change each weight to reduce the loss.
- **Baseline:** a simple model used for comparison.
- **Batch:** a group of examples processed together.
- **CORS:** a browser rule about which websites may call a server.
- **Cron trigger:** a task that runs on a schedule (ours: every 10 minutes).
- **Embedding:** a list of numbers representing a token's meaning.
- **Ensemble:** combining several models' predictions.
- **Epoch:** one full pass through the training data.
- **Fine-tuning:** further training a pre-trained model on your specific task.
- **Hyperparameter:** a setting you choose (learning rate, epochs), as opposed to the weights the model learns.
- **Inference:** using a trained model to make predictions.
- **Loss:** a number measuring how wrong the model is.
- **ONNX:** a standard file format for neural networks, runnable without PyTorch.
- **Overfitting:** memorising training data instead of learning general patterns.
- **Quantisation:** storing weights with fewer bits (int8) to shrink a model.
- **Seed:** a fixed number that makes "random" steps repeat exactly.
- **Softmax:** turns scores into probabilities that add up to 1.
- **Stratified split:** each split keeps the same category mix.
- **Token:** a word or piece of a word.
- **Transfer learning:** reusing a model trained on one task as the starting point for another.
- **Transformer:** the neural network design behind BERT and GPT, built on self-attention.
