import os
import json
import sqlite3
from datetime import date
from flask import Flask, render_template, request, redirect, url_for, send_file, flash
from utils.parsers import read_text_from_file, clean_text
from utils.textproc import composite_score, diff_skills
from utils.generators import make_bullets, make_cover_letter

APP_DB = 'jobapp.db'

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY','dev-secret')

# --- DB helpers ---

def db():
    conn = sqlite3.connect(APP_DB)
    conn.row_factory = sqlite3.Row
    return conn

with db() as conn:
    conn.executescript(open('schema.sql','r', encoding='utf-8').read())

# --- Routes ---

@app.route('/')
def index():
    return render_template('index.html')

@app.post('/analyze')
def analyze():
    resume_file = request.files['resume']
    job_text = clean_text(request.form.get('job_text'))
    company = request.form.get('company')
    role = request.form.get('role')
    source_url = request.form.get('source_url')

    resume_text = clean_text(read_text_from_file(resume_file))
    score = composite_score(resume_text, job_text)
    skills = diff_skills(resume_text, job_text)

    topics = [
        { 'topic': 'application tracking', 'action': 'building a lightweight SQLite tracker', 'impact': 'faster submissions' },
        { 'deliverable': 'cover letter drafts', 'tools': 'templating', 'goal': 'rapid iteration' },
        { 'process': 'resume tailoring', 'method': 'keyword alignment', 'metric': 'match rate', 'percent': 25 },
    ]
    bullets = make_bullets(topics)

    autofill = {
        'company': company,
        'role': role,
        'source_url': source_url,
        'score_percent': score['score']
    }

    with db() as conn:
        cur = conn.execute(
            'INSERT INTO applications (company, role, source_url, status, date_found) VALUES (?,?,?,?,?)',
            (company, role, source_url, 'Interested', date.today().isoformat())
        )
        app_id = cur.lastrowid
        conn.execute(
            'INSERT INTO job_docs (application_id, job_text, resume_text, score, skills_json, created_at) VALUES (?,?,?,?,?,?)',
            (app_id, job_text, resume_text, score['score'], json.dumps(skills), date.today().isoformat())
        )

    cover_ctx = {
        'your_name': os.environ.get('YOUR_NAME','Spencer Bird'),
        'your_city': os.environ.get('YOUR_CITY','Traverse City, MI'),
        'your_email': os.environ.get('YOUR_EMAIL','spencerbird.contact@gmail.com'),
        'your_phone': os.environ.get('YOUR_PHONE','(xxx) xxx-xxxx'),
        'company': company,
        'role': role,
        'three_themes': 'digital documentation, metadata, and analysis',
        'bullet_1': bullets[0],
        'bullet_2': bullets[1],
        'bullet_3': bullets[2],
        'company_needs': 'organized workflows and clear communication',
    }
    cover_letter = make_cover_letter(cover_ctx)

    return render_template(
        'analyze.html',
        score=score,
        skills=skills,
        bullets=bullets,
        cover_letter=cover_letter,
        autofill_json=json.dumps(autofill, indent=2),
        app_id=app_id
    )

