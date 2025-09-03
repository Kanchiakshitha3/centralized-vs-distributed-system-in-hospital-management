import os
import time
from datetime import date
from flask import Flask, render_template, request, redirect, url_for, jsonify, send_from_directory
import mysql.connector
from werkzeug.utils import secure_filename
from flask import render_template, jsonify
import time
# --- Configuration ---
UPLOAD_FOLDER = 'static/xrays'
ALLOWED_EXT = {'png', 'jpg', 'jpeg', 'gif'}

# MySQL credentials (adjust if needed)
MYSQL_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'bhavitha_155',  # your password
}

# Connectors (we'll connect per-database)
def connect_db(database):
    cfg = MYSQL_CONFIG.copy()
    cfg['database'] = database
    return mysql.connector.connect(**cfg)

# Ensure upload directory exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['SECRET_KEY'] = 'e3f4b5d9a7c21f88c4a02b3f5a1e67d2'

# Global timing stores
central_times = []
distributed_times = []

# Utility: allowed file
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXT

# --- Routes ---
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/system/<mode>')
def system(mode):
    # mode is 'centralized' or 'distributed'
    if mode not in ('centralized', 'distributed'):
        return redirect(url_for('index'))
    return render_template('system.html', mode=mode)

# API endpoints for actions
@app.route('/api/<mode>/add_patient', methods=['POST'])
def api_add_patient(mode):
    name = request.form.get('name', '').strip()
    age = int(request.form.get('age') or 0)
    history = request.form.get('history', '').strip()
    start = time.time()

    if mode == 'centralized':
        conn = connect_db('HospitalDB')
        cursor = conn.cursor()
        cursor.execute("INSERT INTO PatientRecords (Name, Age, MedicalHistory) VALUES (%s,%s,%s)",
                       (name, age, history))
        conn.commit()
        cursor.close()
        conn.close()
        elapsed = time.time() - start
        central_times.append(elapsed)
    else:
        # distributed: patient table in HospitalDB1
        conn = connect_db('HospitalDB1')
        cursor = conn.cursor()
        cursor.execute("INSERT INTO PatientRecords (Name, Age, MedicalHistory) VALUES (%s,%s,%s)",
                       (name, age, history))
        conn.commit()
        cursor.close()
        conn.close()
        elapsed = time.time() - start
        distributed_times.append(elapsed)

    return jsonify(success=True, elapsed=elapsed)

@app.route('/api/<mode>/add_bill', methods=['POST'])
def api_add_bill(mode):
    pid = int(request.form.get('patient_id') or 0)
    amount = float(request.form.get('amount') or 0.0)
    start = time.time()

    if mode == 'centralized':
        conn = connect_db('HospitalDB')
        cursor = conn.cursor()
        cursor.execute("INSERT INTO Bills (PatientID, Amount, Date) VALUES (%s,%s,%s)",
                       (pid, amount, date.today()))
        conn.commit()
        cursor.close()
        conn.close()
        elapsed = time.time() - start
        central_times.append(elapsed)
    else:
        conn = connect_db('HospitalDB2')
        cursor = conn.cursor()
        cursor.execute("INSERT INTO Bills (PatientID, Amount, Date) VALUES (%s,%s,%s)",
                       (pid, amount, date.today()))
        conn.commit()
        cursor.close()
        conn.close()
        elapsed = time.time() - start
        distributed_times.append(elapsed)

    return jsonify(success=True, elapsed=elapsed)

@app.route('/api/<mode>/add_xray', methods=['POST'])
def api_add_xray(mode):
    pid = int(request.form.get('patient_id') or 0)
    file = request.files.get('file')
    start = time.time()

    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        dest = os.path.join(app.config['UPLOAD_FOLDER'], f"{int(time.time())}_{filename}")
        file.save(dest)
        db_path = dest  # save relative path

        if mode == 'centralized':
            conn = connect_db('HospitalDB')
            cursor = conn.cursor()
            cursor.execute("INSERT INTO Xrays (PatientID, FilePath) VALUES (%s,%s)", (pid, db_path))
            conn.commit()
            cursor.close()
            conn.close()
            elapsed = time.time() - start
            central_times.append(elapsed)
        else:
            conn = connect_db('HospitalDB3')
            cursor = conn.cursor()
            cursor.execute("INSERT INTO Xrays (PatientID, FilePath) VALUES (%s,%s)", (pid, db_path))
            conn.commit()
            cursor.close()
            conn.close()
            elapsed = time.time() - start
            distributed_times.append(elapsed)

        return jsonify(success=True, elapsed=elapsed, file_url='/' + db_path)
    else:
        return jsonify(success=False, message="No file or invalid file type"), 400

@app.route('/api/<mode>/view_patients', methods=['GET'])
def api_view_patients(mode):
    start = time.time()
    if mode == 'centralized':
        conn = connect_db('HospitalDB')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM PatientRecords")
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        elapsed = time.time() - start
        central_times.append(elapsed)
    else:
        conn = connect_db('HospitalDB1')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM PatientRecords")
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        elapsed = time.time() - start
        distributed_times.append(elapsed)

    data = [{'PatientID': r[0], 'Name': r[1], 'Age': r[2], 'MedicalHistory': r[3]} for r in rows]
    return jsonify(success=True, data=data, elapsed=elapsed)

