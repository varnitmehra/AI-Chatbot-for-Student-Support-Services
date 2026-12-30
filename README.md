 <div align="center">

# AI-Based Student Support Chatbot

### An intelligent platform for student queries, academic assistance, and administrative support.

A web-based chatbot designed to make student support services more accessible through AI-powered conversations and a dedicated administration dashboard.

<br>

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)
![Flask](https://img.shields.io/badge/Flask-Web%20Framework-black?logo=flask)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite)
![Gemini](https://img.shields.io/badge/AI-Google%20Gemini-8E75B2)
![Status](https://img.shields.io/badge/Project-Academic%20Project-success)

</div>

---

## 01. Project Overview

Students often need quick answers regarding academic activities, college procedures, examinations, attendance, and other institutional services. Finding the correct information can sometimes require visiting different departments or waiting for administrative assistance.

The **AI-Based Student Support Chatbot** provides a centralized platform where students can ask questions and receive responses through an AI-powered conversational interface.

The application uses Google's Gemini API to generate responses and maintains a database of conversations. It also provides an administrative dashboard through which administrators can manage FAQs, monitor unanswered questions, and review student conversations.

The system is designed to provide assistance beyond a fixed list of frequently asked questions.

## 02. Screenshots

The following screenshots provide a visual overview of the application's interface and its student and administrator functionality.

### Application Home Page

![Application Home Page](screenshots/front%20page.png)

### Student Interface

![Student Interface](screenshots/student%20page.png)

### Administration Dashboard

![Administration Dashboard](screenshots/admin%20dashboard.png)

## 03. Key Features

### Student Portal

- **Student Registration:** Students can create their accounts to access the platform.
- **Secure Login:** Authentication system for registered students.
- **AI-Powered Chat:** Ask questions in natural language and receive AI-generated responses.
- **Conversation Context:** Maintains recent conversation context to support follow-up questions.
- **Chat History:** Previous conversations are stored and can be accessed later.
- **FAQ Assistance:** Uses stored FAQs as an additional source of information.
- **Unanswered Query Tracking:** Questions that cannot be answered are recorded for administrative review.

### Administration Portal

- **Admin Authentication:** Separate login access for administrators.
- **Dashboard Overview:** View important information about students, FAQs, conversations, and unanswered queries.
- **FAQ Management:** Add, view, update, and delete frequently asked questions.
- **Unanswered Questions:** Review questions that need additional information.
- **Student Management:** Browse and search registered student accounts.
- **Conversation Monitoring:** View conversations associated with individual students.
- **Account Management:** Remove student accounts when required.

### Additional Capabilities

- Password hashing using Werkzeug.
- Database-backed user and conversation management.
- Basic keyword-based FAQ fallback when AI responses are unavailable.
- Special handling for certain distress-related keywords.
- CSRF protection through Flask-WTF.
- Responsive interface with CSS animations.
- Reduced-motion support for accessibility.

## 04. How the System Works

The application combines Flask, SQLite, the Gemini API, and a browser-based interface.

```mermaid
flowchart TD
    A([Student Opens Website]) --> B[Student Login / Registration]
    B --> C[Chat Interface]
    C --> D[Student Enters Question]
    D --> E[Flask Backend]
    E --> F{Distress Keyword Check}
    F -->|Matched| G[Special Support Response]
    F -->|Not Matched| H[Retrieve Recent Chat Context and FAQs]
    H --> I[Send Request to Gemini API]
    I --> J{AI Response Available?}
    J -->|Yes| K[Generate AI Response]
    J -->|No| L[Keyword-Based FAQ Fallback]
    L --> M{Relevant FAQ Found?}
    M -->|Yes| N[Return FAQ Response]
    M -->|No| O[Record Unanswered Question]
    K --> P[Save Conversation]
    G --> P
    N --> P
    O --> P
    P --> Q[Display Response to Student]
```

## 05. Technology Stack

| Component | Technology | Purpose |
|---|---|---|
| Backend | Python | Application logic |
| Web Framework | Flask | Routing and server-side processing |
| AI Integration | Google Gemini API | Natural-language response generation |
| Database | SQLite | Store users, FAQs, and conversations |
| Frontend | HTML5 | Page structure |
| Styling | CSS3 | Interface design and animations |
| Templating | Jinja2 | Dynamic HTML rendering |
| Authentication | Werkzeug | Password hashing |
| Security | Flask-WTF | CSRF protection |
| Environment | python-dotenv | Environment variable management |

## 06. Project Structure

```text
AI-Chatbot-for-Student-Support-Services/
│
├── app.py
├── chatbot.py
├── db.py
├── create_admin.py
│
├── templates/
│   ├── base.html
│   ├── auth.html
│   ├── chat.html
│   ├── admin.html
│   ├── students.html
│   ├── chat_history.html
│   └── student_chats.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── images/
│       └── aktu_logo.png
│
├── screenshots/
│   ├── admin dashboard.png
│   ├── front page.png
│   └── student page.png
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

**Note:** The `.env` file is created locally during setup and is intentionally excluded from version control. The `.env.example` file provides the required configuration template.

## 07. Installation and Setup

Follow these steps to run the project locally on Windows.

### Step 1 — Clone the Repository

Open Command Prompt or the VS Code terminal and execute:

```bash
git clone https://github.com/varnitmehra/AI-Chatbot-for-Student-Support-Services.git
```

Navigate to the project directory:

```bash
cd AI-Chatbot-for-Student-Support-Services
```

### Step 2 — Create a Virtual Environment

```bash
py -m venv venv
```

Activate the environment:

```bash
venv\Scripts\activate
```

### Step 3 — Install Dependencies

Upgrade pip:

```bash
python -m pip install --upgrade pip
```

Install the project dependencies:

```bash
python -m pip install -r requirements.txt
```

### Step 4 — Configure Environment Variables

Create a file named `.env` in the root directory of the project.

You can use `.env.example` as a reference for the required variables.

Add the following configuration:

```env
SECRET_KEY=your_secure_flask_secret_key
GEMINI_API_KEY=your_google_gemini_api_key
MODEL_NAME=your_available_gemini_model
```

Replace the placeholder values with your actual credentials.

**Important:**

- Generate your Gemini API key through Google AI Studio.
- Use a Gemini model that is available to your API account.
- Never upload your `.env` file to GitHub.
- Keep your API credentials private.

### Step 5 — Initialize the Database

The application uses SQLite to store student information, FAQs, and chat conversations.

If your application does not automatically initialize the database, run:

```bash
python -c "from db import init_db; init_db(); print('Database initialized successfully')"
```

The database file is named:

```text
support.db
```

### Step 6 — Create an Administrator Account

Run the administrator creation script:

```bash
python create_admin.py
```

Follow the instructions displayed in the terminal to create your administrator account.

### Step 7 — Start the Application

Execute:

```bash
python app.py
```

Once the Flask development server starts, open your browser and visit:

**http://127.0.0.1:5000/**

The application should now be accessible locally.

## 08. Application Usage

### For Students

1. Open the application in your browser.
2. Register a new student account.
3. Log in using your credentials.
4. Navigate to the chatbot interface.
5. Enter your question in the chat box.
6. Receive an AI-generated response.
7. Continue the conversation with follow-up questions.
8. Access previous conversations through chat history.

### For Administrators

1. Open the administrator login page.
2. Log in using the administrator credentials.
3. Access the administration dashboard.
4. Monitor registered students and conversations.
5. Manage the FAQ database.
6. Review unanswered student questions.
7. Add new FAQs to improve the available support information.
8. View individual student conversations when necessary.

## 09. Database Design

SQLite is used as the application's database.

The main database tables include:

| Table | Description |
|---|---|
| `users` | Stores registered student and administrator accounts |
| `faqs` | Stores frequently asked questions and their answers |
| `chats` | Stores student conversation records |
| `unanswered` | Stores questions requiring administrative review |

The database allows the application to maintain user accounts, preserve conversations, and support administrative operations.

## 10. Security and Privacy

The application incorporates several basic security measures:

- Passwords are hashed using Werkzeug rather than stored as plain text.
- Flask sessions are used for authenticated access.
- Administrative routes are protected by role-based checks.
- CSRF protection is implemented using Flask-WTF.
- Sensitive configuration values are maintained in environment variables.
- Database files and virtual environments remain outside version control.

**Security recommendation:** Use a strong Flask secret key, protect your Gemini API key, and configure secure session-cookie settings before deploying the application publicly.

## 11. Troubleshooting

| Problem | Possible Solution |
|---|---|
| `ModuleNotFoundError` | Activate the virtual environment and install the required packages. |
| Gemini API error | Verify the API key, model name, API availability, and account limits. |
| Website not opening | Check whether the Flask server is running and inspect terminal errors. |
| Database error | Verify database initialization and the database file location. |
| Admin login not working | Create an administrator account using `create_admin.py`. |
| Port already in use | Stop the other process using the port or configure a different Flask port. |
| Environment variables not loading | Check the `.env` filename and its location in the project root. |

## 12. Future Improvements

The project can be extended with additional capabilities:

- Voice-based student interaction.
- Multilingual chatbot support.
- Document-based question answering.
- Improved semantic search for FAQs.
- Student notification system.
- Integration with college academic portals.
- Analytics and reporting for administrators.
- Deployment on a cloud hosting platform.

## 13. Limitations

- AI responses depend on the availability and configuration of the Gemini API.
- AI-generated information may not always be accurate and should be verified for important academic or administrative decisions.
- The FAQ fallback uses basic keyword matching and may not understand every variation of a question.
- The application requires further production-level security and deployment configuration before public institutional use.

## 14. Contributing

Contributions and suggestions are welcome.

If you would like to contribute:

1. Fork this repository.
2. Create a new branch.
3. Make your changes.
4. Test the application locally.
5. Commit your changes.
6. Submit a pull request with a clear description.

## 15. Disclaimer

This project is developed for educational and academic purposes.

It is an independent student-support application and is not an official product or service of Dr. A.P.J. Abdul Kalam Technical University (AKTU) or any other institution.

Information provided by the chatbot should be verified through the appropriate official college or university channels.

## 16. License

No license has currently been specified for this repository. Unless a license is added, the project should not be assumed to be available for unrestricted reuse or redistribution.

---

<div align="center">

### Built to make student support more accessible.

**AI-Based Student Support Chatbot**

Developed using Python, Flask, SQLite, and Google Gemini.

</div>
