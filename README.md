# Automated Information Extraction Using Fine-Tuned BERT

A hybrid NLP application that transforms unstructured text and documents into structured information using a fine-tuned BERT model, regular expressions and spaCy. Built with Python, PyTorch, Hugging Face Transformers and Streamlit as an NLP lab assessment project.

## Features

- Named Entity Recognition (NER): people, organizations, locations and miscellaneous entities.
- Regex-based extraction of emails, Indian phone numbers, dates, URLs, percentages and monetary amounts.
- PDF, DOCX and TXT document uploads, along with manual text input.
- Color-coded entity highlighting using character offsets.
- Rule-based relationship extraction using spaCy dependency parsing.
- Resume parsing: candidate name, contact details, skills, education, experience mentions and profile links.
- Entity distribution charts, prediction confidence and extraction-source information.
- Structured JSON and CSV exports.
- GPU-accelerated inference when CUDA is available, with CPU fallback.

## System Architecture

```mermaid
flowchart TD
    A[Text / PDF / DOCX / TXT] --> B[Document processing and text cleaning]
    B --> C[Fine-tuned BERT NER]
    B --> D[Regex extraction]
    C --> E[Entity integration and overlap resolution]
    D --> E
    B --> F[spaCy dependency parsing]
    E --> G[Relationship extraction]
    F --> G
    E --> H[Resume parsing]
    B --> H
    E --> I[Streamlit dashboard]
    G --> I
    H --> I
    I --> J[Highlighted text / Analytics / CSV / JSON]
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.10 | Application development |
| PyTorch | Model training and inference |
| Hugging Face Transformers | BERT fine-tuning and token classification |
| Hugging Face Datasets | Dataset loading and preprocessing |
| Seqeval | Entity-level evaluation |
| spaCy | POS tagging, dependency parsing and lemmatization |
| Regular expressions | Pattern-based information extraction |
| Dateparser | Date normalization |
| PyMuPDF / python-docx | Document text extraction |
| Pandas / Matplotlib | Data analysis and visualization |
| Streamlit | Interactive web application |
| Git LFS | Storage of large model weights |

## Dataset and Model Training

The general-purpose NER model is based on `bert-base-cased` and fine-tuned on the [CoNLL-2003 dataset](https://huggingface.co/datasets/lhoestq/conll2003).

| Split | Sentences |
|---|---:|
| Training | 14,041 |
| Validation | 3,250 |
| Test | 3,453 |

The model uses BIO tagging (`B-PER`, `I-PER`, `B-ORG`, `I-ORG`, `B-LOC`, `I-LOC`, `B-MISC`, `I-MISC`, `O`). WordPiece subwords are aligned with the original word labels; continuation subwords and special tokens are ignored during loss calculation using `-100`. First-subword aggregation is used during inference to reconstruct complete words and entities.

Training was performed for three epochs using an NVIDIA GeForce RTX 4050 GPU. The training notebook contains preprocessing, fine-tuning and evaluation steps.

## Model Performance

Measured results from the original CoNLL-2003 test evaluation:

| Metric | Result |
|---|---:|
| Precision | 90.78% |
| Recall | 92.05% |
| Entity-level F1-score | **91.41%** |
| Token-level accuracy | 98.29% |
| Evaluation loss | 0.12498 |
| Evaluation runtime | 8.56 seconds |
| Training epochs | 3 |

Entity-level F1 is the primary metric because token accuracy can be inflated by the large number of non-entity (`O`) tokens. These results apply to the BERT NER model only, not to the complete hybrid system, relationship extractor or resume parser.

## Project Structure

```text
bert-information-extraction/
├── models/
│   └── bert_ner/              # Fine-tuned model and tokenizer
├── notebooks/
│   └── bert_training.ipynb     # Training and evaluation
├── modules/
│   ├── __init__.py
│   ├── regex_extractor.py
│   ├── document_processor.py
│   ├── highlighter.py
│   ├── relationship_extractor.py
│   └── resume_extractor.py
├── extractor.py               # Hybrid extraction pipeline
├── app.py                     # Streamlit frontend
├── requirements.txt
├── .gitattributes             # Git LFS configuration
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

