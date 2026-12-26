# AI Interviewer 🎯

**An AI-powered interview preparation platform that helps candidates practice interviews, evaluate their performance, and identify areas for improvement.**

AI Interviewer provides an interactive interview experience where candidates can prepare for job-specific interviews and receive personalized feedback to improve their interview skills.

---

## 🚀 Project Overview

Preparing for job interviews can be challenging, especially when candidates lack access to realistic interview practice and meaningful feedback.

AI Interviewer aims to make interview preparation more accessible through an AI-driven platform that helps candidates practice, evaluate their answers, and understand where they can improve.

## ✨ Key Features

- **Resume Analysis:** Upload your resume for analysis before starting an interview.
- **Job-Specific Interviews:** Practice interviews based on your target job role.
- **Text-Based Interviews:** Interact with the AI interviewer through a chat interface.
- **Video-Based Interviews:** Experience interviews with an AI video avatar.
- **Answer Evaluation:** Receive feedback on your individual interview answers.
- **Performance Scorecard:** Review your interview performance and overall score.
- **Skill Gap Analysis:** Identify skills that may be missing from your resume.
- **Project Recommendations:** Get a project recommendation to help improve your skills.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python 3 | Primary application and backend logic |
| HTML | Landing page, navigation, dashboard components, FAQs, and video iframe markup |
| CSS | Custom styling, responsive layouts, and UI design |
| SQL | Database queries and user authentication |
| SQLite | Database for storing and managing user information |
| Streamlit | Python-based application interface |

### Python Files

| File | Responsibility |
|---|---|
| `app.py` | Main application, interface, and navigation |
| `ai_helpers.py` | AI-related helper functionality |
| `auth.py` | User authentication and database operations |
| `avatar.py` | AI avatar-related functionality |
| `utils.py` | Common application utilities |

### Database

- **Database:** SQLite
- **Database file:** `users.db`
- **Purpose:** User authentication and database operations.

### Development Environment

- **Python version:** Python 3
- **Local virtual environment:** Python 3.13.5

## 📂 Project Structure

```text
AI_Interview_Project/
│
├── app.py
├── ai_helpers.py
├── auth.py
├── avatar.py
├── utils.py
│
├── users.db
├── requirements.txt
├── .gitignore
├── .streamlit/
│   └── config.toml
│
└── README.md
```

*Note: Update this structure if your actual repository contains additional folders or files.*

## ⚙️ Installation and Setup

Follow these steps to run the project locally.

### 1. Clone the Repository

```bash
git clone https://github.com/Nikeshpatel04/Ai-Interviewer.git
```

### 2. Navigate to the Project Directory

```bash
cd Ai-Interviewer
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

### 4. Activate the Virtual Environment

For Windows:

```bash
.venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure API Credentials

Configure the API credentials required by the application using environment variables or the configuration method already implemented in the project.

**Important:** Never upload API keys, passwords, or other sensitive credentials to GitHub.

### 7. Run the Application

```bash
streamlit run app.py
```

The application will be available locally at:

```text
http://localhost:8501
```

## 🔐 Security

- Keep API credentials private.
- Do not commit `.env` files or sensitive configuration files.
- Keep your virtual environment out of version control.
- Never expose database credentials or authentication secrets.

## 🎯 Project Objective

The objective of AI Interviewer is to provide an accessible and interactive interview preparation experience using AI. It helps candidates practice answering questions, understand their performance, identify skill gaps, and prepare more effectively for job opportunities.

## 👨‍💻 Author

**Nikesh Patel**

GitHub: [@Nikeshpatel04](https://github.com/Nikeshpatel04)

---

⭐ If you find this project useful, consider giving the repository a star!