# AI Cloud & IT Support Assistant

> An intelligent, 100% local, retrieval-based chatbot engineered for Cloud Computing, Linux administration, Computer Networking, and DevOps troubleshooting.

Developed as a capstone project for the **CodeAlpha Cloud Computing Internship**.

---

## 1. Project Overview

The **AI Cloud & IT Support Assistant** is an offline-first conversational chatbot built using Python, Flask, and Scikit-learn. It serves as a personal mentor and diagnostic assistant for students, system administrators, and cloud engineers. 

Unlike Large cloud-hosted models that require constant internet access, paid API tokens, and subscription fees, this application operates **entirely locally on your laptop**. All intelligence is derived from a structured technical knowledge base evaluated through mathematical vector space modeling (**TF-IDF** and **Cosine Similarity**).

---

## 2. Project Objectives

1. **Demystify Cloud & DevOps Concepts**: Provide instant, accessible explanations of complex architectural topics such as AWS VPC subnetting, IAM policies, and containerization.
2. **Accelerate Terminal & IT Mastery**: Provide immediate Linux command syntax, permission octal explanations (`chmod`), and process management commands.
3. **Structured Troubleshooting**: Guide engineers through real-world diagnostics for common cloud errors (e.g., SSH permission denials, Connection Timed Out, 502 Bad Gateway).
4. **Completely Local & Privacy-Preserving**: Ensure zero external API dependencies, zero external CDN scripts, and zero cloud hosting requirements for Version 1.

---

## 3. Key Features

* **Cloud Learning Assistant**:
  * In-depth coverage of core AWS services: **Amazon EC2**, **Amazon S3**, **AWS IAM**, and **Amazon VPC**.
  * Explains architectural use cases, storage classes, and best practices (such as the Principle of Least Privilege).
* **Linux Command & Administration Assistant**:
  * Essential filesystem navigation (`pwd`, `ls -la`, `cd`, `mkdir -p`, `cp`, `mv`, `rm`).
  * File security models, permission bits (`rwx`), and `chmod` / `chown` practical syntax.
  * Real-time process monitoring (`top`, `htop`, `ps aux`, `kill`, `systemctl`).
* **Networking Assistant**:
  * Deep dive into IP addressing (IPv4 vs. IPv6, RFC 1918 private ranges, localhost).
  * Step-by-step DNS resolution workflow and record types (A, AAAA, CNAME, MX, TXT).
  * TCP vs. UDP protocols, the TCP 3-way handshake, HTTP vs. HTTPS, and standard IT port assignments.
  * Subnetting fundamentals, CIDR prefix mathematics, and AWS VPC reserved IP rules.
* **DevOps Automation Assistant**:
  * Docker containers vs. Virtual Machines, Dockerfile structure, images, and core CLI commands.
  * Jenkins CI/CD pipeline automation, automated testing, and Jenkinsfile stages.
* **Troubleshooting Assistant**:
  * Safe, step-by-step diagnostic procedures for AWS EC2 SSH `Permission denied (publickey)`, network `Connection Timed Out`, and web server `502 Bad Gateway` errors.
* **Smart Conversation & Multi-Turn Context Awareness**:
  * **Conversation Starters**: Understands natural openers (`"I have one doubt."`, `"I have a question."`, `"Can I ask you something?"`, `"I need your help."`, `"Listen."`, `"Are you there?"`, `"Are you free?"`, `"Tell me something."`) with friendly, conversational responses.
  * **Natural Greetings & Small Talk**: Time-aware greetings (`"good morning"`, `"good afternoon"`, `"good evening"`), status check-ins (`"how are you"`, `"what's up"`), and gratitude acknowledgements (`"thank you"`, `"you're welcome"`, `"no problem"`).
  * **Multi-Turn Context Tracking**: Remembers the current technical topic across turns without losing context during pleasantries or greetings.
  * **Smart Follow-Ups**: Recognizes `"explain more"`, `"give an example"`, `"explain in simple words"`, `"why?"`, `"how does it work?"`, and `"what is the difference?"` and delivers topic-specific details.
  * **Multi-User Session Isolation**: Isolates conversation state per session via `session_id`, allowing concurrent users to converse independently.
  * **Concise Fallback**: Replaces overwhelming 15-line capability dumps with concise, friendly 1-2 sentence clarification and fallback guidance.
