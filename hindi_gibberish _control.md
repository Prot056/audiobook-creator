
---

# The Definitive Hindi TTS Guide (Coqui)

### Stable Audio, Minimal Gibberish, Production-Oriented

This guide assumes:

* You are using **Coqui TTS (XTTS / VITS variants)**
* Hindi is the primary language
* You care about **listening experience**, not academic purity
* Occasional gibberish is unacceptable
* You are okay modifying text if audio quality improves

This is not “best practices”.
This is **what actually works**.

---

## 1. The Core Truth (Get This Straight First)

Hindi gibberish in Coqui is **not random** and **not a bug**.

It is caused by:

* Weak Hindi phoneme coverage
* Mixed-quality multilingual training data
* Alignment collapse under long or complex input

Your job is **not** to make Hindi “correct”.
Your job is to make Hindi **easy for the model**.

Audio quality > textual purity. Always.

---

## 2. Absolute Input Rules (No Exceptions)

### 2.1 Script Rule

* Primary script: **Devanagari**
* Default assumption: **pure Hindi**

Allowed (sparingly):

* Roman fallback for specific broken words

Disallowed:

* Hinglish sentences
* Random English words
* Emojis
* Fancy punctuation
* Markdown
* Copy-paste garbage

---

### 2.2 Vocabulary Rule

Prefer:

* Simple, spoken Hindi
* Modern usage
* Short words

Avoid:

* Sanskrit-heavy compounds
* Rare poetic constructions
* Excessive तत्सम words

Reason:
The model was not trained on poetry. It was trained on *average internet Hindi*.

---

## 3. Sentence Engineering (This Matters More Than the Model)

### 3.1 Hard Length Limit

**12–15 words per sentence. Maximum.**

Longer sentences dramatically increase:

* Attention drift
* Phoneme collapse
* End-of-sentence gibberish

Audiobooks also follow this rule internally. They just hide it well.

---

### 3.2 One Thought per Sentence

Do not stack clauses.

Bad:

> वह खिड़की के पास खड़ा होकर बीते हुए समय को याद कर रहा था।

Good:

> वह खिड़की के पास खड़ा था।
> वह बीते समय को याद कर रहा था।

More sentences = more stable alignment.

---

## 4. Hindi-Specific Fixes That Actually Work

These are ugly. They are effective. Choose effectiveness.

---

### 4.1 Break Dangerous Conjuncts (Very Important)

Some conjunct consonants frequently break TTS alignment.

Problematic:

* क्ष
* ज्ञ
* श्र
* त्र

Practical replacements:

* क्ष → क्श
* ज्ञ → ग्य

Example:

* ❌ क्षेत्र
* ✅ क्शेत्र

Yes, the spelling is “wrong”.
The audio is right. That’s the trade.

---

### 4.2 Remove Nukta Characters

Characters like:

* ज़ फ़ क़ ख़ ग़ ड़ ढ़

Replace with:

* ज फ क ख ग ड ढ

Example:

* ❌ ज़िंदगी
* ✅ जिंदगी

Nukta often maps to unstable or missing phonemes.

---

### 4.3 Control Halant (्)

Words with multiple halants often destabilize pronunciation.

If a word repeatedly breaks:

* Simplify it
* Split it
* Slightly distort spelling

Meaning survives. Audio improves.

---

## 5. Punctuation: What to Use and Why

### 5.1 Safe and Useful

* । (Danda)
* , (Comma)
* ? (Question mark)
* ! (Rarely)
* `...` (Three ASCII dots only)

Important note:
`...` works because it acts as a **prosodic pause hint**.
It gives the model time to breathe.

---

### 5.2 Rules for `...`

* Exactly three dots
* Maximum once per sentence
* Prefer sentence-ending pauses

Avoid:

* Unicode ellipsis `…`
* Long dot chains

---

### 5.3 Avoid Completely

* Em dashes
* Colons and semicolons
* Brackets
* Quotation marks
* Decorative punctuation

They add ambiguity without phonetic value.

---

## 6. Text Normalization Philosophy

The goal is not “clean text”.
The goal is **predictable phoneme flow**.

Good Hindi TTS input is:

* Boring
* Explicit
* Redundant if necessary
* Easy to pronounce

If you must choose:

> Awkward text > broken audio

---

## 7. Prosody and Sampling Discipline

Hindi TTS breaks when you give it too much freedom.

Principles:

* High randomness = expressive nonsense
* Low randomness = intelligible speech

Rules of thumb:

* Prefer deterministic generation
* One emotion per sentence
* Avoid exaggerated styles
* Let RVC or post-processing add personality

Base TTS should be stable, not dramatic.

---

## 8. Gibberish Detection Logic (Conceptual)

You should **expect** occasional failures and detect them.

Do not rely on “listening manually”.

---

### 8.1 Duration-Based Detection

Hindi speech has a predictable words-to-duration ratio.

Red flags:

* Audio far shorter than expected
* Audio far longer than expected
* Sudden silence mid-sentence

Large deviation = alignment failure.

---

### 8.2 Energy Pattern Analysis

Normal speech:

* Smooth loudness curve
* Regular syllabic rhythm

Gibberish:

* Sudden spikes
* Flat noisy segments
* Abrupt drops

Simple loudness or RMS checks catch most failures.

---

### 8.3 Spectral Instability

Gibberish often shows:

* Broken harmonic structure
* Excessive high-frequency noise
* Rapid formant shifts

You don’t need advanced DSP. Coarse checks are enough.

---

### 8.4 Linguistic Heuristics

Gibberish often sounds like:

* Repeated syllables
* Non-Hindi consonant clusters
* Fast, meaningless bursts

If it sounds like speech but conveys no language, discard.

---

### 8.5 Regeneration Is Normal

Industry reality:

* Generate twice
* Pick the cleaner output

This is not a hack.
This is how production systems survive.

---

## 9. The Realistic Hindi Audio Pipeline

A stable pipeline looks like this:

1. Raw Hindi text
2. Aggressive normalization
3. Sentence chunking
4. Conservative TTS generation
5. Gibberish detection
6. Regeneration if needed
7. Optional RVC voice conversion
8. Final mastering

Trying to solve everything at step 4 is a mistake.

---

## 10. Final, Honest Summary

* Coqui Hindi is **usable**, not perfect
* Gibberish is mostly input-induced
* Text engineering matters more than model choice
* Short sentences beat smart models
* Stability beats expressiveness
* RVC hides sins very well

If someone says:

> “Just tweak the model parameters”

They haven’t shipped Hindi audio at scale.

---

