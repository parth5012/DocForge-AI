"""
Flask Backend — AI DOCX Editor
Routes for resume generation, practical file generation, DOCX editing, and file download.
"""
from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
import os
import uuid
import json
from dotenv import load_dotenv

load_dotenv()

# Add parent dir to path so run.py works
import sys
sys.path.insert(0, os.path.dirname(__file__))

from ai_engine import (
    generate_resume_content,
    generate_practical_content,
    edit_document_content,
    improve_section,
    chat_with_document,
)
from docx_engine import (
    create_resume_modern,
    create_practical_file,
    edit_existing_docx,
    extract_docx_text,
)

# ── App Setup ──────────────────────────────────────────────────────────────────
FRONTEND_DIR = os.path.join(os.path.dirname(__file__), '..', 'frontend')
app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path='')
CORS(app)

UPLOAD_DIR = os.path.join(os.path.dirname(__file__), 'uploads')
os.makedirs(UPLOAD_DIR, exist_ok=True)


# ── Static Frontend ─────────────────────────────────────────────────────────────
@app.route('/')
def index():
    return send_from_directory(app.static_folder, 'index.html')


# ── Resume Generation ──────────────────────────────────────────────────────────
@app.route('/api/generate/resume', methods=['POST'])
def generate_resume():
    try:
        payload = request.get_json(force=True)
        user_data = payload.get('userData', {})

        if not user_data.get('name'):
            return jsonify({'success': False, 'error': 'Name is required'}), 400

        # Generate content via Gemini
        ai_content = generate_resume_content(user_data)

        # Build DOCX
        file_id = str(uuid.uuid4())
        output_path = os.path.join(UPLOAD_DIR, f'{file_id}.docx')
        create_resume_modern(user_data, ai_content, output_path)

        return jsonify({
            'success': True,
            'fileId': file_id,
            'preview': ai_content,
            'message': 'Resume generated successfully!',
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ── Practical File Generation ──────────────────────────────────────────────────
@app.route('/api/generate/practical', methods=['POST'])
def generate_practical():
    try:
        payload = request.get_json(force=True)
        user_data = payload.get('userData', {})

        if not user_data.get('experiment_name'):
            return jsonify({'success': False, 'error': 'Experiment name is required'}), 400

        # Generate content via Gemini
        ai_content = generate_practical_content(user_data)

        # Build DOCX
        file_id = str(uuid.uuid4())
        output_path = os.path.join(UPLOAD_DIR, f'{file_id}.docx')
        create_practical_file(user_data, ai_content, output_path)

        return jsonify({
            'success': True,
            'fileId': file_id,
            'preview': ai_content,
            'message': 'Practical file generated successfully!',
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ── Extract DOCX Text (before edit) ──────────────────────────────────────────
@app.route('/api/extract', methods=['POST'])
def extract_docx():
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No file uploaded'}), 400

        f = request.files['file']
        if not f.filename.endswith('.docx'):
            return jsonify({'success': False, 'error': 'Only .docx files are supported'}), 400

        tmp_id = str(uuid.uuid4())
        tmp_path = os.path.join(UPLOAD_DIR, f'extract_{tmp_id}.docx')
        f.save(tmp_path)

        doc_data = extract_docx_text(tmp_path)
        os.remove(tmp_path)

        return jsonify({'success': True, 'data': doc_data})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ── Edit Existing DOCX ─────────────────────────────────────────────────────────
@app.route('/api/edit', methods=['POST'])
def edit_docx():
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No file uploaded'}), 400

        f = request.files['file']
        instruction = request.form.get('instruction', '').strip()

        if not instruction:
            return jsonify({'success': False, 'error': 'Instruction is required'}), 400

        if not f.filename.endswith('.docx'):
            return jsonify({'success': False, 'error': 'Only .docx files are supported'}), 400

        # Save uploaded file
        input_id = str(uuid.uuid4())
        input_path = os.path.join(UPLOAD_DIR, f'input_{input_id}.docx')
        f.save(input_path)

        # Extract text
        doc_data = extract_docx_text(input_path)

        # Edit with AI
        edited_text = edit_document_content(doc_data['full_text'], instruction)

        # Apply edits to DOCX
        output_id = str(uuid.uuid4())
        output_path = os.path.join(UPLOAD_DIR, f'{output_id}.docx')
        edit_existing_docx(input_path, edited_text, output_path)

        # Cleanup input
        os.remove(input_path)

        preview_text = edited_text[:600] + '...' if len(edited_text) > 600 else edited_text

        return jsonify({
            'success': True,
            'fileId': output_id,
            'preview': {'edited_text': preview_text},
            'message': 'Document edited successfully!',
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ── Improve a Section ──────────────────────────────────────────────────────────
@app.route('/api/improve', methods=['POST'])
def improve():
    try:
        data = request.get_json(force=True)
        text = data.get('text', '').strip()
        section = data.get('section', 'section')
        context = data.get('context', '')

        if not text:
            return jsonify({'success': False, 'error': 'No text provided'}), 400

        improved = improve_section(text, section, context)
        return jsonify({'success': True, 'improved': improved})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ── Chat with Document ─────────────────────────────────────────────────────────
@app.route('/api/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json(force=True)
        document_text = data.get('documentText', '')
        user_message = data.get('message', '').strip()
        history = data.get('history', [])

        if not user_message:
            return jsonify({'success': False, 'error': 'Message is required'}), 400

        reply = chat_with_document(document_text, user_message, history)
        return jsonify({'success': True, 'reply': reply})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ── Download Generated File ────────────────────────────────────────────────────
@app.route('/api/download/<file_id>', methods=['GET'])
def download_file(file_id):
    try:
        # Security: only alphanumeric + dashes
        safe_id = ''.join(c for c in file_id if c.isalnum() or c == '-')
        file_path = os.path.join(UPLOAD_DIR, f'{safe_id}.docx')

        if not os.path.exists(file_path):
            return jsonify({'error': 'File not found or expired'}), 404

        filename = request.args.get('name', 'document.docx')
        return send_file(file_path, as_attachment=True, download_name=filename)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ── Health Check ───────────────────────────────────────────────────────────────
@app.route('/api/health', methods=['GET'])
def health():
    api_key_set = bool(os.getenv('GEMINI_API_KEY'))
    return jsonify({
        'status': 'ok',
        'gemini_key_configured': api_key_set,
    })


if __name__ == '__main__':
    app.run(debug=True, port=5000)
