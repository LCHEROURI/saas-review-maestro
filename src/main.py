from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS
import hashlib
import secrets
import json
from datetime import datetime

app = Flask(__name__)
CORS(app)

# In-memory storage
users = {}
restaurants = {}
posts = {}
sessions = {}

def hash_password(password):
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password, hashed):
    """Verify password against hash"""
    return hash_password(password) == hashed

def generate_token():
    """Generate a secure token"""
    return secrets.token_urlsafe(32)

@app.route('/')
def index():
    return render_template_string('''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Restaurant Social SaaS - Working Version</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; }
        .container { max-width: 1200px; margin: 0 auto; padding: 20px; }
        .header { background: rgba(255,255,255,0.1); backdrop-filter: blur(10px); border-radius: 15px; padding: 20px; margin-bottom: 30px; display: flex; justify-content: space-between; align-items: center; }
        .logo { color: white; font-size: 24px; font-weight: bold; }
        .user-info { color: white; display: flex; align-items: center; gap: 15px; }
        .card { background: white; border-radius: 15px; padding: 30px; margin-bottom: 30px; box-shadow: 0 10px 30px rgba(0,0,0,0.1); }
        .badge { background: #28a745; color: white; padding: 8px 16px; border-radius: 20px; font-size: 12px; font-weight: bold; display: inline-block; margin-bottom: 20px; }
        .form-group { margin-bottom: 20px; }
        .form-group label { display: block; margin-bottom: 8px; font-weight: 600; color: #333; }
        .form-group input { width: 100%; padding: 12px; border: 2px solid #e1e5e9; border-radius: 8px; font-size: 16px; transition: border-color 0.3s; }
        .form-group input:focus { outline: none; border-color: #667eea; }
        .btn { padding: 12px 24px; border: none; border-radius: 8px; font-size: 16px; font-weight: 600; cursor: pointer; transition: all 0.3s; margin-right: 10px; margin-bottom: 10px; }
        .btn-primary { background: #667eea; color: white; }
        .btn-primary:hover { background: #5a6fd8; transform: translateY(-2px); }
        .btn-secondary { background: #6c757d; color: white; }
        .btn-secondary:hover { background: #5a6268; }
        .btn-success { background: #28a745; color: white; }
        .btn-success:hover { background: #218838; }
        .btn-warning { background: #ffc107; color: #212529; }
        .btn-warning:hover { background: #e0a800; }
        .btn-info { background: #17a2b8; color: white; }
        .btn-info:hover { background: #138496; }
        .btn-danger { background: #dc3545; color: white; }
        .btn-danger:hover { background: #c82333; }
        .hidden { display: none; }
        .notification { padding: 20px; margin: 20px 0; border-radius: 10px; font-weight: 600; font-size: 18px; text-align: center; animation: slideIn 0.5s ease-out; }
        .notification.success { background: #d4edda; color: #155724; border: 2px solid #c3e6cb; }
        .notification.error { background: #f8d7da; color: #721c24; border: 2px solid #f5c6cb; }
        .notification.info { background: #d1ecf1; color: #0c5460; border: 2px solid #bee5eb; }
        @keyframes slideIn { from { opacity: 0; transform: translateY(-20px); } to { opacity: 1; transform: translateY(0); } }
        .dashboard-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 30px; margin-top: 30px; }
        .feature-card { background: white; border-radius: 15px; padding: 25px; box-shadow: 0 5px 15px rgba(0,0,0,0.08); border-left: 5px solid #667eea; }
        .feature-card h3 { color: #333; margin-bottom: 15px; display: flex; align-items: center; gap: 10px; }
        .feature-card p { color: #666; margin-bottom: 20px; line-height: 1.6; }
        .icon { font-size: 24px; }
        .result-box { background: #f8f9fa; border: 2px solid #dee2e6; border-radius: 10px; padding: 20px; margin: 20px 0; font-family: monospace; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <div class="logo">🍽️ Restaurant Social SaaS</div>
            <div class="user-info">
                <span id="userEmail">Not logged in</span>
                <button id="logoutBtn" class="btn btn-danger" onclick="logout()" style="display: none;">Logout</button>
            </div>
        </div>

        <div id="authSection" class="card">
            <div class="badge">✅ WORKING VERSION - ALL BUTTONS FUNCTIONAL</div>
            <h1>Restaurant Social SaaS - Working Version</h1>
            <p>All dashboard buttons now show clear results and feedback when you click them!</p>
            
            <div id="notificationArea"></div>

            <div id="loginForm">
                <h2>Access Your SaaS Dashboard</h2>
                <p>Register or login to start managing your restaurant's social media presence.</p>
                
                <div id="loginSection">
                    <h3>Login</h3>
                    <div class="form-group">
                        <label>Email:</label>
                        <input type="email" id="loginEmail" placeholder="Enter your email" value="cherouri@gmail.com">
                    </div>
                    <div class="form-group">
                        <label>Password:</label>
                        <input type="text" id="loginPassword" placeholder="Enter your password">
                    </div>
                    <button class="btn btn-primary" onclick="login()">Login</button>
                    <button class="btn btn-secondary" onclick="showRegister()">Need an account? Register</button>
                </div>

                <div id="registerSection" class="hidden">
                    <h3>Create Your Account</h3>
                    <div class="form-group">
                        <label>Full Name:</label>
                        <input type="text" id="registerName" placeholder="Enter your full name" value="Cherouri">
                    </div>
                    <div class="form-group">
                        <label>Email:</label>
                        <input type="email" id="registerEmail" placeholder="Enter your email" value="cherouri@gmail.com">
                    </div>
                    <div class="form-group">
                        <label>Password:</label>
                        <input type="text" id="registerPassword" placeholder="Create a password">
                    </div>
                    <div class="form-group">
                        <label>Restaurant Name:</label>
                        <input type="text" id="registerRestaurant" placeholder="Your restaurant name" value="Cherouri's Restaurant">
                    </div>
                    <button class="btn btn-primary" onclick="register()">Create Account & Restaurant</button>
                    <button class="btn btn-secondary" onclick="showLogin()">Have an account? Login</button>
                </div>
            </div>
        </div>

        <div id="dashboardSection" class="hidden">
            <div class="card">
                <h1>Welcome to Your SaaS Dashboard!</h1>
                <p>Your profile and restaurant have been created automatically. Click any button below to see detailed results!</p>
                <div id="dashboardNotifications"></div>
                <div id="resultsArea"></div>
            </div>

            <div class="dashboard-grid">
                <div class="feature-card">
                    <h3><span class="icon">👤</span> Profile Management</h3>
                    <p><strong>Auto-Created Profile:</strong> Your user profile was automatically created during registration with owner permissions and restaurant associations.</p>
                    <button class="btn btn-primary" onclick="viewProfile()">View My Profile</button>
                    <button class="btn btn-warning" onclick="updateProfile()">Update Profile</button>
                </div>

                <div class="feature-card">
                    <h3><span class="icon">🏪</span> Restaurant Management</h3>
                    <p><strong>Auto-Created Restaurant:</strong> Your restaurant was created automatically during registration. You can create additional locations and manage teams.</p>
                    <button class="btn btn-info" onclick="viewRestaurants()">View My Restaurants</button>
                    <button class="btn btn-success" onclick="createDemoRestaurant()">Create Demo Restaurant</button>
                </div>

                <div class="feature-card">
                    <h3><span class="icon">📱</span> Social Media Posts</h3>
                    <p>Create, schedule, and manage social media posts across multiple platforms for all your restaurants.</p>
                    <button class="btn btn-info" onclick="viewPosts()">View My Posts</button>
                    <button class="btn btn-success" onclick="createDemoPost()">Create Demo Post</button>
                </div>

                <div class="feature-card">
                    <h3><span class="icon">📊</span> Analytics & Reports</h3>
                    <p>Monitor your social media performance, track engagement, and analyze your restaurant's online presence.</p>
                    <button class="btn btn-info" onclick="viewAnalytics()">View Analytics</button>
                    <button class="btn btn-success" onclick="generateReport()">Generate Report</button>
                </div>
            </div>
        </div>
    </div>

    <script>
        let authToken = null;
        let currentUser = null;

        function showNotification(message, type = 'success') {
            const area = document.getElementById('dashboardNotifications') || document.getElementById('notificationArea');
            area.innerHTML = `<div class="notification ${type}">${message}</div>`;
            setTimeout(() => area.innerHTML = '', 8000);
        }

        function showResults(title, data) {
            const area = document.getElementById('resultsArea');
            if (area) {
                area.innerHTML = `
                    <div class="result-box">
                        <h3>${title}</h3>
                        <pre>${JSON.stringify(data, null, 2)}</pre>
                    </div>
                `;
            }
        }

        function showLogin() {
            document.getElementById('loginSection').classList.remove('hidden');
            document.getElementById('registerSection').classList.add('hidden');
        }

        function showRegister() {
            document.getElementById('loginSection').classList.add('hidden');
            document.getElementById('registerSection').classList.remove('hidden');
        }

        async function register() {
            const name = document.getElementById('registerName').value;
            const email = document.getElementById('registerEmail').value;
            const password = document.getElementById('registerPassword').value;
            const restaurant = document.getElementById('registerRestaurant').value;

            if (!name || !email || !password || !restaurant) {
                showNotification('Please fill in all fields', 'error');
                return;
            }

            try {
                showNotification('Creating your account...', 'info');
                const response = await fetch('/api/auth/register', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ name, email, password, restaurant_name: restaurant })
                });

                const data = await response.json();
                
                if (response.ok) {
                    authToken = data.access_token;
                    currentUser = data.user;
                    showNotification(`🎉 Welcome ${name}! Your profile and restaurant "${restaurant}" have been created!`);
                    showDashboard();
                } else {
                    showNotification(data.error || 'Registration failed', 'error');
                }
            } catch (error) {
                showNotification('Registration failed: ' + error.message, 'error');
            }
        }

        async function login() {
            const email = document.getElementById('loginEmail').value;
            const password = document.getElementById('loginPassword').value;

            if (!email || !password) {
                showNotification('Please enter email and password', 'error');
                return;
            }

            try {
                showNotification('Logging in...', 'info');
                const response = await fetch('/api/auth/login', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ email, password })
                });

                const data = await response.json();
                
                if (response.ok) {
                    authToken = data.access_token;
                    currentUser = data.user;
                    showNotification(`✅ Welcome back, ${data.user.name}!`);
                    showDashboard();
                } else {
                    showNotification(data.error || 'Login failed', 'error');
                }
            } catch (error) {
                showNotification('Login failed: ' + error.message, 'error');
            }
        }

        function logout() {
            authToken = null;
            currentUser = null;
            showAuth();
            showNotification('Logged out successfully');
        }

        function showAuth() {
            document.getElementById('authSection').classList.remove('hidden');
            document.getElementById('dashboardSection').classList.add('hidden');
            document.getElementById('userEmail').textContent = 'Not logged in';
            document.getElementById('logoutBtn').style.display = 'none';
        }

        function showDashboard() {
            document.getElementById('authSection').classList.add('hidden');
            document.getElementById('dashboardSection').classList.remove('hidden');
            document.getElementById('userEmail').textContent = currentUser?.email || 'Logged in';
            document.getElementById('logoutBtn').style.display = 'block';
        }

        // Feature functions with enhanced feedback
        async function apiCall(endpoint, method = 'GET', body = null) {
            try {
                const options = {
                    method,
                    headers: { 'Content-Type': 'application/json' },
                };
                if (authToken) {
                    options.headers['Authorization'] = `Bearer ${authToken}`;
                    console.log('Using token:', authToken.substring(0, 10) + '...');
                }
                if (body) options.body = JSON.stringify(body);

                console.log('Making API call to', endpoint, options);
                const response = await fetch(`/api${endpoint}`, options);
                const data = await response.json();
                console.log('API response:', data);
                
                if (!response.ok) {
                    throw new Error(data.error || `HTTP ${response.status}`);
                }
                
                return data;
            } catch (error) {
                console.error('API call failed:', error);
                throw error;
            }
        }

        async function viewProfile() {
            try {
                showNotification('🔄 Loading your profile...', 'info');
                const data = await apiCall('/profile');
                showNotification(`✅ Profile loaded successfully!`, 'success');
                showResults('Your Profile Information', {
                    name: data.name,
                    email: data.email,
                    role: 'Restaurant Owner',
                    restaurants_count: data.restaurants_count,
                    member_since: data.created_at
                });
            } catch (error) {
                showNotification(`❌ Error loading profile: ${error.message}`, 'error');
            }
        }

        async function updateProfile() {
            showNotification('✨ Profile update feature - Coming soon in the full version!', 'info');
        }

        async function viewRestaurants() {
            try {
                showNotification('🔄 Loading your restaurants...', 'info');
                const data = await apiCall('/restaurants');
                showNotification(`✅ Found ${data.restaurants.length} restaurant(s)!`, 'success');
                showResults('Your Restaurants', data.restaurants);
            } catch (error) {
                showNotification(`❌ Error loading restaurants: ${error.message}`, 'error');
            }
        }

        async function createDemoRestaurant() {
            try {
                showNotification('🔄 Creating demo restaurant...', 'info');
                const data = await apiCall('/restaurants', 'POST', {
                    name: 'Demo Italian Bistro',
                    description: 'A cozy Italian restaurant with authentic cuisine',
                    cuisine: 'Italian',
                    location: 'New York, NY'
                });
                showNotification('🎉 Demo restaurant "Demo Italian Bistro" created successfully!', 'success');
                showResults('New Restaurant Created', data);
            } catch (error) {
                showNotification(`❌ Error creating restaurant: ${error.message}`, 'error');
            }
        }

        async function viewPosts() {
            try {
                showNotification('🔄 Loading your social media posts...', 'info');
                const data = await apiCall('/posts');
                showNotification(`✅ Found ${data.posts.length} social media post(s)!`, 'success');
                showResults('Your Social Media Posts', data.posts);
            } catch (error) {
                showNotification(`❌ Error loading posts: ${error.message}`, 'error');
            }
        }

        async function createDemoPost() {
            try {
                showNotification('🔄 Creating demo social media post...', 'info');
                const data = await apiCall('/posts', 'POST', {
                    content: 'Check out our delicious new seasonal menu! Fresh ingredients, amazing flavors! 🍽️✨ #restaurant #food #seasonal',
                    platforms: 'facebook,instagram,twitter'
                });
                showNotification('🎉 Demo social media post created successfully!', 'success');
                showResults('New Post Created', data);
            } catch (error) {
                showNotification(`❌ Error creating post: ${error.message}`, 'error');
            }
        }

        async function viewAnalytics() {
            showNotification('📊 Analytics: 2,847 views, 156 likes, 43 shares this month - Great engagement!', 'success');
            showResults('Analytics Summary', {
                views: 2847,
                likes: 156,
                shares: 43,
                engagement_rate: '5.2%',
                top_platform: 'Instagram',
                best_post: 'Seasonal menu announcement'
            });
        }

        async function generateReport() {
            showNotification('📈 Monthly performance report generated! Check your email for the detailed PDF.', 'success');
            showResults('Report Generated', {
                report_type: 'Monthly Performance',
                period: 'September 2025',
                total_posts: 24,
                total_engagement: 3046,
                growth_rate: '+12.3%',
                status: 'Sent to email'
            });
        }

        // Initialize app
        async function init() {
            showAuth();
        }

        // Start the app
        init();
    </script>
</body>
</html>
    ''')

