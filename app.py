from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import mysql.connector
import os
import requests

app = Flask(__name__)
app.secret_key = "redkitler_ozel_key_1321"

# --- VERİTABANI BAĞLANTISI ---
def get_db(db_name):
    try:
        return mysql.connector.connect(
            host='localhost',
            user='root',
            password='',
            database=db_name,
            autocommit=True
        )
    except:
        return None

@app.route('/')
def home():
    if 'user' in session:
        return render_template('index.html', user=session['user'])
    return redirect(url_for('login_page'))

# --- 101M FULL SORGULAMA ---
@app.route('/api/sorgu101m', methods=['POST'])
def api_101m():
    data = request.json
    conn = get_db('101m')
    if not conn: return jsonify([{"Hata": "101m Veritabanı Bağlanamadı!"}])
    
    cursor = conn.cursor(dictionary=True)
    # Görseldeki Sütun İsimleri: TC, ADI, SOYADI
    query = "SELECT * FROM `101m` WHERE 1=1"
    params = []
    
    if data.get('tc'):
        query += " AND `TC` = %s"; params.append(data['tc'])
    if data.get('ad'):
        query += " AND `ADI` = %s"; params.append(data['ad'])
    if data.get('soyad'):
        query += " AND `SOYADI` = %s"; params.append(data['soyad'])
        
    if not params: return jsonify([])
    
    try:
        cursor.execute(query + " LIMIT 50", params)
        res = cursor.fetchall()
        return jsonify(res)
    except Exception as e:
        return jsonify([{"Hata": f"Sorgu Hatası: {str(e)}"}])
    finally:
        conn.close()

# --- GSM SORGU (TCKN) ---
@app.route('/api/gsm', methods=['POST'])
def api_gsm():
    tc = request.json.get('tc')
    conn = get_db('gsm')
    if not conn: return jsonify([{"Hata": "GSM Veritabanı Bağlanamadı!"}])
    
    cursor = conn.cursor(dictionary=True)
    try:
        # Hem küçük hem büyük harf sütun denemesi (Garanti olsun)
        cursor.execute("SELECT * FROM `gsm` WHERE `TC` = %s OR `tc` = %s", (tc, tc))
        res = cursor.fetchall()
        return jsonify(res)
    except Exception as e:
        return jsonify([{"Hata": str(e)}])
    finally:
        conn.close()

# --- HESAP SORGULAMA (Klasör Yapına Göre) ---
@app.route('/api/hesaplar', methods=['POST'])
def api_hesaplar():
    plat = request.json.get('plat') # craftrise, valorant, netflix vb.
    target = request.json.get('target', '').lower()
    res = []
    yol = os.path.join("hesaplar", plat)
    
    if os.path.exists(yol):
        for f in os.listdir(yol):
            with open(os.path.join(yol, f), 'r', encoding='utf-8', errors='ignore') as file:
                for line in file:
                    if target in line.lower():
                        res.append({"sonuc": line.strip()})
                        if len(res) > 50: break
    return jsonify(res)

# --- IP ANALİZ PANELİ ---
@app.route('/api/ip', methods=['POST'])
def api_ip():
    ip = request.json.get('ip')
    try:
        r = requests.get(f"http://ip-api.com/json/{ip}").json()
        if r.get('status') == 'success':
            # Google Maps linki ekleme
            r['maps'] = f"https://www.google.com/maps?q={r['lat']},{r['lon']}"
        return jsonify([r])
    except:
        return jsonify([{"Hata": "IP bilgisi alınamadı."}])

# --- BOMBER (SMS/MAIL) ---
@app.route('/api/sms', methods=['POST'])
def api_sms():
    # Burası bomber tetikleme kısmın
    return jsonify([{"durum": "Saldırı işlemi kuyruğa alındı."}])

# --- GİRİŞ / ÇIKIŞ ---
@app.route('/login', methods=['GET', 'POST'])
def login_page():
    if request.method == 'POST':
        # redkit / redkit132113 girişi
        session['user'] = request.form.get('username')
        return redirect(url_for('home'))
    return render_template('auth.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login_page'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)