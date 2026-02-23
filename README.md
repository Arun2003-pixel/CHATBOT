# TalentScout Hiring Assistant Chatbot

An intelligent hiring assistant chatbot built with **Streamlit** and a **Large Language Model (LLM)** to support initial technical screening for technology candidates.

The chatbot:
- Greets candidates and explains its purpose.
- Collects essential candidate information (name, contact, experience, desired role, location, tech stack).
- Generates **3–5 technical questions** tailored to the candidate’s declared tech stack.
- Maintains conversational context and handles unexpected inputs.
- Gracefully ends the conversation when the user is done or uses an end keyword.

> This project is designed as an internship assignment for an **AI/ML Intern** position.

---

## Installation & Setup

### 1. Clone or download the repository

```bash
git clone <your_repo_url_here>
cd <your_repo_name_here>
```

### 2. Create and activate a virtual environment (recommended)

```bash
python -m venv .venv
.\.venv\Scripts\activate  # on Windows
# source .venv/bin/activate  # on macOS / Linux
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure your OpenAI API key

Create a `.env` file in the project root:

```bash
echo OPENAI_API_KEY=your_api_key_here > .env
```

Or set it via environment variable in your shell:

```bash
$env:OPENAI_API_KEY="your_api_key_here"  # PowerShell
```

---

## Running the Application Locally

From the project root, run:

```bash
streamlit run app.py
```

This will start the Streamlit app locally (by default on `http://localhost:8501`).

Open the URL in your browser to interact with the chatbot.

---

## Usage Guide

1. **Open the app** in your browser.
2. Read the brief description and data privacy note.
3. Use the chat box at the bottom to start interacting.
4. The assistant will:
   - Greet you and explain its purpose.
   - Ask for your **Full Name**, **Email**, **Phone Number**, **Years of Experience**, **Desired Position(s)**, **Current Location**, and **Tech Stack**.
   - Once it knows your tech stack, it will generate **3–5 technical questions** tailored to the technologies you listed.
5. Answer each question in turn; the assistant asks questions **one at a time**.
6. To end the conversation, you can say something like:
   - "bye"
   - "exit"
   - "quit"
   - "thank you, that's all"
7. The assistant will thank you, briefly summarize your profile, and indicate that the TalentScout recruitment team will review your details.

---

## Technical Details

### Tech Stack

- **Programming language**: Python
- **Frontend framework**: Streamlit
- **LLM provider**: OpenAI Chat Completions API (model `gpt-4o-mini` by default)
- **Environment management**: `python-dotenv` for loading `OPENAI_API_KEY`

### Code Structure

- `app.py`  
  Streamlit front-end and main application logic:
  - Sets up the UI and sidebar.
  - Manages `st.session_state` for chat history and flags.
  - Sends messages to the LLM and renders responses.
  - Detects conversation-ending keywords and gracefully ends the chat.

- `prompts.py`  
  Prompt engineering and helper utilities:
  - `SYSTEM_PROMPT`: Carefully designed system-level instructions defining the chatbot’s role, scope, and behaviour.
  - `build_messages(...)`: Combines the system prompt, chat history, and latest user input into the format expected by the OpenAI Chat API.
  - `contains_end_keyword(...)`: Utility for detecting conversation-ending phrases like "bye", "exit", etc.

- `requirements.txt`  
  Python dependencies (Streamlit, OpenAI client, python-dotenv).

---

## Prompt Design

The core behaviour of the chatbot is driven by the `SYSTEM_PROMPT` defined in `prompts.py`. Key design elements:

- **Role & Scope**  
  The assistant is explicitly defined as a **TalentScout hiring assistant** focused on **technical screening only**, not a general-purpose chatbot. It:
  - Refuses to drift into unrelated topics.
  - Avoids making hiring decisions or promises.
  - Keeps a professional but friendly tone.

- **Information Gathering**  
  The system prompt:
  - Lists **mandatory fields**: Full Name, Email, Phone, Years of Experience, Desired Position(s), Current Location, Tech Stack.
  - Instructs the model to ask for these **one-by-one in a natural conversation**, while remembering what has already been answered and avoiding duplicate questions.

- **Tech Stack–Driven Question Generation**  
  Once tech stack is available, the prompt explicitly instructs the LLM to:
  - Generate **3–5 technical questions**.
  - Cover at least two technologies if multiple are provided (e.g., Python and Django).
  - Mix basic and intermediate difficulty.
  - Ask questions **sequentially**, waiting for the candidate’s answer before continuing.

- **Context & Updates**  
  The prompt emphasizes:
  - Maintaining conversation context (do not re-ask answered fields).
  - Updating information if the candidate corrects or changes a field.

