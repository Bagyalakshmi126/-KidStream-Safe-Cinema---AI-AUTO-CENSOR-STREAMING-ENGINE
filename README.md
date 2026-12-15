<img width="1299" height="492" alt="MovieHomepage" src="https://github.com/user-attachments/assets/248dbf33-215f-4d83-98fa-e02893b24dc7" />
[GitHub README.md](https://github.com/user-attachments/files/36388475/GitHub.README.md)
# AI-Powered Auto Censor Screening & Kids-Safe Platform

An automated multimodal content screening and age-certification pipeline that analyzes movies/videos across **speech, dialogue, and visual frames** to flag profanity, toxicity, violence, and sensitive objects, generate censor cut lists and certification reports, and provide a **Kids-Safe Streamlit playback experience**.

---
<img width="1348" height="613" alt="movie5" src="https://github.com/user-attachments/assets/e22d8a36-ea71-4eea-8863-ed35578da322" />
<img width="1366" height="589" alt="movie6" src="https://github.com/user-attachments/assets/23da0f18-5fc1-4d96-9a1d-1c58ee047b64" />
<img width="1366" height="463" alt="Screenshot (182)" src="https://github.com/user-attachments/assets/075926d2-248a-48d4-a441-f45d0a6f2c59" />
<img width="1270" height="596" alt="Screenshot (181)" src="https://github.com/user-attachments/assets/80e9a759-4da2-4951-aca9-9cb527de0023" />


## Demo video


https://drive.google.com/file/d/15tGg5qEyXmTqBTVSMdP6EkZpJn61zRrR/view?usp=drive_link

## Key Features

- **Speech-to-Text Transcription:** Extracts audio from video files and generates time-aligned transcripts for dialogue analysis.
- **Profanity & Toxicity Detection:** Identifies inappropriate language and toxic dialogue segments with timestamped scoring (`flagged_words`, `scored_words`).
- **Visual Frame Sampling & Object/Violence Screening:** Samples video frames and runs deep learning detection (`YOLOv8` / vision models) to detect restricted objects and violent scenes.
- **Automated Cut-List & Certification Engine:** Aggregates audio, text, and visual detections into structured JSON/PDF certification reports (`certification_report`, `cut_list`, `playback_manifest`).
- **Interactive Streamlit Applications:**
  - `app.py` — Main screening, analysis, and certification dashboard.
  - `kids_player_app.py` — Kid-friendly playback interface that automatically skips or mutes flagged segments based on the generated playback manifest.

---

## Project Structure

```text
AI-Powered Auto Censor Screening & Kids-Safe/
├── app.py                        # Main Streamlit screening & certification app
├── kids_player_app.py            # Kids-Safe Streamlit video player
├── movie.ipynb                   # Pipeline experimentation & analysis notebook
├── yolov8n.pt                    # YOLOv8 object detection weights
├── .env                          # Environment configuration (excluded from Git)
├── downloads/                    # Input video files
├── sampled_frames_*/             # Extracted video frames for vision screening
├── reedit_frames_*/              # Processed/censored output frames
├── flagged_words_*.json          # Flagged profanity/toxicity logs
├── scored_words_*.json           # Toxicity scoring outputs
├── vision_detections_*.json      # Visual detection results
├── cut_list_*.json               # Timestamped censor cut list
├── playback_manifest_*.json      # Safe playback manifest for Kids Player
├── certification_report_*.json   # Final movie certification summary
└── README.md                     # Project documentation
```

---

## Local Setup & Installation (VS Code)

### 1. Clone the Repository
```bash
git clone <your-repository-url>
cd "AI-Powered Auto Censor Screening & Kids-Safe"
```

### 2. Activate Virtual Environment
In the **VS Code Terminal** (PowerShell):
```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies
```powershell
pip install -r requirements.txt
```
*(If `requirements.txt` is not generated yet, ensure `streamlit`, `torch`, `ultralytics`, `opencv-python`, `python-dotenv`, `pandas`, and `scikit-learn` are installed.)*

### 4. Configure Environment Variables
Create a `.env` file in the root directory (do **not** commit `.env` to GitHub):
```env
# Optional cloud/database configuration
AWS_REGION=ap-south-1
AWS_S3_BUCKET=your-s3-bucket-name
AWS_ACCESS_KEY_ID=your-access-key
AWS_SECRET_ACCESS_KEY=your-secret-key

MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your-password
MYSQL_DB=censor_pipeline
```

### 5. Run the Streamlit Apps Locally
Run the main screening dashboard:
```powershell
streamlit run app.py
```

Run the Kids-Safe video player:
```powershell
streamlit run kids_player_app.py
```

---

## Project Evaluation Metrics

The system is evaluated across **Model**, **System**, and **Engineering** dimensions:

### 1. Model Metrics
| Component | Metrics | Purpose |
| :--- | :--- | :--- |
| **Speech-to-Text** | Word Error Rate (WER) | Measures transcription accuracy against reference spoken transcripts |
| **Profanity / Toxicity** | Precision, Recall, F1-Score | Evaluates detection accuracy and balance between false alarms and missed profanity |
| **Violence Classification** | Accuracy, F1-Score, ROC-AUC | Measures overall scene classification correctness and threshold separation |
| **Object Detection** | mAP@0.5, Precision, Recall | Evaluates bounding-box detection accuracy at IoU $\ge 0.50$ |

### 2. System Metrics
- **Certificate Agreement with Human Rating:** Percentage match between automated age/censor ratings and reference human ratings on test movies.
- **False Positive Rate on Flagged Segments (After LLM Verification):** Reduction in false-positive flags after contextual verification.
- **Timestamp Accuracy:** Percentage of flagged cut/censor timestamps within $\pm 1$ second of ground-truth timestamps.
- **Processing Time per Hour of Movie:** Total end-to-end runtime required to process 1 hour of video content.

### 3. Engineering & Deliverable Metrics
- **Working Streamlit Applications:** Interactive local screening (`app.py`) and safe playback (`kids_player_app.py`) interfaces.
- **Code Quality & Modular Structure:** Separation of audio, text, vision, manifest generation, and UI modules with environment-based configuration.

---

## Security & Git Hygiene

Before pushing to GitHub, add a `.gitignore` file to prevent committing credentials, virtual environments, and large media files:
```gitignore
.env
.venv/
.venv312/
__pycache__/
*.mp4
*.mkv
*.avi
downloads/
frames_*/
sampled_frames_*/
reedit_frames_*/
```

---

## License

This project is developed for academic and research purposes.
