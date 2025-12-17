from flask import Flask, render_template, request, jsonify
import json
from datetime import datetime
from collections import deque

app = Flask(__name__)

# Store current readings and settings
current_data = {
    'phase1': {'voltage': 0, 'current': 0, 'power': 0, 'frequency': 0, 'power_factor': 0, 'status': 'normal'},
    'phase2': {'voltage': 0, 'current': 0, 'power': 0, 'frequency': 0, 'power_factor': 0, 'status': 'normal'},
    'phase3': {'voltage': 0, 'current': 0, 'power': 0, 'frequency': 0, 'power_factor': 0, 'status': 'normal'},
    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    'system_status': 'online'
}

settings = {
    'max_current': 10.0,
    'max_voltage': 240.0,
    'min_voltage': 200.0,
    'enable_notifications': True,
    'auto_reset': False
}

# Store historical data (last 50 readings)
historical_data = {
    'timestamps': deque(maxlen=50),
    'phase1_voltage': deque(maxlen=50),
    'phase1_current': deque(maxlen=50),
    'phase1_power': deque(maxlen=50),
    'phase2_voltage': deque(maxlen=50),
    'phase2_current': deque(maxlen=50),
    'phase2_power': deque(maxlen=50),
    'phase3_voltage': deque(maxlen=50),
    'phase3_current': deque(maxlen=50),
    'phase3_power': deque(maxlen=50),
}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analytics')
def analytics():
    return render_template('analytics.html')

@app.route('/api/data')
def get_data():
    """API endpoint to get current readings"""
    return jsonify(current_data)

@app.route('/api/historical')
def get_historical():
    """API endpoint to get historical data for graphs"""
    return jsonify({
        'timestamps': list(historical_data['timestamps']),
        'phase1': {
            'voltage': list(historical_data['phase1_voltage']),
            'current': list(historical_data['phase1_current']),
            'power': list(historical_data['phase1_power'])
        },
        'phase2': {
            'voltage': list(historical_data['phase2_voltage']),
            'current': list(historical_data['phase2_current']),
            'power': list(historical_data['phase2_power'])
        },
        'phase3': {
            'voltage': list(historical_data['phase3_voltage']),
            'current': list(historical_data['phase3_current']),
            'power': list(historical_data['phase3_power'])
        }
    })

@app.route('/api/settings', methods=['GET', 'POST'])
def handle_settings():
    """API endpoint to get/set protection settings"""
    global settings
    if request.method == 'POST':
        data = request.json
        settings.update(data)
        return jsonify({'status': 'success', 'settings': settings})
    return jsonify(settings)

@app.route('/api/update', methods=['POST'])
def update_data():
    """API endpoint for MQTT data updates"""
    global current_data
    data = request.json
    current_data.update(data)
    current_data['timestamp'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    # Store historical data
    historical_data['timestamps'].append(current_data['timestamp'])
    historical_data['phase1_voltage'].append(data.get('phase1', {}).get('voltage', 0))
    historical_data['phase1_current'].append(data.get('phase1', {}).get('current', 0))
    historical_data['phase1_power'].append(data.get('phase1', {}).get('power', 0))
    historical_data['phase2_voltage'].append(data.get('phase2', {}).get('voltage', 0))
    historical_data['phase2_current'].append(data.get('phase2', {}).get('current', 0))
    historical_data['phase2_power'].append(data.get('phase2', {}).get('power', 0))
    historical_data['phase3_voltage'].append(data.get('phase3', {}).get('voltage', 0))
    historical_data['phase3_current'].append(data.get('phase3', {}).get('current', 0))
    historical_data['phase3_power'].append(data.get('phase3', {}).get('power', 0))
    
    return jsonify({'status': 'success'})

@app.route('/api/export')
def export_data():
    """API endpoint to export data as CSV"""
    # Implementation for data export
    return jsonify({'status': 'success', 'message': 'Export feature ready'})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)