- **Fallback & Safety**  
  The system prompt:
  - Asks the model to stay in the hiring context and gently redirect off-topic queries.
  - Avoids asking for sensitive data (passwords, government IDs).
  - Handles confusion or unexpected input by asking clarifying questions instead of hallucinating.

- **Conversation Ending**  
  The prompt defines examples of **conversation-ending keywords** ("bye", "exit", etc.) and instructs the model to:
  - Summarize key candidate details.
  - Thank them and state that the recruitment team will review their profile.
  - Stop asking new questions.

In addition, `contains_end_keyword(...)` is implemented in code as a **hard guardrail** so the app itself will end the conversation on these keywords even if the model does not.

---

## Data Handling & Privacy

- **No real persistence by default**  
  The current implementation uses **in-memory session state** only (`st.session_state`). Once the browser tab is closed or the app is restarted, the data is lost.

- **Simulated / anonymized data**  
  This app is intended for demonstration only. For a production deployment:
  - Store data in a secure backend (e.g., encrypted database).
  - Minimize stored PII and avoid unnecessary sensitive fields.
  - Hash or pseudonymize identifiers where possible.

- **Privacy practices (GDPR-aligned)**  
  While this is a demo, it is designed with privacy in mind:
  - The assistant never asks for passwords, government IDs, or financial data.
  - The sidebar informs users not to enter highly sensitive data.
  - The prompt allows the user to request that their data be "forgotten" in the context of the session.

For a real deployment, one could:
- Add explicit **consent text** before starting the chat.
- Provide a **data deletion** endpoint or mechanism.
- Log only anonymized summaries of technical answers.

---

## Architectural Decisions

- **Streamlit over Gradio**  
  Streamlit offers:
  - A native chat-like interface via `st.chat_message` and `st.chat_input`.
  - Easy layout and sidebar support for privacy information.
  - Simple deployment path to platforms like Streamlit Cloud, AWS, or GCP.

- **LLM as a generic dialogue manager**  
  Instead of writing a complex rule-based state machine, the LLM:
  - Manages question phrasing.
  - Tracks which details have been collected.
  - Generates technology-specific questions dynamically.

  The application layer (Python) adds:
  - **Guardrails** (end keywords, error handling).
  - **Session management**.
  - Integration with the web UI.

---

## Challenges & Solutions

- **Maintaining Conversation Context**  
  - *Challenge*: Ensure the chatbot does not re-ask questions and remembers prior answers.
  - *Solution*: Pass the full message history (user + assistant) along with a strong `SYSTEM_PROMPT` that explicitly mentions not re-asking answered fields.

- **Keeping the Chatbot On-Purpose**  
  - *Challenge*: LLMs can drift into general chit-chat or unrelated topics.
  - *Solution*: The system prompt tightly constrains the chatbot to hiring and screening topics and instructs it to politely redirect off-topic questions.

- **Ensuring Tech-Stack-Relevant Questions**  
  - *Challenge*: The model might generate generic questions if the tech stack is vague.
  - *Solution*: The prompt explicitly instructs the model to:
    - Ask for more specific technologies if the stack is vague.
    - Generate multiple questions covering different listed technologies.

- **Handling API / Connectivity Failures**  
  - *Challenge*: If the LLM call fails (e.g., missing API key, network issues), the app would otherwise break.
  - *Solution*: Wrap the model call in `try/except`, and show a friendly fallback message prompting the user to describe their tech stack manually while also hinting at how to fix API configuration.

---

## Possible Extensions (Bonus Ideas)

These features are not required but are good next steps:

- **Sentiment Analysis**  
  - Integrate a lightweight sentiment model or heuristic rules to gauge candidate confidence or engagement, and adapt the assistant’s tone.

- **Multilingual Support**  
  - Detect the candidate’s language from their first message and ask follow-up questions in the same language where possible.

- **Persistent Candidate Profiles**  
  - Store anonymized candidate profiles in a database (e.g., PostgreSQL) and add a simple dashboard for recruiters.

- **UI Enhancements**  
  - Custom theming with Streamlit themes.
  - Add a progress indicator for “Profile Info” and “Tech Questions” steps.

---

## Version Control Notes

When publishing this assignment as a Git repository:
- Use **clear, atomic commit messages** such as:
  - `feat: add Streamlit chat UI`
  - `feat: implement LLM prompt and tech-stack questions`
  - `docs: write README and add usage guide`
- Keep secrets (like API keys) out of version control by:
  - Using `.env` and adding `.env` to `.gitignore`.

---

## Demo Instructions

For a demo video (e.g., Loom):
- Start the Streamlit app.
- Show:
  - Greeting behaviour.
  - Step-by-step collection of profile information.
  - Tech stack input and generated questions.
  - Conversation ending via keyword like "thank you, that's all".
- Briefly highlight the code structure (`app.py`, `prompts.py`) and explain the prompt design as described above.

