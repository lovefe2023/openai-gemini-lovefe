import os
from flask import Flask, request, render_template, redirect, url_for
from werkzeug.utils import secure_filename
import PyPDF2
import docx

UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'pdf', 'docx'}

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def extract_text_from_pdf(filepath):
    text = ""
    with open(filepath, 'rb') as f:
        reader = PyPDF2.PdfReader(f)
        for page in reader.pages:
            text += page.extract_text()
    return text

def extract_text_from_docx(filepath):
    doc = docx.Document(filepath)
    text = ""
    for para in doc.paragraphs:
        text += para.text + '\n'
    return text

def analyze_resume(text, requirements):
    score = 0
    # Simple keyword matching for scoring
    for req in requirements.split(','):
        if req.strip().lower() in text.lower():
            score += 1
    return score

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        if 'resumes' not in request.files:
            return redirect(request.url)

        files = request.files.getlist('resumes')
        job_requirements = request.form.get('requirements')

        results = []

        for file in files:
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)

                text = ""
                if filename.endswith('.pdf'):
                    text = extract_text_from_pdf(filepath)
                elif filename.endswith('.docx'):
                    text = extract_text_from_docx(filepath)

                score = analyze_resume(text, job_requirements)
                results.append({'filename': filename, 'score': score})

        # Sort results by score in descending order
        results.sort(key=lambda x: x['score'], reverse=True)

        return render_template('index.html', results=results, requirements=job_requirements)

    return render_template('index.html', results=None)

if __name__ == '__main__':
    app.run(debug=True)
