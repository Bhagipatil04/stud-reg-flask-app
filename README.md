# Flask-Based Student Registration Web Application

A web application built with **Python (Flask)**, **HTML/CSS/JavaScript**, and **MySQL**, designed for automated deployment on an **AWS Free Tier EC2** instance using **Jenkins**.

- **GitHub Repository:** `https://github.com/<YOUR-GITHUB-USERNAME>/stud-reg-flask-app`
- **Deployment URL (while EC2 is running):** `http://<EC2-PUBLIC-IP>:5000`

## Project Overview
Students can submit their details through a validated web form. Submissions are stored persistently in MySQL, confirmed via UI flash messages, displayed in an HTML table, and can be edited or deleted directly from the browser.

## Features
- Registration form with **Name**, **Email**, **Phone Number**, **Course**, and **Address**
- Client-side validation (HTML5 attributes + `static/validate.js`) and server-side Python validation
- Persistent MySQL storage via parameterized `PyMySQL` queries
- Flash success and error messages on the UI
- Tabular retrieval page (`/students`) with total record count
- **Edit** (`/edit/<id>`) and **Delete** (`/delete/<id>`) actions for existing student records
- Responsive custom CSS styling with no external CDN dependencies
- Health check endpoint (`/health`) for Jenkins deployment verification
- Ready for both **Jenkins Freestyle** (`deploy.sh`) and **Pipeline** (`Jenkinsfile`) jobs

## Technology Stack
- **Frontend:** HTML5, CSS3, Vanilla JavaScript
- **Backend:** Python 3, Flask
- **Database:** MySQL (`PyMySQL` + `cryptography`)
- **CI/CD & Hosting:** Git, GitHub, Jenkins, AWS EC2 (Ubuntu LTS)

## Project Structure & Components
```text
stud-reg-flask-app/
├── app.py                # Flask routes, validation, MySQL CRUD, /health check
├── requirements.txt      # Python dependencies (Flask, PyMySQL, cryptography)
├── schema.sql            # MySQL database and students table DDL
├── deploy.sh             # Jenkins deployment script (venv, restart, health check)
├── Jenkinsfile           # Declarative Jenkins pipeline definition
├── .env.example          # Environment variable template
├── .gitignore            # Excludes venv, caches, .env, and app.log
├── static/
│   ├── style.css         # Responsive form, table, and alert styles
│   └── validate.js       # Client-side trimming, numeric phone filter, submit check
├── templates/
│   ├── index.html        # Student registration form
│   ├── edit.html         # Edit student record form
│   └── students.html     # Registered students HTML table with Edit/Delete
└── screenshots/          # Add application and Jenkins screenshots here
```

## Validation Rules
| Field | Rule |
| --- | --- |
| Name | Required, 2–100 chars, letters/spaces/dots/apostrophes/hyphens |
| Email | Required, valid email format, max 100 chars |
| Phone | Required, exactly 10 numeric digits |
| Course | Required, selected from predefined course list |
| Address | Required, 5–500 chars |

## Local Setup Instructions
1. Clone the repository and create a virtual environment:
   ```bash
   git clone https://github.com/<YOUR-GITHUB-USERNAME>/stud-reg-flask-app.git
   cd stud-reg-flask-app
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
2. Configure MySQL using `schema.sql` and create a database user matching `.env.example` (or copy `.env.example` to `.env` and update credentials).
3. Run the application:
   ```bash
   python app.py
   ```
4. Open `http://localhost:5000` in your browser.

## AWS EC2 Free Tier + Jenkins Deployment Steps
1. **Launch EC2:** Ubuntu LTS (`t2.micro` or `t3.micro`). Security Group inbound rules: port `22` (My IP), `8080` (My IP for Jenkins), `5000` (My IP or temporary `0.0.0.0/0` for demo).
2. **Add 2 GB swap & install packages:**
   ```bash
   sudo fallocate -l 2G /swapfile && sudo chmod 600 /swapfile && sudo mkswap /swapfile && sudo swapon /swapfile
   sudo apt update
   sudo apt install -y git wget curl python3 python3-venv python3-pip mysql-server fontconfig openjdk-21-jre
   ```
3. **Configure MySQL:**
   ```bash
   sudo systemctl enable --now mysql
   sudo mysql -e "CREATE DATABASE IF NOT EXISTS student_db;"
   sudo mysql -e "CREATE USER IF NOT EXISTS 'flaskuser'@'localhost' IDENTIFIED BY 'StrongPass123!';"
   sudo mysql -e "CREATE USER IF NOT EXISTS 'flaskuser'@'127.0.0.1' IDENTIFIED BY 'StrongPass123!';"
   sudo mysql -e "GRANT ALL PRIVILEGES ON student_db.* TO 'flaskuser'@'localhost';"
   sudo mysql -e "GRANT ALL PRIVILEGES ON student_db.* TO 'flaskuser'@'127.0.0.1';"
   sudo mysql -e "FLUSH PRIVILEGES;"
   sudo mysql student_db < schema.sql
   ```
   *(If you use a different password, export `DB_PASSWORD` or place a `.env` file in the Jenkins workspace.)*
4. **Install Jenkins LTS** (using the current repository signing key from `https://pkg.jenkins.io/debian-stable/`), unlock it at `http://<EC2-PUBLIC-IP>:8080`, and install suggested plugins.
5. **Create a Jenkins Job** pointing to your forked GitHub repository:
   - **Freestyle project:** Add **Execute shell** build step:
     ```bash
     chmod +x deploy.sh && ./deploy.sh
     ```
   - **Pipeline project:** Select **Pipeline script from SCM** → **Git** → Script Path `Jenkinsfile`.
6. **Build & Verify:** Run **Build Now**. Open `http://<EC2-PUBLIC-IP>:5000` to test registration, view records at `/students`, and test Edit/Delete.
7. **Cleanup:** Terminate the EC2 instance after taking screenshots so it does not consume Free Tier hours or credits.

## Screenshots
Save screenshots inside the `screenshots/` folder and link them here:
- Registration Form: `screenshots/registration_form.png`
- Success Flash Message: `screenshots/success_message.png`
- Registered Students Table: `screenshots/students_table.png`
- Edit Student Page: `screenshots/edit_student.png`
- Jenkins Build Success: `screenshots/jenkins_build.png`
