from flask import Flask, request, render_template_string, render_template
import os

app = Flask(__name__, template_folder='../templates', static_folder='../static')

# Secret key for the session - standard Flask setup
app.config['SECRET_KEY'] = 'some_super_secret_key_12345!'

# Modern security filter - no dots, underscores or square brackets
# This is where the challenge lies.
BLACKLIST = ['.', '_', '[', ']']

def check_payload(payload):
    for char in BLACKLIST:
        if char in payload:
            return False
    return True

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        name = request.form.get('name', 'Anonymous')
        job = request.form.get('job', 'Professional')
        bio = request.form.get('bio', '')
        
        if not check_payload(bio):
            return render_template('index.html', error="Security Audit: Your bio contains forbidden characters."), 403
            
        try:
            # Dynamically rendering the user-provided bio to allow custom styles
            # This is the entry point for SSTI.
            template = f"""
            <div class="card">
                <h2>{name}</h2>
                <h3>{job}</h3>
                <div class="bio">{bio}</div>
            </div>
            """
            preview = render_template_string(template)
            return render_template('index.html', preview=preview)
        except:
            # Generic error to not leak too much but acknowledge a failure
            return render_template('index.html', error="Template Rendering Error: Check your tags."), 500
            
    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True)
