import sqlite3
import datetime

DB_NAME = 'parking.db'
FEE_PER_MINUTE = 0.50

def manage_parking(action, vehicle_id=None):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS spots (id TEXT PRIMARY KEY, occupied BOOLEAN)''')
    c.execute('''CREATE TABLE IF NOT EXISTS history (vehicle_id TEXT PRIMARY KEY, spot_id TEXT, entry_time TEXT)''')
    if c.execute("SELECT 1 FROM spots LIMIT 1").fetchone() is None:
        for i in range(1, 11):
            c.execute("INSERT INTO spots VALUES (?, ?)", (f'A{i}', False))
    conn.commit()
    
    if action == 'park' and vehicle_id:
        c.execute("SELECT id FROM spots WHERE occupied = FALSE LIMIT 1")
        spot = c.fetchone()
        if spot:
            c.execute("UPDATE spots SET occupied = TRUE WHERE id = ?", (spot[0],))
            c.execute("INSERT INTO history VALUES (?, ?, ?)", (vehicle_id, spot[0], datetime.datetime.now().isoformat()))
            conn.commit()
            print(f"Vehicle {vehicle_id} parked at spot {spot[0]}.")
        else:
            print("No available spots.")
    elif action == 'unpark' and vehicle_id:
        c.execute("SELECT spot_id, entry_time FROM history WHERE vehicle_id = ?", (vehicle_id,))
        record = c.fetchone()
        if record:
            spot_id, entry_time_str = record
            duration_mins = (datetime.datetime.now() - datetime.datetime.fromisoformat(entry_time_str)).total_seconds() / 60
            fee = duration_mins * FEE_PER_MINUTE
            c.execute("UPDATE spots SET occupied = FALSE WHERE id = ?", (spot_id,))
            c.execute("DELETE FROM history WHERE vehicle_id = ?", (vehicle_id,))
            conn.commit()
            print(f"Vehicle {vehicle_id} unparked. Fee: ${fee:.2f}.")
        else:
            print("Vehicle not found.")
    elif action == 'status':
        occupied = c.execute("SELECT COUNT(*) FROM spots WHERE occupied = TRUE").fetchone()[0]
        total = c.execute("SELECT COUNT(*) FROM spots").fetchone()[0]
        print(f"\nStatus: {occupied} of {total} spots occupied.")
        c.execute("SELECT h.vehicle_id, h.spot_id FROM history h")
        for vehicle, spot in c.fetchall():
            print(f"  - Spot {spot}: {vehicle}")
    conn.close()

if __name__ == '__main__':
    while True:
        command = input("park <id>, unpark <id>, status, exit: ").lower().split()
        if not command:
            continue
        action = command[0]
        vehicle_id = command[1] if len(command) > 1 else None
        if action == 'exit':
            break
        manage_parking(action, vehicle_id)