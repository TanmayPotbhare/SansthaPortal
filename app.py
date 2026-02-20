from flask import Flask, render_template, session, redirect, request, url_for, flash, jsonify, blueprints
from multilingualContent import *
import mysql.connector
from keycloak import KeycloakOpenID
from flask import session, redirect, request, url_for


app = Flask(__name__)
app.secret_key = 'jd7w7ywfjn03^#^bcj'



keycloak_openid = KeycloakOpenID(
    server_url="http://localhost:8080/",
    client_id="sanstha-app",
    realm_name="education_login",
    client_secret_key=None  # since client auth is OFF
)



def connect(use_dict=False):
    cnx = mysql.connector.connect(
        user='root',
        password='root',
        host='127.0.0.1',
        database='testdb'
    )
    print("✅ Connected successfully")
    cursor = cnx.cursor(dictionary=use_dict)
    return cnx, cursor


@app.route('/set-language/<lang>')
def set_language(lang):
    if lang in ['marathi', 'english']:
        session['language'] = lang
    return redirect(request.referrer or url_for('homepage'))


@app.route('/')
def homepage():
    language = session.get('language', 'english')
    return render_template('Homepages/homepage.html',
                           multilingual_content=multilingual_content, language=language,
                           title='Homepage')


@app.route('/about-us')
def about_us():
    language = session.get('language', 'english')
    return render_template('Homepages/aboutUs.html',
                           multilingual_content=multilingual_content, language=language,
                           title='About Us')


@app.route('/staff-profile-highlights')
def staff_profile_highlights():
    language = session.get('language', 'english')
    return render_template('Homepages/staff_profile_highlights.html',
                           multilingual_content=multilingual_content, language=language,
                           title='About Us')


@app.route('/login')
def login():
    # user = session.get('user_id')
    language = session.get('language', 'english')

    cnx, cursor = connect(use_dict=True)

    # Check if a record already exists for this user
    cursor.execute("SELECT * FROM testdb.districts")
    district_result = cursor.fetchall()

    # Check if a record already exists for this user
    cursor.execute("SELECT * FROM testdb.states")
    state_result = cursor.fetchall()

    cursor.close()
    cnx.close()
    return render_template('Homepages/login.html',
                           multilingual_content=multilingual_content, language=language,
                           title='Login', district_result=district_result, state_result=state_result)


@app.route('/get-districts/<int:state_id>')
def get_districts(state_id):
    cnx, cursor = connect(use_dict=True)

    cursor.execute("SELECT district_id, district_name FROM testdb.districts WHERE state_id = %s", (state_id,))
    districts = cursor.fetchall()

    cursor.close()
    cnx.close()

    return jsonify(districts)


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('homepage'))


# ==========================================================
# -------- Start Keycloak Integration ----------------------
# @app.route('/login')
# def login():
#     auth_url = keycloak_openid.auth_url(
#         redirect_uri="http://localhost:5000/callback",
#         scope="openid"
#     )
#     return redirect(auth_url)
#
#
# @app.route('/callback')
# def callback():
#     code = request.args.get('code')
#
#     token = keycloak_openid.token(
#         grant_type='authorization_code',
#         code=code,
#         redirect_uri="http://localhost:5000/callback"
#     )
#
#     userinfo = keycloak_openid.userinfo(token['access_token'])
#
#     # Store tokens properly
#     session['user_id'] = userinfo['preferred_username']
#     session['email'] = userinfo.get('email')
#     session['id_token'] = token['id_token']   # 🔥 ADD THIS
#
#     return redirect(url_for('staff_dashboard'))
#
#
#
# @app.route('/logout')
# def logout():
#     id_token = session.get('id_token')
#
#     session.clear()
#
#     logout_url = (
#         "http://localhost:8080/realms/education_login/protocol/openid-connect/logout"
#         f"?post_logout_redirect_uri=http://127.0.0.1:5000"
#         f"&id_token_hint={id_token}"
#     )
#
#     return redirect(logout_url)

# -------- End Keycloak Integration ----------------------
# ========================================================



@app.route('/submit-login', methods=['GET', 'POST'])
def submit_login():
    if request.method == 'POST':
        user_id = request.form['user_id']
        password = request.form['password']

        cnx, cursor = connect(use_dict=True)

        # Check if a record already exists for this user
        cursor.execute("SELECT * FROM login WHERE user_id = %s", (user_id,))
        user_result = cursor.fetchone()

        cursor.close()
        cnx.close()

        if not user_result:
            flash("User not found", "danger")
            return redirect(url_for('login'))

        if user_result['password'] != password:
            flash("Invalid password", "danger")
            return redirect(url_for('login'))

        # ✅ Successful login
        session['user_id'] = user_id
        flash("Login successful", "success")
        return redirect(url_for('staff_dashboard'))

    return redirect(url_for('login'))


@app.route('/staff-dashboard')
def staff_dashboard():
    user_id = session.get('user_id')
    if not user_id:
        flash("Please login first", "warning")
        return redirect(url_for('login'))

    # language = session.get('language', 'english')
    cnx, cursor = connect(use_dict=True)

    # Check if a record already exists for this user
    cursor.execute("SELECT * FROM login WHERE user_id = %s", (user_id,))
    user_result = cursor.fetchone()

    cursor.close()
    cnx.close()
    return render_template('Staff_Dashboard/staff_dashboard.html', result=user_result)



if __name__ == "__main__":
    app.run(debug=True)