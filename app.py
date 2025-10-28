import os
import json
import uuid
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from werkzeug.utils import secure_filename
import nltk
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
import re
import docx
from pdfminer.high_level import extract_text
import openai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure OpenAI API
openai.api_key = os.getenv("OPENAI_API_KEY")

# Download NLTK resources
nltk.download('punkt')
nltk.download('punkt_tab')
nltk.download('stopwords')

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "default_secret_key")
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
app.config['ALLOWED_EXTENSIONS'] = {'pdf', 'docx', 'txt'}

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def extract_text_from_pdf(pdf_path):
    return extract_text(pdf_path)

def extract_text_from_docx(docx_path):
    doc = docx.Document(docx_path)
    full_text = []
    for para in doc.paragraphs:
        full_text.append(para.text)
    return '\n'.join(full_text)

def extract_text_from_file(file_path):
    file_extension = file_path.split('.')[-1].lower()
    
    if file_extension == 'pdf':
        return extract_text_from_pdf(file_path)
    elif file_extension == 'docx':
        return extract_text_from_docx(file_path)
    elif file_extension == 'txt':
        with open(file_path, 'r', encoding='utf-8') as file:
            return file.read()
    else:
        return None

def extract_industry_keywords(text, industry=None):
    """Extract industry-specific keywords from resume"""
    # Industry-specific keywords dictionaries
    industry_keywords = {
        "tech": [
            "algorithm", "api", "automation", "backend", "cloud", "coding", "database", 
            "devops", "frontend", "full-stack", "infrastructure", "microservices", 
            "optimization", "scalability", "software architecture", "testing", "ui/ux"
        ],
        "finance": [
            "accounting", "analysis", "audit", "banking", "budget", "compliance", 
            "financial modeling", "forecasting", "investment", "portfolio", "risk management", 
            "trading", "valuation", "venture capital"
        ],
        "healthcare": [
            "clinical", "diagnosis", "electronic health records", "healthcare", "medical", 
            "patient care", "pharmaceutical", "research", "treatment"
        ],
        "marketing": [
            "advertising", "analytics", "brand", "campaign", "content", "conversion", 
            "digital marketing", "engagement", "growth", "market research", "seo", 
            "social media", "strategy"
        ]
    }
    
    # Detect industry if not provided
    if not industry:
        # Count keywords from each industry
        industry_counts = {}
        for ind, keywords in industry_keywords.items():
            count = sum(1 for keyword in keywords if keyword.lower() in text.lower())
            industry_counts[ind] = count
        
        # Determine the most likely industry
        if any(industry_counts.values()):
            industry = max(industry_counts, key=industry_counts.get)
        else:
            industry = "tech"  # Default to tech if no industry detected
    
    # Extract keywords for the detected/provided industry
    found_keywords = []
    for keyword in industry_keywords.get(industry, industry_keywords["tech"]):
        if re.search(r'\b' + re.escape(keyword) + r'\b', text.lower()):
            found_keywords.append(keyword)
    
    return {
        "detected_industry": industry,
        "industry_keywords": found_keywords,
        "missing_keywords": [k for k in industry_keywords.get(industry, industry_keywords["tech"]) if k not in found_keywords],
        "keyword_density": len(found_keywords) / len(industry_keywords.get(industry, industry_keywords["tech"])) * 100
    }

