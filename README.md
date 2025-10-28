# 🧠 AI Resume Analyzer

The **AI Resume Analyzer** is an intelligent web-based application that evaluates and improves resumes using **Natural Language Processing (NLP)** and data-driven insights.  
It provides a comprehensive analysis of uploaded resumes, suggests improvements, and can generate optimized resume templates automatically.

---

## 🚀 Features

✅ **Resume Upload & Analysis**
- Supports PDF, DOCX, and TXT files.  
- Extracts text content automatically.  
- Evaluates word count, education, experience, and skills.  

✅ **NLP-Powered Insights**
- Uses **NLTK** for text processing.  
- Detects industry-specific keywords (Tech, Finance, Healthcare, Marketing).  
- Calculates an overall resume score out of 100.  

✅ **ATS Compatibility Score**
- Checks resume formatting and structure for Applicant Tracking Systems.  
- Identifies missing sections, contact info, and keyword density.  

✅ **Career Recommendations**
- Suggests possible career paths based on detected skills and experience.  
- Recommends next steps for professional growth.  

✅ **Resume Generation**
- Generates improved resume content automatically.  
- Provides multiple formatted templates (Modern, Traditional).  
- Offers tailored resumes for specific job descriptions.  

✅ **Interactive Frontend**
- Built with **HTML, CSS, JavaScript**, and **Bootstrap**.  
- Supports dark/light theme toggle and responsive UI.  
- Animated elements and modal-based feature previews.  

---

## 🧩 Tech Stack

**Frontend**
- HTML5, CSS3, JavaScript  
- Custom theme system with `design-system.css`, `custom-theme.css`, and dynamic `theme-switcher.js`  
- Responsive design with animated interactions (`features.js`, `app.js`)

**Backend**
- Python (Flask)
- NLTK (tokenization, stopwords, NLP analysis)
- PDFMiner & python-docx for file text extraction
- dotenv for environment configuration

---

## 🧠 How It Works

1. Upload your resume (PDF/DOCX/TXT).  
2. The system extracts and processes text using **NLP**.  
3. The resume is evaluated based on:
   - Skills
   - Education
   - Experience
   - Keyword density
   - Formatting  
4. The app generates:
   - A **score report**
   - **Keyword analysis**
   - **Career recommendations**
   - **ATS compatibility score**
5. Optionally, generate a **new optimized resume template**.

---

