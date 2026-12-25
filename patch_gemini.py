import re

with open('gemini_service.py', 'r') as f:
    content = f.read()

groq_imports = """
import requests

GROQ_MODELS = [
    "llama-3.1-8b-instant",
    "llama-3.3-70b-versatile",
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b",
    "qwen/qwen3-32b",
    "qwen/qwen3.6-27b"
]

def call_groq_with_fallback(prompt, system_prompt="You are an expert career counselor. Output ONLY valid JSON."):
    api_key = os.environ.get("GROQ_API_KEY", os.environ.get("OPENROUTER_API_KEY", "fake-key"))
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    for model in GROQ_MODELS:
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ]
        }
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=15)
            if response.status_code == 200:
                content = response.json()["choices"][0]["message"]["content"]
                content = content.replace('```json', '').replace('```', '').strip()
                return json.loads(content)
            else:
                print(f"Model {model} failed: {response.status_code}")
        except Exception as e:
            print(f"Model {model} error: {e}")
            
    raise Exception("All Groq fallback models failed.")

"""

new_func = """def generate_version_comparison(old_resume_text, old_analysis_json, new_resume_text):
    \"\"\"Generates a contextual comparison using Groq AI with fallbacks. If it's a good update, generates a new review.\"\"\"
    system_prompt = "You are a strict but encouraging career coach evaluating a revised draft of a candidate's resume. Output ONLY valid JSON."
    
    analysis_prompt = f\"\"\"
    Old Resume Extract:
    {old_resume_text}
    
    Old AI Advice (JSON):
    {old_analysis_json}
    
    New Revised Resume Extract:
    {new_resume_text}
    
    Compare the new resume against the old resume and the old AI advice to see if the user applied the recommended changes.
    Are the updates good enough to be considered a proper improvement?
    Provide a comprehensive analysis in valid JSON format with exactly these keys:
    1. "is_good": Boolean (true if they properly applied the feedback and made a good update, false if they missed a lot or made trivial changes).
    2. "applied_feedback": List of strings (praising what they fixed based on the old advice).
    3. "ignored_feedback": List of strings (calling out what they missed or failed to fix).
    4. "score_change": String (e.g., "+15", "-5", "No Change").
    5. "new_skill_score": Integer (out of 100).
    6. "next_steps": List of strings (new actionable roadmap steps).
    \"\"\"
    
    try:
        comparison_result = call_groq_with_fallback(analysis_prompt, system_prompt)
        
        if comparison_result.get("is_good", False):
            # It's good! Ask Groq for a new review.
            new_review_prompt = f\"\"\"
            You are an expert career counselor and tech recruiter. Analyze the following updated candidate resume:
            Resume Extract: {new_resume_text}
            
            Provide a comprehensive analysis in valid JSON format with exactly these keys:
            1. "roadmap": A 3-step actionable plan (list of strings).
            2. "skill_score": An integer out of 100 based on market demand for these skills.
            3. "skills_to_improve": A list of objects, each containing:
               - "skill": The name of a skill they need to learn or improve.
               - "learning_links": A list of 2-3 real URLs (e.g., YouTube search links, freeCodeCamp, or official docs) to learn it.
            4. "internship_recommended": Boolean (true if skill_score is 70 or above).
            5. "portfolio_design_rating": A string rating (e.g., "6/10") judging the resume's structural/visual appeal.
            6. "portfolio_suggestions": A list of website URLs (like Novoresume, Canva, GitHub Pages) to build a better looking portfolio.
            7. "why_not_hired": A blunt, constructive 2-paragraph analysis on gaps in their profile and why they might be failing interviews.
            \"\"\"
            new_review = call_groq_with_fallback(new_review_prompt, system_prompt)
            new_review['is_good'] = True
            new_review['score_change'] = comparison_result.get('score_change', '+0')
            return new_review
        else:
            # Not good enough, just return the comparison
            comparison_result['is_good'] = False
            return comparison_result
            
    except Exception as e:
        print(f"Error in Groq comparison: {e}")
        return {
            "score_change": "No Change",
            "new_skill_score": 0,
            "applied_feedback": ["Error analyzing update."],
            "ignored_feedback": ["Could not reach AI models."],
            "next_steps": ["Please try again."],
            "is_good": False
        }
"""

# Replace the old generate_version_comparison
old_func_pattern = r'def generate_version_comparison\(.*?\):.*?(?=\Z|\n\n\S)'
content = re.sub(r'def generate_version_comparison[\s\S]*', new_func, content)

# Add imports after dotenv
content = content.replace("load_dotenv()", "load_dotenv()\n" + groq_imports)

with open('gemini_service.py', 'w') as f:
    f.write(content)