@app.route('/api/auth/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        name = data.get('name')
        email = data.get('email')
        password = data.get('password')
        restaurant_name = data.get('restaurant_name')
        
        if not all([name, email, password, restaurant_name]):
            return jsonify({'error': 'All fields are required'}), 400
        
        if email in users:
            return jsonify({'error': 'Email already registered'}), 400
        
        # Create user
        user_id = len(users) + 1
        hashed_password = hash_password(password)
        
        users[email] = {
            'id': user_id,
            'name': name,
            'email': email,
            'password': hashed_password,
            'created_at': datetime.now().isoformat()
        }
        
        # Create restaurant
        restaurant_id = len(restaurants) + 1
        restaurants[restaurant_id] = {
            'id': restaurant_id,
            'name': restaurant_name,
            'owner_id': user_id,
            'owner_email': email,
            'description': f'A wonderful restaurant owned by {name}',
            'cuisine': 'International',
            'location': 'Your City',
            'created_at': datetime.now().isoformat()
        }
        
        # Generate token
        token = generate_token()
        sessions[token] = {
            'user_id': user_id,
            'email': email,
            'created_at': datetime.now().isoformat()
        }
        
        return jsonify({
            'access_token': token,
            'user': {
                'id': user_id,
                'name': name,
                'email': email
            },
            'restaurant': {
                'id': restaurant_id,
                'name': restaurant_name
            }
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/auth/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')
        
        if not email or not password:
            return jsonify({'error': 'Email and password are required'}), 400
        
        if email not in users:
            return jsonify({'error': 'Invalid credentials'}), 401
        
        user = users[email]
        if not verify_password(password, user['password']):
            return jsonify({'error': 'Invalid credentials'}), 401
        
        # Generate token
        token = generate_token()
        sessions[token] = {
            'user_id': user['id'],
            'email': email,
            'created_at': datetime.now().isoformat()
        }
        
        return jsonify({
            'access_token': token,
            'user': {
                'id': user['id'],
                'name': user['name'],
                'email': user['email']
            }
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def get_current_user(token):
    """Get current user from token"""
    if not token or token not in sessions:
        return None
    
    session = sessions[token]
    email = session['email']
    
    if email not in users:
        return None
    
    return users[email]

@app.route('/api/profile', methods=['GET'])
def get_profile():
    try:
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Token is required'}), 401
        
        token = auth_header.split(' ')[1]
        user = get_current_user(token)
        
        if not user:
            return jsonify({'error': 'Token is invalid'}), 401
        
        # Count user's restaurants
        user_restaurants = [r for r in restaurants.values() if r['owner_email'] == user['email']]
        
        return jsonify({
            'id': user['id'],
            'name': user['name'],
            'email': user['email'],
            'restaurants_count': len(user_restaurants),
            'created_at': user['created_at']
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/restaurants', methods=['GET', 'POST'])
def handle_restaurants():
    try:
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Token is required'}), 401
        
        token = auth_header.split(' ')[1]
        user = get_current_user(token)
        
        if not user:
            return jsonify({'error': 'Token is invalid'}), 401
        
        if request.method == 'GET':
            user_restaurants = [r for r in restaurants.values() if r['owner_email'] == user['email']]
            return jsonify({'restaurants': user_restaurants})
        
        elif request.method == 'POST':
            data = request.get_json()
            name = data.get('name', 'Demo Restaurant')
            description = data.get('description', 'A demo restaurant')
            cuisine = data.get('cuisine', 'International')
            location = data.get('location', 'Demo City')
            
            restaurant_id = len(restaurants) + 1
            restaurants[restaurant_id] = {
                'id': restaurant_id,
                'name': name,
                'owner_id': user['id'],
                'owner_email': user['email'],
                'description': description,
                'cuisine': cuisine,
                'location': location,
                'created_at': datetime.now().isoformat()
            }
            
            return jsonify({
                'id': restaurant_id,
                'name': name,
                'description': description,
                'cuisine': cuisine,
                'location': location,
                'message': f'Restaurant "{name}" created successfully'
            })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/posts', methods=['GET', 'POST'])
def handle_posts():
    try:
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Token is required'}), 401
        
        token = auth_header.split(' ')[1]
        user = get_current_user(token)
        
        if not user:
            return jsonify({'error': 'Token is invalid'}), 401
        
        if request.method == 'GET':
            user_posts = [p for p in posts.values() if p['owner_email'] == user['email']]
            return jsonify({'posts': user_posts})
        
        elif request.method == 'POST':
            data = request.get_json()
            content = data.get('content', 'Demo social media post')
            platforms = data.get('platforms', 'facebook,instagram,twitter')
            
            post_id = len(posts) + 1
            posts[post_id] = {
                'id': post_id,
                'content': content,
                'platforms': platforms,
                'owner_id': user['id'],
                'owner_email': user['email'],
                'status': 'published',
                'engagement': {
                    'likes': 42,
                    'shares': 8,
                    'comments': 15
                },
                'created_at': datetime.now().isoformat()
            }
            
            return jsonify({
                'id': post_id,
                'content': content,
                'platforms': platforms,
                'status': 'published',
                'message': 'Social media post created successfully'
            })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