* **Retrieval-Based NLP Engine**:
  * Scikit-learn powered TF-IDF vectorizer (with unigram and bigram extraction).
  * Cosine similarity matching against 96 predefined question patterns.
  * Configurable confidence cutoff threshold (`0.35`) with graceful, topic-suggesting fallbacks for unknown questions.
* **ChatGPT-Inspired Modern Web Interface**:
  * Pure Vanilla HTML5, CSS3, and JavaScript (zero npm, zero React, zero CDN bloat).
  * Sleek dark theme with responsive sidebar drawer for desktop and mobile.
  * Animated 3-dot typing indicator, suggested question chips, and session clearing.

---

## 4. Technology Stack

| Layer | Technologies Used | Purpose |
|---|---|---|
| **Programming Language** | Python 3.10+ | Core application logic and algorithm execution |
| **Web Framework** | Flask 3.1.x | Local REST API server and template rendering |
| **Machine Learning / NLP** | Scikit-learn 1.4+, NumPy | TF-IDF vectorization and Cosine Similarity matching |
| **Data Storage** | Local JSON (`data/intents.json`) | Structured repository of intents, patterns, and responses |
| **Frontend Layout** | Semantic HTML5 | Clean, accessible chat interface layout |
| **Styling** | Vanilla CSS3 (Custom Properties) | ChatGPT-inspired dark mode, responsive off-canvas drawer |
| **Frontend Logic** | Vanilla JavaScript (ES6+ Fetch API) | Asynchronous HTTP communication, DOM updates, markdown rendering |

---

## 5. Project Folder Structure

```text
cloud-support-assistant/
│
├── data/
│   └── intents.json          # Local knowledge base (16 categories, 96 question patterns)
│
├── nlp/
│   ├── __init__.py           # Package marker exporting ChatbotEngine
│   └── chatbot_engine.py     # TF-IDF vectorizer, similarity calculator & fallback logic
│
├── static/
│   ├── css/
│   │   └── style.css         # Dark theme styling, animations, mobile media queries
│   └── js/
│       └── app.js            # Fetch API calls, message bubbles, typing indicator
│
├── templates/
│   └── index.html            # Semantic web chat layout with sidebar & suggestions
│
├── app.py                    # Flask server controller (GET / and POST /chat)
├── requirements.txt          # Pinned Python dependencies (Flask, scikit-learn, numpy)
├── .gitignore                # Git exclusions (venv, __pycache__, .env, IDE configs)
└── README.md                 # Complete project documentation
```

---

## 6. How the Chatbot Works

```text
  [ User Browser ]
         │
         │  1. User enters question (e.g., "What is AWS EC2?")
         ▼
  [ Flask API (app.py) ]
         │
         │  2. Validates JSON payload & forwards text to engine
         ▼
  [ ChatbotEngine (nlp/chatbot_engine.py) ]
         │
         │  3. Preprocesses text (lowercase, symbol stripping)
         │  4. Converts query into TF-IDF vector via pre-fitted vocabulary
         │  5. Computes Cosine Similarity against all 96 pattern vectors
         │  6. Identifies highest scoring match and evaluates threshold (0.35)
         ▼
  [ Knowledge Base (data/intents.json) ]
         │
         │  7. Retrieves technical answer (or structured fallback message)
         ▼
  [ Flask API (app.py) ]
         │
         │  8. Returns JSON response: { response, tag, confidence, is_fallback }
         ▼
  [ Browser Client (static/js/app.js) ]
            9. Renders message bubble with confidence badge and smooth scroll
```

---

## 7. TF-IDF and Cosine Similarity Explained

### What is TF-IDF?
**TF-IDF** stands for *Term Frequency - Inverse Document Frequency*. It transforms text into meaningful mathematical numbers:

$$\text{TF-IDF}(t, d, D) = \text{TF}(t, d) \times \text{IDF}(t, D)$$

1. **Term Frequency ($\text{TF}$)**: Measures how often word $t$ appears in sentence $d$.
2. **Inverse Document Frequency ($\text{IDF}$)**: Measures how unique word $t$ is across all sentences in the database:
   $$\text{IDF}(t) = \log\left(\frac{1 + N}{1 + \text{count}(t)}\right) + 1$$
   * Common words (*"what"*, *"is"*, *"the"*) appear everywhere, resulting in an $\text{IDF}$ close to zero.
   * Technical keywords (*"ec2"*, *"chmod"*, *"subnetting"*) appear in only specific topics, giving them high mathematical weight.