def generate_career_path_recommendations(skills, experience_years, education):
    """Generate career path recommendations based on resume analysis"""
    career_paths = []
    
    # Tech career paths
    tech_skills = ["python", "java", "javascript", "html", "css", "react", "angular", 
                  "node.js", "sql", "nosql", "aws", "azure", "docker"]
    data_skills = ["python", "machine learning", "data analysis", "tensorflow", 
                  "pytorch", "nlp", "computer vision", "data science"]
    
    # Calculate skill matches for different paths
    tech_match = sum(1 for skill in tech_skills if skill in skills) / len(tech_skills) * 100
    data_match = sum(1 for skill in data_skills if skill in skills) / len(data_skills) * 100
    
    # Generate recommendations based on skills and experience
    if tech_match > 30:
        if experience_years < 2:
            career_paths.append({
                "title": "Junior Software Developer",
                "match_percentage": tech_match,
                "next_steps": ["Build a portfolio of projects", "Learn a framework like React or Django", 
                              "Contribute to open source projects"]
            })
        elif experience_years < 5:
            career_paths.append({
                "title": "Mid-level Software Engineer",
                "match_percentage": tech_match,
                "next_steps": ["Specialize in a specific technology stack", "Take on leadership in small projects", 
                              "Develop system design skills"]
            })
        else:
            career_paths.append({
                "title": "Senior Software Engineer / Tech Lead",
                "match_percentage": tech_match,
                "next_steps": ["Develop mentorship skills", "Learn about architecture patterns", 
                              "Consider management or specialized technical paths"]
            })
    
    if data_match > 30:
        if experience_years < 2:
            career_paths.append({
                "title": "Junior Data Analyst",
                "match_percentage": data_match,
                "next_steps": ["Strengthen statistical knowledge", "Learn data visualization tools", 
                              "Practice with real-world datasets"]
            })
        elif experience_years < 5:
            career_paths.append({
                "title": "Data Scientist",
                "match_percentage": data_match,
                "next_steps": ["Develop expertise in machine learning models", "Learn about big data technologies", 
                              "Contribute to research or applied projects"]
            })
        else:
            career_paths.append({
                "title": "Senior Data Scientist / ML Engineer",
                "match_percentage": data_match,
                "next_steps": ["Develop specialized expertise in a domain", "Learn about MLOps", 
                              "Consider research or leadership positions"]
            })
    
    # Add general recommendations if no specific path matches well
    if not career_paths:
        career_paths.append({
            "title": "Career Transition to Tech",
            "match_percentage": max(tech_match, data_match),
            "next_steps": ["Identify transferable skills", "Take online courses in programming fundamentals", 
                          "Build projects to demonstrate abilities"]
        })
    
    return career_paths

# Update the analyze_resume function to include the new features
def analyze_resume(text):
    # Basic metrics
    word_count = len(word_tokenize(text))
    
    # Remove stopwords
    stop_words = set(stopwords.words('english'))
    tokens = word_tokenize(text.lower())
    filtered_tokens = [word for word in tokens if word.isalnum() and word not in stop_words]
    
    # Common skills to look for
    common_skills = [
        "python", "java", "javascript", "html", "css", "react", "angular", "vue", 
        "node.js", "express", "django", "flask", "sql", "nosql", "mongodb", 
        "postgresql", "mysql", "aws", "azure", "gcp", "docker", "kubernetes", 
        "ci/cd", "git", "agile", "scrum", "machine learning", "data analysis", 
        "tensorflow", "pytorch", "nlp", "computer vision", "data science"
    ]
    
    # Look for skills in the text
    skills_found = []
    for skill in common_skills:
        if re.search(r'\b' + re.escape(skill) + r'\b', text.lower()):
            skills_found.append(skill)
    
    # Check for education keywords
    education_keywords = ["bachelor", "master", "phd", "degree", "university", "college", "diploma"]
    has_education = any(keyword in text.lower() for keyword in education_keywords)
    
    # Check for experience
    experience_pattern = re.compile(r'\b(\d+)\s*(?:years?|yrs?)\b', re.IGNORECASE)
    experience_matches = experience_pattern.findall(text.lower())
    years_experience = sum(int(year) for year in experience_matches) if experience_matches else 0
    
    # Calculate score (simple version)
    score = 0
    
    # Score based on word count (10 points max)
    if word_count > 300:
        score += 10
    else:
        score += (word_count / 300) * 10
    
    # Score based on skills (40 points max)
    skill_score = min(len(skills_found) * 5, 40)
    score += skill_score
    
    # Score based on education (20 points max)
    if has_education:
        score += 20
    
    # Score based on experience (30 points max)
    experience_score = min(years_experience * 5, 30)
    score += experience_score
    
    # Normalize score to 100
    final_score = min(score, 100)
    
    # Get industry keywords
    industry_analysis = extract_industry_keywords(text)
    
    # Generate career path recommendations
    career_recommendations = generate_career_path_recommendations(skills_found, years_experience, has_education)
    
    # Calculate ATS compatibility score (Applicant Tracking System)
    ats_score = calculate_ats_compatibility(text, skills_found, has_education, years_experience)
    
    return {
        "score": final_score,
        "word_count": word_count,
        "skills": skills_found,
        "has_education": has_education,
        "years_experience": years_experience,
        "feedback": generate_feedback(final_score, skills_found, has_education, years_experience),
        "industry_analysis": industry_analysis,
        "career_recommendations": career_recommendations,
        "ats_compatibility": ats_score,
        "radar_data": {
            "skills": min(len(skills_found) * 10, 100),
            "education": 100 if has_education else 30,
            "experience": min(years_experience * 15, 100),
            "keywords": industry_analysis["keyword_density"],
            "ats": ats_score
        }
    }

