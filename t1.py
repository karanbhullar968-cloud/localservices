from flask import Flask, request, jsonify, render_template_string
import json
import os
from datetime import datetime

app = Flask(__name__)

# Data storage file
DATA_FILE = 'providers.json'

# COMPLETE HTML FRONTEND (Embedded in Python)
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🏠 Local Service Provider</title>
    <script src="https://maps.googleapis.com/maps/api/js?key=YOUR_GOOGLE_MAPS_API_KEY&libraries=places"></script>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; }
        .container { max-width: 1200px; margin: 0 auto; padding: 20px; }
        .header { text-align: center; color: white; margin-bottom: 30px; }
        .header h1 { font-size: 2.5em; margin-bottom: 10px; }
        .tabs { display: flex; background: rgba(255,255,255,0.1); backdrop-filter: blur(10px); border-radius: 15px; padding: 5px; margin-bottom: 30px; }
        .tab { flex: 1; padding: 15px; text-align: center; background: transparent; border: none; color: white; font-size: 16px; cursor: pointer; border-radius: 10px; transition: all 0.3s; }
        .tab.active { background: white; color: #667eea; transform: translateY(-2px); }
        .tab-content { display: none; background: rgba(255,255,255,0.95); backdrop-filter: blur(20px); border-radius: 20px; padding: 30px; box-shadow: 0 20px 40px rgba(0,0,0,0.1); }
        .tab-content.active { display: block; animation: slideIn 0.5s ease-out; }
        @keyframes slideIn { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: translateY(0); } }
        .form-group { margin-bottom: 20px; }
        label { display: block; margin-bottom: 8px; font-weight: 600; color: #333; }
        input, select, textarea { width: 100%; padding: 15px; border: 2px solid #e1e5e9; border-radius: 10px; font-size: 16px; transition: all 0.3s; }
        input:focus, select:focus, textarea:focus { outline: none; border-color: #667eea; box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1); }
        .btn { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 15px 30px; border: none; border-radius: 10px; font-size: 16px; cursor: pointer; transition: all 0.3s; width: 100%; }
        .btn:hover { transform: translateY(-2px); box-shadow: 0 10px 25px rgba(102, 126, 234, 0.4); }
        .btn-success { background: linear-gradient(135deg, #56ab2f 0%, #a8e6cf 100%); }
        #map { height: 400px; border-radius: 15px; margin: 20px 0; box-shadow: 0 10px 30px rgba(0,0,0,0.2); }
        .provider-card { background: white; border-radius: 15px; padding: 20px; margin: 15px 0; box-shadow: 0 10px 30px rgba(0,0,0,0.1); border-left: 5px solid #667eea; }
        .provider-info { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; }
        .provider-name { font-size: 1.3em; font-weight: bold; color: #333; }
        .provider-status { padding: 8px 15px; border-radius: 20px; font-size: 14px; font-weight: 600; }
        .status-online { background: #d4edda; color: #155724; }
        .status-offline { background: #f8d7da; color: #721c24; }
        @media (max-width: 768px) { .tabs { flex-direction: column; } .provider-info { flex-direction: column; gap: 10px; text-align: center; } }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🏠 Local Service Provider</h1>
            <p>Register your services and track providers live on map</p>
        </div>
        
        <div class="tabs">
            <button class="tab active" onclick="showTab('register')">📝 Register Service</button>
            <button class="tab" onclick="showTab('map')">🗺️ Live Providers Map</button>
            <button class="tab" onclick="showTab('providers')">👥 All Providers</button>
        </div>
        
        <!-- Register Form -->
        <div id="register" class="tab-content active">
            <h2>Register Your Service</h2>
            <form id="registerForm">
                <div class="form-group">
                    <label>Full Name *</label>
                    <input type="text" id="name" required>
                </div>
                <div class="form-group">
                    <label>Phone Number *</label>
                    <input type="tel" id="phone" required>
                </div>
                <div class="form-group">
                    <label>Email *</label>
                    <input type="email" id="email" required>
                </div>
                <div class="form-group">
                    <label>Service Type *</label>
                    <select id="serviceType" required>
                        <option value="">Select Service</option>
                        <option value="plumber">Plumber</option>
                        <option value="electrician">Electrician</option>
                        <option value="carpenter">Carpenter</option>
                        <option value="painter">Painter</option>
                        <option value="cleaner">House Cleaner</option>
                        <option value="ac-repair">AC Repair</option>
                        <option value="other">Other</option>
                    </select>
                </div>
                <div class="form-group">
                    <label>Experience (Years)</label>
                    <input type="number" id="experience" min="0" max="50">
                </div>
                <div class="form-group">
                    <label>Rate (₹ per hour)</label>
                    <input type="number" id="rate" min="100" max="5000">
                </div>
                <div class="form-group">
                    <label>Live Location</label>
                    <button type="button" id="getLocation" class="btn">📍 Get Current Location</button>
                    <input type="hidden" id="lat">
                    <input type="hidden" id="lng">
                    <p id="locationStatus" style="color: #666; font-size: 14px;"></p>
                </div>
                <div class="form-group">
                    <label>Availability</label>
                    <select id="availability">
                        <option value="online">🟢 Online Now</option>
                        <option value="offline">🔴 Offline</option>
                    </select>
                </div>
                <button type="submit" class="btn">🚀 Register My Service</button>
            </form>
        </div>
        
        <!-- Live Map -->
        <div id="map" class="tab-content">
            <h2>🗺️ Live Providers Map</h2>
            <div id="mapContainer">
                <div id="map" style="height: 500px;"></div>
                <div id="mapLegend" style="margin-top: 15px; padding: 15px; background: white; border-radius: 10px; box-shadow: 0 5px 15px rgba(0,0,0,0.1);">
                    🔴 Offline | 🟢 Online | Click markers for details
                </div>
            </div>
        </div>
        
        <!-- Providers List -->
        <div id="providers" class="tab-content">
            <h2>👥 All Registered Providers</h2>
            <div id="providersList"></div>
        </div>
    </div>

    <script>
        let map, markers = {}, infoWindows = {};
        let providers = [];
        
        function showTab(tabName) {
            document.querySelectorAll('.tab-content').forEach(tab => tab.classList.remove('active'));
            document.querySelectorAll('.tab').forEach(tab => tab.classList.remove('active'));
            document.getElementById(tabName).classList.add('active');
            event.target.classList.add('active');
            if (tabName === 'map') initMap();
            if (tabName === 'providers') loadProviders();
        }
        
        document.getElementById('getLocation').onclick = () => {
            if (navigator.geolocation) {
                document.getElementById('locationStatus').textContent = '🔍 Detecting location...';
                navigator.geolocation.getCurrentPosition(
                    (position) => {
                        document.getElementById('lat').value = position.coords.latitude;
                        document.getElementById('lng').value = position.coords.longitude;
                        document.getElementById('locationStatus').innerHTML = 
                            `✅ Location found: <strong>${position.coords.latitude.toFixed(6)}, ${position.coords.longitude.toFixed(6)}</strong>`;
                    },
                    () => { document.getElementById('locationStatus').textContent = '❌ Location access denied'; }
                );
            }
        };
        
        document.getElementById('registerForm').onsubmit = async (e) => {
            e.preventDefault();
            const formData = {
                name: document.getElementById('name').value,
                phone: document.getElementById('phone').value,
                email: document.getElementById('email').value,
                serviceType: document.getElementById('serviceType').value,
                experience: document.getElementById('experience').value || 0,
                rate: document.getElementById('rate').value || 0,
                lat: document.getElementById('lat').value,
                lng: document.getElementById('lng').value,
                availability: document.getElementById('availability').value,
                timestamp: new Date().toISOString()
            };
            
            if (!formData.lat || !formData.lng) {
                alert('Please get your location first!');
                return;
            }
            
            const response = await fetch('/register', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(formData)
            });
            
            if (response.ok) {
                alert('✅ Service registered successfully!');
                document.getElementById('registerForm').reset();
                document.getElementById('locationStatus').textContent = '';
                loadProviders();
            }
        };
        
        function initMap() {
            map = new google.maps.Map(document.getElementById('map'), {
                zoom: 12,
                center: { lat: 28.6139, lng: 77.2090 }
            });
            loadProvidersOnMap();
        }
        
        async function loadProvidersOnMap() {
            const response = await fetch('/providers');
            providers = await response.json();
            providers.forEach(provider => {
                if (provider.lat && provider.lng) {
                    const marker = new google.maps.Marker({
                        position: { lat: parseFloat(provider.lat), lng: parseFloat(provider.lng) },
                        map: map,
                        title: provider.name,
                        icon: provider.availability === 'online' ? 
                            'https://maps.google.com/mapfiles/ms/icons/green-dot.png' : 
                            'https://maps.google.com/mapfiles/ms/icons/red-dot.png'
                    });
                    const infoContent = `<div style="min-width: 200px;"><h3>${provider.name}</h3><p><strong>Service:</strong> ${provider.serviceType}</p><p><strong>Rate:</strong> ₹${provider.rate}/hr</p><p><strong>Status:</strong> ${provider.availability === 'online' ? '🟢 Online' : '🔴 Offline'}</p><p><strong>Phone:</strong> ${provider.phone}</p></div>`;
                    infoWindows[provider._id] = new google.maps.InfoWindow({ content: infoContent });
                    markers[provider._id] = marker;
                    marker.addListener('click', () => {
                        Object.values(infoWindows).forEach(iw => iw.close());
                        infoWindows[provider._id].open(map, marker);
                        map.setCenter(marker.getPosition());
                        map.setZoom(15);
                    });
                }
            });
        }
        
        async function loadProviders() {
            const response = await fetch('/providers');
            providers = await response.json();
            document.getElementById('providersList').innerHTML = providers.map(p => `
                <div class="provider-card">
                    <div class="provider-info">
                        <div>
                            <div class="provider-name">${p.name}</div>
                            <div>${p.serviceType} | ₹${p.rate}/hr | ${p.experience} yrs exp</div>
                        </div>
                        <div class="provider-status ${p.availability}">
                            ${p.availability === 'online' ? '🟢 Online' : '🔴 Offline'}
                        </div>
                    </div>
                    <div style="margin-top: 15px; padding-top: 15px; border-top: 1px solid #eee;">
                        📍 ${p.lat?.toFixed(4)}, ${p.lng?.toFixed(4)} | 📞 ${p.phone}
                    </div>
                </div>
            `).join('');
        }
    </script>
</body>
</html>
"""

# Load providers from file
def load_providers():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    return []

# Save providers to file
def save_providers(providers):
    with open(DATA_FILE, 'w') as f:
        json.dump(providers, f, indent=2)

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/register', methods=['POST'])
def register_provider():
    data = request.json
    providers = load_providers()
    provider_id = f"prov_{len(providers)}_{int(datetime.now().timestamp())}"
    
    provider = {'_id': provider_id, **data}
    providers.append(provider)
    save_providers(providers)
    
    return jsonify({'success': True, 'id': provider_id})

@app.route('/providers')
def get_providers():
    return jsonify(load_providers())

if __name__ == '__main__':
    if not os.path.exists(DATA_FILE):
        save_providers([])
    print("🚀 Local Service Provider running on http://localhost:5000")
    print("📱 Get Google Maps API Key: https://console.cloud.google.com/")
    app.run(debug=True, host='0.0.0.0', port=5000)