Install [Git LFS](https://git-lfs.com/) before cloning so the trained model weights can be downloaded. Replace `YOUR_USERNAME` with the repository owner's GitHub username.

```bash
git lfs install
git clone https://github.com/YOUR_USERNAME/bert-information-extraction.git
cd bert-information-extraction
git lfs pull
```

### 2. Create a virtual environment

Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
python -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### 4. Optional: Enable NVIDIA GPU acceleration

The development environment uses Python 3.10 and PyTorch 2.8.0 with CUDA 12.8. On a compatible Windows/Linux NVIDIA system, install the CUDA-enabled build if needed:

```bash
python -m pip install --upgrade --force-reinstall torch==2.8.0 --index-url https://download.pytorch.org/whl/cu128
```

Verify GPU availability:

```bash
python -c "import torch; print(torch.__version__); print(torch.cuda.is_available())"
```

A compatible NVIDIA driver is required; a separate CUDA Toolkit installation is not needed for the prebuilt PyTorch wheel. CPU inference is also supported.

### 5. Run the application

```bash
python -m streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

The saved model should be present in `models/bert_ner/`. If the weights are missing, run `git lfs pull` or train and save the model using the notebook. Retraining is not required when the saved model is available.

## Usage

1. Select **General Document** or **Resume Analysis** in the sidebar.
2. Enter text or upload a PDF, DOCX or TXT file.
3. Optionally enable relationship extraction.
4. Click **Analyze Document**.
5. Explore highlighted text, extracted entities, relationships, analytics and the resume profile.
6. Download the results as CSV or JSON.

### Example

Input (fictional demonstration text):

```text
Aarav Mehta works at Microsoft in Mumbai. His email is aarav@example.com.
He joined on 25/11/2026.
```

Illustrative structured entity output (actual BERT predictions may vary):

```json
{
  "PERSON": ["Aarav Mehta"],
  "ORGANIZATION": ["Microsoft"],
  "LOCATION": ["Mumbai"],
  "MISCELLANEOUS": [],
  "EMAIL": ["aarav@example.com"],
  "PHONE": [],
  "DATE": ["2026-11-25"],
  "URL": [],
  "PERCENTAGE": [],
  "MONEY": []
}
```

Example relationship: `Aarav Mehta → work at → Microsoft`.

## Limitations

- BERT was trained on English news text, so performance may vary on resumes and other document domains.
- Regex extraction supports selected patterns rather than every international phone or date format.
- Scanned PDFs require OCR, which is not included in the current design.
- Relationship extraction uses grammatical rules and may miss complex, passive or implicit relationships.
- Resume fields are inferred using heuristics and skill dictionaries; they are not verified candidate facts.
- Prediction confidence is not equivalent to measured accuracy.

## Future Enhancements

- Fine-tune a separate BERT model on annotated resume data for skills, degrees, designations and experience.
- Add OCR support for scanned documents.
- Improve relationship extraction through supervised relation classification and coreference resolution.
- Evaluate the full hybrid pipeline on manually annotated documents.
- Add multilingual support and deploy the application online.

## References

- [BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding](https://arxiv.org/abs/1810.04805)
- [CoNLL-2003 shared task paper](https://aclanthology.org/W03-0419/)
- [Hugging Face token classification tutorial](https://huggingface.co/docs/transformers/en/tasks/token_classification)
- [spaCy documentation](https://spacy.io/usage)
- [Streamlit documentation](https://docs.streamlit.io/)
- [PyTorch documentation](https://pytorch.org/docs/stable/index.html)

---

Developed as an NLP lab assessment project demonstrating transfer learning, named entity recognition, regular expressions, dependency parsing and automated information extraction.