### What is Cosine Similarity?
Once questions are converted into vectors, **Cosine Similarity** measures the cosine of the angle $\theta$ between the user's query vector ($\vec{u}$) and stored pattern vectors ($\vec{v}$):

$$\text{Similarity}(\vec{u}, \vec{v}) = \cos(\theta) = \frac{\vec{u} \cdot \vec{v}}{\|\vec{u}\| \|\vec{v}\|}$$

* **$\cos(\theta) = 1.0$ ($0^\circ$)**: Perfect match.
* **$\cos(\theta) = 0.0$ ($90^\circ$)**: Completely unrelated (shares zero technical words).
* **Threshold $\ge 0.35$**: Accepted as a valid contextual match. If below $0.35$, the chatbot triggers a friendly fallback.

---

## 8. Installation Instructions

### Prerequisites
* **Python 3.10** or higher installed on your computer.
* Terminal / Command Prompt access.

### Step 1: Open the Project Directory
```powershell
cd "e:\chatbot 2\cloud-support-assistant"
```

### Step 2: Create a Python Virtual Environment
```powershell
python -m venv venv
```

### Step 3: Activate the Virtual Environment
* **On Windows (PowerShell)**:
  ```powershell
  .\venv\Scripts\Activate.ps1
  ```
* **On Windows (Command Prompt)**:
  ```cmd
  .\venv\Scripts\activate.bat
  ```
* **On Linux / macOS**:
  ```bash
  source venv/bin/activate
  ```

### Step 4: Install Dependencies
```powershell
pip install -r requirements.txt
```

---

## 9. How to Run the Application Locally

Start the local Flask development server:

```powershell
python app.py
```

You will see output similar to:
```text
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://127.0.0.1:5000
Press CTRL+C to quit
```

Open your web browser and navigate to:
```text
http://127.0.0.1:5000
```

---

## 10. Example Questions Users Can Ask

| Domain | Example Questions |
|---|---|
| **AWS Cloud** | • *"What is AWS EC2 and what is it used for?"*<br>• *"Explain Amazon S3 buckets and storage classes."*<br>• *"What is the principle of least privilege in AWS IAM?"*<br>• *"What is the difference between a public and private subnet in AWS VPC?"* |
| **Linux Admin** | • *"What are the most common Linux commands for beginners?"*<br>• *"How does chmod work with 755 permissions?"*<br>• *"How do I check running processes and kill an unresponsive process in Linux?"* |
| **Networking** | • *"What is the difference between IPv4 and IPv6?"*<br>• *"How does DNS resolution work step-by-step?"*<br>• *"What is the difference between TCP and UDP?"*<br>• *"Explain CIDR notation and subnetting."* |
| **DevOps** | • *"What is Docker and how do containers differ from virtual machines?"*<br>• *"Explain CI/CD pipelines in Jenkins."* |
| **Troubleshooting**| • *"How do I fix EC2 Permission denied (publickey) SSH error?"*<br>• *"How do I troubleshoot a Connection Timed Out error?"*<br>• *"What causes a 502 Bad Gateway error and how do I fix it?"* |

---

## 11. Offline Functionality Explanation

This application is engineered to work **100% offline** without an internet connection:
1. **Zero External API Calls**: The application does not call OpenAI, Google Gemini, Anthropic, or any remote AI API.
2. **Zero CDN Dependencies**: All styling, SVG vector icons, and JavaScript logic are bundled locally in `static/css/` and `static/js/`. Fonts rely on native system font stacks (`Segoe UI`, `system-ui`, `-apple-system`).
3. **Local Machine Learning**: Scikit-learn executes locally on your CPU in milliseconds, without sending user queries to external servers.

---

## 12. Testing Instructions

### 1. Test the NLP Engine Independently
You can test the machine learning matcher directly from the terminal without starting a browser:

```powershell
python nlp/chatbot_engine.py
```

### 2. Run the Automated Test Suites

The test suite covers 58 automated unit and integration tests across conversational starters, natural greetings, multi-turn context retention, follow-up questions, multi-user session isolation, technical disambiguation, and Flask API `/chat` handling:

```powershell
# Run all tests together (58 tests)
python -m unittest discover tests/ -v

# Run Smart Conversations & Context Awareness tests (25 tests)
python -m unittest tests/test_smart_conversations.py -v

# Run Conversation Starters & Variations tests (33 tests)
python -m unittest tests/test_conversation_starters.py -v
```

**Verified Test Results**:
```text
58 PASSED, 0 FAILED (100% Pass Rate)
- Conversation Starters & Variations: 33/33 Passed
  * Exact Required Starters: 9/9 Passed (doubt, question, ask something, need help, help me, free, listen, tell me, are you there)
  * Formatting & Punctuation Variations: 8/8 Passed
  * Natural Linguistic Variations: 7/7 Passed
  * Greeting-Prefixed Starters: 1/1 Passed
  * Technical Disambiguation: 1/1 Passed
  * Preserved Conversational Intents: 6/6 Passed
  * Flask Chat Endpoint: 1/1 Passed
- Smart Conversations & Multi-Turn Context: 25/25 Passed
  * Natural Greetings & Time-of-Day: 3/3 Passed
  * Gratitude & Response Variety: 3/3 Passed
  * Multi-Turn Technical Follow-Ups (EC2, Docker): 4/4 Passed
  * Context Retention Across Conversational Pleasantries: 1/1 Passed
  * Context Topic Transitions: 1/1 Passed
  * Uncontextualized Follow-Up Clarification Prompts: 1/1 Passed
  * Out-of-Domain Non-Confusion: 1/1 Passed
  * Concurrent Multi-User Session Isolation: 1/1 Passed
  * Concise Fallback (No 15-line dumping): 1/1 Passed
  * Flask /chat Endpoint with session_id: 1/1 Passed
```

---

## 13. Current Project Limitations

* **Predefined Knowledge Scope**: As a retrieval-based system, answers are sourced strictly from the curated patterns and responses in `data/intents.json`. It does not hallucinate or write arbitrary new code outside its domain.
* **Session-Only Memory**: Chat history is retained within the active browser session; conversations reset when clicking "New Chat" or refreshing the page.
* **Local Hosting in Version 1**: Designed specifically for local execution on `http://127.0.0.1:5000` for the initial internship milestone.

---

## 14. Future Improvements

* **Expanded Knowledge Base**: Add coverage for Kubernetes, Terraform (Infrastructure as Code), and Azure/GCP cloud providers.
* **Local Generative AI Integration**: Integrate an offline local LLM runtime (such as Ollama or `llama.cpp` running Llama 3 / Mistral) for generative explanations.
* **Persistent Chat Database**: Store user conversation sessions in a lightweight local SQLite database.
* **Cloud Deployment (Version 2)**: Containerize the application with Docker and deploy to an AWS EC2 instance behind an Application Load Balancer with HTTPS.

---

## 15. Screenshots

### Desktop Chat Interface
```text
+---------------------------------------------------------------------------------------+
|  Cloud Assistant [Local AI]  |  AI Cloud & IT Support Assistant             [Clear]   |
|------------------------------+--------------------------------------------------------|
|  [ + New Chat ]              |                                                        |
|                              |   (Assistant Avatar)                                   |
|  KNOWLEDGE DOMAINS           |   Welcome to your AI Cloud & IT Assistant              |
|  * AWS Cloud                 |   Ask technical questions about AWS, Linux, ...       |
|  * Linux Administration      |                                                        |
|  * Networking                |   [What is AWS EC2?]    [How does chmod work?]         |
|  * DevOps Automation         |   [TCP vs UDP?]         [Fix SSH Permission Denied?]   |
|  * Troubleshooting           |                                                        |
|                              |   User: What is AWS EC2?                               |
|                              |   Assistant: Amazon EC2 provides scalable virtual...   |
|                              |   [Confidence: 75% * AWS_EC2]                          |
|                              |--------------------------------------------------------|
|  CodeAlpha Internship        |  [ Ask about AWS, Linux, Networking...         ] [Send] |
+---------------------------------------------------------------------------------------+
```

*(Place actual screenshot images here: `docs/screenshots/desktop_view.png` and `docs/screenshots/mobile_view.png`)*

---

## 16. Author & Acknowledgments

* **Project**: AI Cloud & IT Support Assistant
* **Track**: Cloud Computing Internship
* **Organization**: CodeAlpha
* **License**: MIT Open Source License