@app.get('/analyze-existing/<int:app_id>')
def analyze_existing(app_id):
    with db() as conn:
        row = conn.execute('SELECT * FROM job_docs WHERE application_id=? ORDER BY id DESC LIMIT 1', (app_id,)).fetchone()
        if not row:
            flash('No analysis found for that application')
            return redirect(url_for('tracker'))
        score = {'score': row['score'], 'tfidf': 0, 'boost': 0}
        skills = json.loads(row['skills_json'])
        bullets = make_bullets([
            { 'topic': 'records management', 'action': 'streamlining intake', 'impact': 'faster retrieval' },
            { 'deliverable': 'finding aids', 'tools': 'metadata schemas', 'goal': 'accessibility' },
            { 'process': 'QA documentation', 'method': 'templating', 'metric': 'consistency', 'percent': 30 },
        ])
        cover_letter = make_cover_letter({
            'your_name': os.environ.get('YOUR_NAME','Spencer Bird'),
            'your_city': os.environ.get('YOUR_CITY','Traverse City, MI'),
            'your_email': os.environ.get('YOUR_EMAIL','spencerbird.contact@gmail.com'),
            'your_phone': os.environ.get('YOUR_PHONE','(xxx) xxx-xxxx'),
            'company': '—',
            'role': '—',
            'three_themes': 'documentation, analysis, and process improvement',
            'bullet_1': bullets[0],
            'bullet_2': bullets[1],
            'bullet_3': bullets[2],
            'company_needs': 'documentation throughput',
        })
        return render_template('analyze.html', score=score, skills=skills, bullets=bullets, cover_letter=cover_letter, autofill_json='{}', app_id=app_id)

@app.route('/cover-letter/<int:app_id>', methods=['GET','POST'])
def cover_letter(app_id):
    if request.method == 'POST':
        letter = request.form.get('letter','')
        # Persist as a job_doc revision (simple approach)
        with db() as conn:
            conn.execute('UPDATE job_docs SET job_text = job_text || "\n\n[Cover Letter Saved]" WHERE application_id=? ORDER BY id DESC LIMIT 1', (app_id,))
        flash('Cover letter saved (stored as latest revision marker).')
        return redirect(url_for('tracker'))
    # Render a fresh one
    letter = make_cover_letter({
        'your_name': os.environ.get('YOUR_NAME','Spencer Bird'),
        'your_city': os.environ.get('YOUR_CITY','Traverse City, MI'),
        'your_email': os.environ.get('YOUR_EMAIL','spencerbird.contact@gmail.com'),
        'your_phone': os.environ.get('YOUR_PHONE','(xxx) xxx-xxxx'),
        'company': 'Company',
        'role': 'Role',
        'three_themes': 'digital documentation, metadata, and analysis',
        'bullet_1': 'Documented workflows across teams to reduce cycle time.',
        'bullet_2': 'Built small web tools to standardize intake.',
        'bullet_3': 'Aligned outputs to quality standards.',
        'company_needs': 'process clarity',
    })
    return render_template('cover_letter.html', cover_letter=letter)

@app.route('/tracker', methods=['GET','POST'])
def tracker():
    if request.method == 'POST':
        with db() as conn:
            conn.execute('INSERT INTO applications (company, role, location, source_url, status) VALUES (?,?,?,?,?)',
                         (request.form['company'], request.form['role'], request.form.get('location'), request.form.get('source_url'), 'Interested'))
        return redirect(url_for('tracker'))
    with db() as conn:
        apps = conn.execute('SELECT * FROM applications ORDER BY id DESC').fetchall()
    return render_template('tracker.html', apps=apps)

@app.post('/tracker/status/<int:app_id>')
def update_status(app_id):
    status = request.form.get('status')
    with db() as conn:
        conn.execute('UPDATE applications SET status=?, date_applied=? WHERE id=?',
                     (status, date.today().isoformat() if status=='Applied' else None, app_id))
        a = conn.execute('SELECT * FROM applications WHERE id=?', (app_id,)).fetchone()
    # Re-render the row (simple swap in template for brevity)
    return redirect(url_for('tracker'))

@app.get('/tracker/delete/<int:app_id>')
def delete_app(app_id):
    with db() as conn:
        conn.execute('DELETE FROM applications WHERE id=?', (app_id,))
    return redirect(url_for('tracker'))

@app.get('/tracker/export')
def export_csv():
    import csv
    path = 'applications.csv'
    with db() as conn:
        rows = conn.execute('SELECT * FROM applications ORDER BY id DESC').fetchall()
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(rows[0].keys() if rows else ['company','role','status'])
        for r in rows:
            w.writerow([r[k] for k in r.keys()])
    return send_file(path, as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True)