def calculate_ats_compatibility(text, skills, has_education, years_experience):
    """Calculate compatibility with Applicant Tracking Systems"""
    score = 0
    
    # Check for proper formatting
    has_sections = any(section in text.lower() for section in 
                      ["experience", "education", "skills", "summary", "objective"])
    if has_sections:
        score += 20
    
    # Check for contact information
    has_contact = any(contact in text.lower() for contact in 
                     ["email", "phone", "linkedin", "@", ".com"])
    if has_contact:
        score += 10
    
    # Check for skills density
    if len(skills) >= 7:
        score += 25
    elif len(skills) >= 4:
        score += 15
    elif len(skills) > 0:
        score += 5
    
    # Check for education
    if has_education:
        score += 20
    
    # Check for experience
    if years_experience >= 3:
        score += 25
    elif years_experience > 0:
        score += 15
    
    return score

def generate_feedback(score, skills, has_education, years_experience):
    feedback = []
    
    if score < 50:
        feedback.append("Your resume needs significant improvement.")
    elif score < 70:
        feedback.append("Your resume is average and could use some enhancement.")
    else:
        feedback.append("Your resume is strong, but there's always room for improvement.")
    
    if len(skills) < 5:
        feedback.append("Consider adding more relevant skills to your resume.")
    
    if not has_education:
        feedback.append("Add your educational background to strengthen your resume.")
    
    if years_experience < 2:
        feedback.append("Highlight any relevant experience, even if it's from internships or projects.")
    
    return feedback

# In the generate_improved_resume function, replace the OpenAI API call with a template-based approach

def generate_improved_resume(original_text, analysis):
    """Generate an improved resume without using OpenAI API"""
    
    # Extract basic information from the original text
    lines = original_text.split('\n')
    name = lines[0] if lines else "Your Name"
    
    # Create a template-based improved resume
    skills_section = ", ".join(analysis['skills']) if analysis['skills'] else "No skills detected"
    
    improved_resume = f"""# {name}

## Professional Summary
A dedicated professional with {analysis['years_experience'] if analysis['years_experience'] > 0 else 'relevant'} experience seeking to leverage skills in {skills_section} to contribute effectively to organizational goals.

## Skills
{skills_section}

## Experience
{original_text}

## Education
{"" if analysis['has_education'] else "Consider adding your educational background here."}

## Additional Improvements
- Use action verbs at the beginning of bullet points
- Quantify achievements where possible (e.g., "Increased sales by 20%")
- Tailor your resume for each job application
- Keep formatting consistent throughout
- Proofread carefully for errors
"""
    
    return improved_resume