@app.route('/api/<mode>/view_bills', methods=['GET'])
def api_view_bills(mode):
    start = time.time()
    if mode == 'centralized':
        conn = connect_db('HospitalDB')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM Bills")
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        elapsed = time.time() - start
        central_times.append(elapsed)
    else:
        conn = connect_db('HospitalDB2')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM Bills")
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        elapsed = time.time() - start
        distributed_times.append(elapsed)

    data = [{'BillID': r[0], 'PatientID': r[1], 'Amount': float(r[2]), 'Date': str(r[3])} for r in rows]
    return jsonify(success=True, data=data, elapsed=elapsed)

@app.route('/api/<mode>/view_xrays', methods=['GET'])
def api_view_xrays(mode):
    start = time.time()
    if mode == 'centralized':
        conn = connect_db('HospitalDB')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM Xrays")
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        elapsed = time.time() - start
        central_times.append(elapsed)
    else:
        conn = connect_db('HospitalDB3')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM Xrays")
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        elapsed = time.time() - start
        distributed_times.append(elapsed)

    data = [{'XrayID': r[0], 'PatientID': r[1], 'FilePath': r[2]} for r in rows]
    return jsonify(success=True, data=data, elapsed=elapsed)

@app.route('/api/<mode>/view_all', methods=['GET'])
def api_view_all(mode):
    start = time.time()
    if mode == 'centralized':
        conn = connect_db('HospitalDB')
        c = conn.cursor()
        c.execute("SELECT * FROM PatientRecords")
        patients = c.fetchall()
        c.execute("SELECT * FROM Bills")
        bills = c.fetchall()
        c.execute("SELECT * FROM Xrays")
        xrays = c.fetchall()
        c.close()
        conn.close()
        elapsed = time.time() - start
        central_times.append(elapsed)

        # build aggregation
        result = []
        for p in patients:
            pid = p[0]
            patient_bills = [dict(BillID=b[0], PatientID=b[1], Amount=float(b[2]), Date=str(b[3])) for b in bills if b[1] == pid]
            patient_xrays = [dict(XrayID=x[0], PatientID=x[1], FilePath=x[2]) for x in xrays if x[1] == pid]
            result.append({'patient': {'PatientID': pid, 'Name': p[1], 'Age': p[2], 'MedicalHistory': p[3]},
                           'bills': patient_bills, 'xrays': patient_xrays})
    else:
        # distributed: fetch from three DBs
        pconn = connect_db('HospitalDB1'); pc = pconn.cursor(); pc.execute("SELECT * FROM PatientRecords"); patients = pc.fetchall(); pc.close(); pconn.close()
        bconn = connect_db('HospitalDB2'); bc = bconn.cursor(); bc.execute("SELECT * FROM Bills"); bills = bc.fetchall(); bc.close(); bconn.close()
        xconn = connect_db('HospitalDB3'); xc = xconn.cursor(); xc.execute("SELECT * FROM Xrays"); xrays = xc.fetchall(); xc.close(); xconn.close()
        elapsed = time.time() - start
        distributed_times.append(elapsed)

        result = []
        for p in patients:
            pid = p[0]
            patient_bills = [dict(BillID=b[0], PatientID=b[1], Amount=float(b[2]), Date=str(b[3])) for b in bills if b[1] == pid]
            patient_xrays = [dict(XrayID=x[0], PatientID=x[1], FilePath=x[2]) for x in xrays if x[1] == pid]
            result.append({'patient': {'PatientID': pid, 'Name': p[1], 'Age': p[2], 'MedicalHistory': p[3]},
                           'bills': patient_bills, 'xrays': patient_xrays})

    return jsonify(success=True, data=result, elapsed=elapsed)

@app.route('/api/compare', methods=['GET'])
def api_compare():
    c_avg = sum(central_times) / len(central_times) if central_times else None
    d_avg = sum(distributed_times) / len(distributed_times) if distributed_times else None
    return jsonify(
        central_times=central_times,
        distributed_times=distributed_times,
        central_avg=c_avg,
        distributed_avg=d_avg
    )

# serve uploaded xray images (Flask static covers this, but route added for clarity)
@app.route('/xrays/<path:filename>')
def uploaded_xray(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

# Store performance comparisons
performance_history = []

def compare_and_store(patient_id, name, centralized_time, distributed_time):
    if centralized_time < distributed_time:
        better = "Centralized"
    elif distributed_time < centralized_time:
        better = "Distributed"
    else:
        better = "Equal"

    performance_history.append({
        "patient_id": patient_id,
        "name": name,
        "centralized_time": round(centralized_time, 4),
        "distributed_time": round(distributed_time, 4),
        "better": better
    })
@app.route("/compare")
def compare_page():
    return render_template("compare.html", performance_history=performance_history)


if __name__ == '__main__':
    app.run(debug=True, port=5000)
