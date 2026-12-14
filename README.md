
# Module 4 – Chat History & Memory Management

Part of the AI-Powered Victim Support Assistant project.

## Overview

This module manages chat history, multiple conversations, and long-term memory for users.

It uses Python and MySQL to securely store and retrieve conversation data. It also provides relevant chat context to the AI engine.

## Features

- Create and manage multiple conversations.
- Save user and assistant messages.
- Retrieve previous chat history.
- Retrieve all conversations belonging to a user.
- Delete individual conversations.
- Enable or disable long-term memory with user consent.
- Save, update, retrieve, and permanently delete memory summaries.
- Provide recent messages and saved memory as AI context.
- Prevent unauthorized access to another user's conversations.
- Automatically delete saved memory when memory is disabled.

## Technologies Used

- Python
- MySQL
- MySQL Connector/Python
- python-dotenv
- SQL

## Project Structure

```text
Module4/
│
├── database.py
├── chat_history.py
├── memory.py
├── context_manager.py
│
├── test_database.py
├── test_chat_history.py
├── test_memory.py
├── test_context.py
│
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Database Setup

Create a MySQL database:

```sql
CREATE DATABASE victim_support_db;
USE victim_support_db;
```

Create the following tables:

```sql
CREATE TABLE users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) NOT NULL,
    memory_enabled BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE conversations (
    conversation_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    title VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

CREATE TABLE messages (
    message_id INT AUTO_INCREMENT PRIMARY KEY,
    conversation_id INT NOT NULL,
    sender ENUM('user', 'assistant') NOT NULL,
    message TEXT NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (conversation_id) REFERENCES conversations(conversation_id) ON DELETE CASCADE
);

CREATE TABLE memory_summary (
    memory_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL UNIQUE,
    summary TEXT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);
```

## Installation

Clone the repository:

```bash
git clone YOUR_REPOSITORY_URL
cd Module4
```

Create and activate a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create your `.env` file using `.env.example` as a template and configure your MySQL credentials.

## Running Tests

Run the test files individually:

```bash
python test_database.py
python test_chat_history.py
python test_memory.py
python test_context.py
```

## Security & Privacy

- Each conversation belongs to a specific user.
- Users cannot access or modify another user's conversations through the ownership-checked functions.
- Long-term memory is disabled by default.
- Memory is stored only after user consent.
- Disabling memory deletes the saved memory summary.
- Database credentials are stored in environment variables.

The calling application must provide the authenticated user's identity.

## Module Integration

This module is designed to integrate with the AI Chatbot Engine (Module 1).

The `build_chat_context()` function provides:

- User ID
- Conversation ID
- Recent conversation messages
- Consented long-term memory

## Project Status

Core database, chat history, memory management, and AI context retrieval functionality implemented and tested.