# Also update the generate_resume_with_template function
def generate_resume_with_template(original_text, analysis, template_type):
    """Generate a resume with a specific template style without using OpenAI API"""
    
    # Extract basic information from the original text
    lines = original_text.split('\n')
    name = lines[0] if lines else "Your Name"
    
    # Create skills section
    skills_html = ""
    for skill in analysis['skills']:
        skills_html += f"<li>{skill}</li>"
    
    # Create different templates based on template_type
    if template_type == "modern":
        template_html = f"""
        <div style="font-family: 'Arial', sans-serif; max-width: 800px; margin: 0 auto; padding: 20px;">
            <div style="display: flex; justify-content: space-between;">
                <div style="width: 65%;">
                    <h1 style="color: #2c3e50; margin-bottom: 5px;">{name}</h1>
                    <p style="color: #7f8c8d; margin-top: 0;">Professional with {analysis['years_experience']} years of experience</p>
                    
                    <div style="margin-top: 20px;">
                        <h2 style="color: #3498db; border-bottom: 2px solid #3498db; padding-bottom: 5px;">Professional Summary</h2>
                        <p>A dedicated professional seeking to leverage skills and experience to contribute effectively to organizational goals.</p>
                    </div>
                    
                    <div style="margin-top: 20px;">
                        <h2 style="color: #3498db; border-bottom: 2px solid #3498db; padding-bottom: 5px;">Experience</h2>
                        <pre style="white-space: pre-wrap; font-family: 'Arial', sans-serif;">{original_text}</pre>
                    </div>
                </div>
                
                <div style="width: 30%; background-color: #f5f5f5; padding: 15px;">
                    <h2 style="color: #3498db; border-bottom: 2px solid #3498db; padding-bottom: 5px;">Skills</h2>
                    <ul>
                        {skills_html}
                    </ul>
                    
                    <h2 style="color: #3498db; border-bottom: 2px solid #3498db; padding-bottom: 5px; margin-top: 20px;">Education</h2>
                    <p>{"Your education details" if analysis['has_education'] else "Add your education details here"}</p>
                    
                    <h2 style="color: #3498db; border-bottom: 2px solid #3498db; padding-bottom: 5px; margin-top: 20px;">Contact</h2>
                    <p>Email: your.email@example.com</p>
                    <p>Phone: (123) 456-7890</p>
                </div>
            </div>
        </div>
        """
    elif template_type == "traditional":
        template_html = f"""
        <div style="font-family: 'Times New Roman', serif; max-width: 800px; margin: 0 auto; padding: 20px;">
            <h1 style="text-align: center; margin-bottom: 5px;">{name}</h1>
            <p style="text-align: center; margin-top: 0;">Email: your.email@example.com | Phone: (123) 456-7890</p>
            
            <div style="margin-top: 20px;">
                <h2 style="border-bottom: 1px solid #000; padding-bottom: 5px;">Professional Summary</h2>
                <p>A dedicated professional with {analysis['years_experience']} years of experience seeking to leverage skills and expertise.</p>
            </div>
            
            <div style="margin-top: 20px;">
                <h2 style="border-bottom: 1px solid #000; padding-bottom: 5px;">Skills</h2>
                <ul>
                    {skills_html}
                </ul>
            </div>
            
            <div style="margin-top: 20px;">
                <h2 style="border-bottom: 1px solid #000; padding-bottom: 5px;">Experience</h2>
                <pre style="white-space: pre-wrap; font-family: 'Times New Roman', serif;">{original_text}</pre>
            </div>
            
            <div style="margin-top: 20px;">
                <h2 style="border-bottom: 1px solid #000; padding-bottom: 5px;">Education</h2>
                <p>{"Your education details" if analysis['has_education'] else "Add your education details here"}</p>
            </div>
        </div>
        """
    else:  # Default to a simple template
        template_html = f"""
        <div style="font-family: 'Arial', sans-serif; max-width: 800px; margin: 0 auto; padding: 20px;">
            <h1>{name}</h1>
            <p>Professional with {analysis['years_experience']} years of experience</p>
            
            <h2>Skills</h2>
            <ul>
                {skills_html}
            </ul>
            
            <h2>Experience</h2>
            <pre style="white-space: pre-wrap; font-family: 'Arial', sans-serif;">{original_text}</pre>
            
            <h2>Education</h2>
            <p>{"Your education details" if analysis['has_education'] else "Add your education details here"}</p>
        </div>
        """
    
    return template_html

