# Emo-Agent: Emotional Analysis Framework

A framework for simulating emotional responses and interactions using LLMs. The system consists of a main human-like agent that interacts with various emotional personas to analyze and discuss experiences, such as reading books or visiting places.

## Features

- Main human-like agent that simulates human experiences
- Multiple emotional personas (Happiness, Nostalgic, Sadness, etc.)
- Interactive conversations between the main agent and emotional personas
- Structured logging and analysis of emotional responses
- Extensible architecture for adding new emotional personas

## Setup

1. Clone the repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Create a `.env` file with your OpenAI API key:
   ```
   OPENAI_API_KEY=your_api_key_here
   ```

## Usage

Run the main script:
```bash
python src/main.py
```

## Project Structure

```
emo-agent/
├── src/
│   ├── agents/
│   │   ├── main_agent.py
│   │   └── emotional_agents/
│   ├── core/
│   │   ├── config.py
│   │   └── logger.py
│   └── main.py
├── tests/
├── logs/
├── requirements.txt
└── README.md
``` # inside-out-agents
