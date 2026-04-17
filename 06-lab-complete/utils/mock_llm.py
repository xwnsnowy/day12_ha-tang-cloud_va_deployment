"""Mock LLM responses for offline testing and lab exercises."""

import random
import time


MOCK_RESPONSES = {
    "default": [
        "Day 12 agent mock response. Replace with real LLM in production if needed.",
        "Agent is running correctly. This is a deterministic mock-style answer.",
        "Your request was processed successfully by the mock model.",
    ],
    "docker": ["Docker packages app plus dependencies for consistent runtime."],
    "deploy": ["Deployment moves your app from local machine to public runtime."],
    "security": ["Use API auth, rate limit, and budget guard to control abuse."],
}


def ask(question: str, delay: float = 0.1) -> str:
    time.sleep(delay + random.uniform(0.0, 0.03))
    text = question.lower()
    for keyword, responses in MOCK_RESPONSES.items():
        if keyword in text:
            return random.choice(responses)
    return random.choice(MOCK_RESPONSES["default"])
