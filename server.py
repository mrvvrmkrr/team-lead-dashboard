import os
import json
import sqlite3
import zipfile
from http.server import SimpleHTTPRequestHandler, HTTPServer

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(BASE_DIR, "dashboard.db")

def init_db():
    # Ensure "data" directory exists relative to BASE_DIR
    backup_dir = os.path.join(BASE_DIR, "data")
    os.makedirs(backup_dir, exist_ok=True)
    
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS store (key TEXT PRIMARY KEY, value TEXT)")
    conn.commit()
    
    # Check if database has records
    c.execute("SELECT COUNT(*) FROM store")
    count = c.fetchone()[0]
    
    if count == 0:
        # DB is empty, try to restore from zip backup
        backup_zip_path = os.path.join(backup_dir, "backup.zip")
        mappings = {}
        
        if os.path.exists(backup_zip_path):
            try:
                print("Veritabanı boş. ZIP yedek dosyasından geri yükleniyor...")
                with zipfile.ZipFile(backup_zip_path, "r") as zf:
                    if "dashboard_data.json" in zf.namelist():
                        with zf.open("dashboard_data.json") as f:
                            payload = json.loads(f.read().decode('utf-8'))
                        mappings = {
                            "team_members": payload.get("team", []),
                            "daily_tasks": payload.get("tasks", []),
                            "meeting_notes": payload.get("notes1on1", []),
                            "my_1on1": payload.get("my1on1", []),
                            "lead_meetings": payload.get("leadMtgs", [])
                        }
                    else:
                        keys_map = {
                            "team_members": "team_members.json",
                            "daily_tasks": "daily_tasks.json",
                            "meeting_notes": "meeting_notes.json",
                            "my_1on1": "my_1on1.json",
                            "lead_meetings": "lead_meetings.json"
                        }
                        for db_key, filename in keys_map.items():
                            if filename in zf.namelist():
                                with zf.open(filename) as f:
                                    mappings[db_key] = json.loads(f.read().decode('utf-8'))
            except Exception as e:
                print(f"Failed to restore from ZIP backup: {e}")
        else:
            # Fallback to legacy loose JSON files
            backup_path = os.path.join(backup_dir, "dashboard_data.json")
            if os.path.exists(backup_path):
                try:
                    with open(backup_path, "r", encoding="utf-8") as f:
                        payload = json.load(f)
                    mappings = {
                        "team_members": payload.get("team", []),
                        "daily_tasks": payload.get("tasks", []),
                        "meeting_notes": payload.get("notes1on1", []),
                        "my_1on1": payload.get("my1on1", []),
                        "lead_meetings": payload.get("leadMtgs", [])
                    }
                except Exception as e:
                    print(f"Failed to read legacy monolithic backup: {e}")
            else:
                # Try individual JSON files
                keys_map = {
                    "team_members": "team_members.json",
                    "daily_tasks": "daily_tasks.json",
                    "meeting_notes": "meeting_notes.json",
                    "my_1on1": "my_1on1.json",
                    "lead_meetings": "lead_meetings.json"
                }
                for db_key, filename in keys_map.items():
                    individual_path = os.path.join(backup_dir, filename)
                    if os.path.exists(individual_path):
                        try:
                            with open(individual_path, "r", encoding="utf-8") as f:
                                mappings[db_key] = json.load(f)
                        except Exception as e:
                            print(f"Failed to read legacy individual backup {filename}: {e}")
        
        if mappings:
            try:
                for key, val in mappings.items():
                    c.execute("INSERT OR REPLACE INTO store (key, value) VALUES (?, ?)", (key, json.dumps(val)))
                conn.commit()
                print("Database successfully restored from backups.")
            except Exception as e:
                print(f"Failed to restore from backup mappings: {e}")
                
    conn.close()

class DashboardRequestHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    def do_GET(self):
        if self.path == '/api/load':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Cache-Control', 'no-cache')
            self.end_headers()
            
            # Read from sqlite
            conn = sqlite3.connect(DB_FILE)
            c = conn.cursor()
            c.execute("SELECT key, value FROM store")
            rows = c.fetchall()
            conn.close()
            
            data = {}
            for row in rows:
                try:
                    data[row[0]] = json.loads(row[1])
                except Exception:
                    data[row[0]] = []
            
            # Ensure standard keys are present
            response = {
                "team": data.get("team_members", []),
                "tasks": data.get("daily_tasks", []),
                "notes1on1": data.get("meeting_notes", []),
                "my1on1": data.get("my_1on1", []),
                "leadMtgs": data.get("lead_meetings", [])
            }
            self.wfile.write(json.dumps(response).encode('utf-8'))
        else:
            # Serve static files
            super().do_GET()

    def do_POST(self):
        if self.path == '/api/save':
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length)
            
            try:
                payload = json.loads(body.decode('utf-8'))
                conn = sqlite3.connect(DB_FILE)
                c = conn.cursor()
                
                # Save each array under its corresponding key
                mappings = {
                    "team_members": payload.get("team", []),
                    "daily_tasks": payload.get("tasks", []),
                    "meeting_notes": payload.get("notes1on1", []),
                    "my_1on1": payload.get("my1on1", []),
                    "lead_meetings": payload.get("leadMtgs", [])
                }
                
                for key, val in mappings.items():
                    c.execute("INSERT OR REPLACE INTO store (key, value) VALUES (?, ?)", (key, json.dumps(val)))
                
                conn.commit()
                conn.close()
                
                # Write to zip file inside a "data" directory relative to BASE_DIR
                backup_dir = os.path.join(BASE_DIR, "data")
                os.makedirs(backup_dir, exist_ok=True)
                
                backup_zip_path = os.path.join(backup_dir, "backup.zip")
                with zipfile.ZipFile(backup_zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
                    # Write monolithic file
                    zf.writestr("dashboard_data.json", json.dumps(payload, ensure_ascii=False, indent=2))
                    # Write individual files
                    for key, val in mappings.items():
                        zf.writestr(f"{key}.json", json.dumps(val, ensure_ascii=False, indent=2))
                
                # Clean up legacy loose JSON files to save space
                legacy_files = [
                    "dashboard_data.json",
                    "team_members.json",
                    "daily_tasks.json",
                    "meeting_notes.json",
                    "my_1on1.json",
                    "lead_meetings.json"
                ]
                for lf in legacy_files:
                    path_to_del = os.path.join(backup_dir, lf)
                    if os.path.exists(path_to_del):
                        try:
                            os.remove(path_to_del)
                        except Exception:
                            pass
                
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"success": True}).encode('utf-8'))
            except Exception as e:
                self.send_response(500)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"error": str(e)}).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()

def run(port=8080):
    init_db()
    print(f"Starting Local SQLite server on http://localhost:{port}...")
    server_address = ('', port)
    httpd = HTTPServer(server_address, DashboardRequestHandler)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping server...")
        httpd.server_close()

if __name__ == '__main__':
    run()