# Update the generate_tailored_resume function
def generate_tailored_resume(resume_text, job_description, matched_skills, missing_skills):
    """Generate a resume tailored to the job description without using OpenAI API"""
    
    # Extract basic information from the original text
    lines = resume_text.split('\n')
    name = lines[0] if lines else "Your Name"
    
    # Create a tailored resume with emphasis on matched skills
    matched_skills_text = ", ".join(matched_skills)
    missing_skills_text = ", ".join(missing_skills)
    
    tailored_resume = f"""# {name} - Tailored Resume

## Professional Summary
A dedicated professional with relevant experience seeking to leverage skills in {matched_skills_text} to excel in this role.

## Skills Relevant to This Position
- {matched_skills_text}

## Skills to Emphasize or Develop
- {missing_skills_text}

## Original Resume Content
{resume_text}

## Tailoring Suggestions
1. Highlight experiences related to: {matched_skills_text}
2. Consider adding or emphasizing: {missing_skills_text}
3. Use keywords from the job description throughout your resume
4. Quantify achievements where possible
5. Customize your summary to match the job requirements
"""
    
    return tailored_resume

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload_file', methods=['POST'])
def upload_file():
    if 'resume' not in request.files:
        flash('No file part')
        return redirect(request.url)
    
    file = request.files['resume']
    
    if file.filename == '':
        flash('No selected file')
        return redirect(request.url)
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4()}_{filename}"
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(file_path)
        
        # Extract text from the file
        resume_text = extract_text_from_file(file_path)
        
        if resume_text:
            # Analyze the resume
            analysis = analyze_resume(resume_text)
            
            # Generate improved resume if score is below threshold
            improved_resume = None
            if analysis['score'] < 70:  # Threshold for "good" resume
                improved_resume = generate_improved_resume(resume_text, analysis)
            
            return render_template(
                'results.html', 
                analysis=analysis, 
                original_text=resume_text,
                improved_resume=improved_resume,
                radar_data=json.dumps(analysis['radar_data']),
                industry_analysis=analysis['industry_analysis'],
                career_recommendations=analysis['career_recommendations']
            )
        else:
            flash('Could not extract text from the file')
            return redirect(request.url)
    else:
        flash('File type not allowed')
        return redirect(request.url)

@app.route('/generate_template', methods=['POST'])
def generate_template():
    """Generate a resume with a specific template"""
    data = request.json
    original_text = data.get('original_text')
    
    # Debug the incoming data
    print("Received data:", data)
    
    # Handle the analysis data properly
    try:
        analysis = data.get('analysis')
        if isinstance(analysis, str):
            analysis = json.loads(analysis)
        
        template_type = data.get('template_type', 'modern')
        
        if not original_text or not analysis:
            return jsonify({"error": "Missing required data"}), 400
        
        # Generate resume with selected template
        template_resume = generate_resume_with_template(original_text, analysis, template_type)
        
        return jsonify({"template_resume": template_resume})
    except Exception as e:
        print(f"Error in generate_template: {str(e)}")
        return jsonify({"error": str(e), "template_resume": "Error generating template. Please try again."}), 500

@app.route('/job_compatibility', methods=['POST'])
def job_compatibility():
    data = request.json
    resume_text = data.get('resume_text')
    job_description = data.get('job_description')
    
    try:
        # Call your AI service to analyze compatibility
        compatibility_results = analyze_job_compatibility(resume_text, job_description)
        return jsonify(compatibility_results)
    except Exception as e:
        print(f"Error in job compatibility analysis: {str(e)}")
        return jsonify({"error": str(e)}), 500

def analyze_job_compatibility(resume_text, job_description):
    # This is where you would call your AI model to analyze compatibility
    # For now, let's create a simple mock response
    
    # In a real implementation, you would use AI to:
    # 1. Extract skills from the job description
    # 2. Compare with skills in the resume
    # 3. Analyze education requirements
    # 4. Analyze experience requirements
    # 5. Generate tailored suggestions
    
    # Example response structure
    return {
        "compatibility_score": 75,
        "matched_skills": ["Python", "JavaScript", "HTML", "CSS"],
        "missing_skills": ["React", "Node.js"],
        "has_required_education": True,
        "has_required_experience": True,
        "resume_years": 3,
        "required_years": 2,
        "suggestions": [
            "Add experience with React to your resume if you have it",
            "Highlight your JavaScript projects more prominently",
            "Mention specific achievements related to web development"
        ],
        "tailored_resume": resume_text  # In a real implementation, you would modify this
    }

if __name__ == '__main__':
    app.run(debug=True)