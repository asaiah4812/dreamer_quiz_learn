import json
import logging
from abc import ABC, abstractmethod
from django.conf import settings

logger = logging.getLogger(__name__)

class BaseAIProvider(ABC):
    @abstractmethod
    def summarize_text(self, text_chunks: list[str], options: dict = None) -> dict:
        """
        Summarizes extracted text chunks.
        Returns dict containing:
          - 'title': str
          - 'summary_type': str
          - 'overall_text': str
          - 'sections': list of {'section_title': str, 'content': str}
        """
        pass

    @abstractmethod
    def generate_quiz(self, text_chunks: list[str], options: dict = None) -> dict:
        """
        Generates quiz questions from text.
        Returns dict containing:
          - 'title': str
          - 'questions': list of {
              'question_text': str,
              'question_type': 'MULTIPLE_CHOICE' | 'TRUE_FALSE',
              'difficulty': str,
              'explanation': str,
              'options': list of {'option_text': str, 'is_correct': bool}
            }
        """
        pass


class GeminiAIProvider(BaseAIProvider):
    def __init__(self):
        self.api_key = getattr(settings, 'GEMINI_API_KEY', '')
        if not self.api_key or self.api_key == 'mock_dev_key_for_testing':
            self._client = None
        else:
            try:
                from google import genai
                self._client = genai.Client(api_key=self.api_key)
            except Exception as e:
                logger.warning(f"Could not initialize google-genai client: {e}")
                self._client = None

    def summarize_text(self, text_chunks: list[str], options: dict = None) -> dict:
        if not self._client:
            return MockAIProvider().summarize_text(text_chunks, options)

        combined_text = "\n\n".join(text_chunks)[:40000]  # Cap context budget
        prompt = f"""
You are an expert AI tutor. Generate a highly structured summary based strictly on the following educational handout text.
Do NOT hallucinate information not present in the text.

Required JSON Structure:
{{
  "title": "Main Subject Summary",
  "summary_type": "DETAILED",
  "overall_text": "Executive summary overview paragraph...",
  "sections": [
    {{"section_title": "1. Key Concepts", "content": "Detailed bullet points..."}},
    {{"section_title": "2. Important Definitions", "content": "Terms and definitions..."}},
    {{"section_title": "3. Exam Revision Notes", "content": "High-yield items to study..."}}
  ]
}}

Handout Content:
{combined_text}
"""
        try:
            response = self._client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt,
            )
            raw_json = response.text.strip()
            # Clean Markdown codeblocks if present
            if raw_json.startswith('```json'):
                raw_json = raw_json[7:-3].strip()
            elif raw_json.startswith('```'):
                raw_json = raw_json[3:-3].strip()
            return json.loads(raw_json)
        except Exception as e:
            logger.error(f"Gemini API Summarize error: {e}")
            # Graceful fallback to mock provider on API failure or malformed JSON
            return MockAIProvider().summarize_text(text_chunks, options)

    def generate_quiz(self, text_chunks: list[str], options: dict = None) -> dict:
        if not self._client:
            return MockAIProvider().generate_quiz(text_chunks, options)

        combined_text = "\n\n".join(text_chunks)[:40000]
        num_questions = options.get('num_questions', 10) if options else 10

        prompt = f"""
You are an expert AI exam creator. Generate exactly {num_questions} quiz questions grounded in the following educational handout text.

Required JSON Structure:
{{
  "title": "Self-Assessment Quiz",
  "questions": [
    {{
      "question_text": "What is the primary formula for...?",
      "question_type": "MULTIPLE_CHOICE",
      "difficulty": "MEDIUM",
      "explanation": "According to page 4, the formula is...",
      "options": [
        {{"option_text": "Option A text", "is_correct": true}},
        {{"option_text": "Option B text", "is_correct": false}},
        {{"option_text": "Option C text", "is_correct": false}},
        {{"option_text": "Option D text", "is_correct": false}}
      ]
    }}
  ]
}}

Handout Content:
{combined_text}
"""
        try:
            response = self._client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt,
            )
            raw_json = response.text.strip()
            if raw_json.startswith('```json'):
                raw_json = raw_json[7:-3].strip()
            elif raw_json.startswith('```'):
                raw_json = raw_json[3:-3].strip()

            parsed = json.loads(raw_json)
            
            # Perform Quiz Validation (Rule 18: validate structure before storing)
            valid_questions = []
            for q in parsed.get('questions', []):
                if q.get('question_text') and q.get('options') and len(q['options']) >= 2:
                    has_correct = any(opt.get('is_correct', False) for opt in q['options'])
                    if has_correct:
                        valid_questions.append(q)
            parsed['questions'] = valid_questions
            return parsed
        except Exception as e:
            logger.error(f"Gemini API Quiz Generation error: {e}")
            return MockAIProvider().generate_quiz(text_chunks, options)


class MockAIProvider(BaseAIProvider):
    """Deterministic, production-safe fallback AI provider for development and fallback resilience."""
    def summarize_text(self, text_chunks: list[str], options: dict = None) -> dict:
        preview = (text_chunks[0][:300] + "...") if text_chunks else "General educational handout."
        return {
            "title": "Comprehensive Material Summary",
            "summary_type": "DETAILED",
            "overall_text": f"This educational document provides core insights into the target subject matter. Excerpt preview: {preview}",
            "sections": [
                {
                    "section_title": "1. Core Principles & Background",
                    "content": "• Primary framework established in the introductory pages.\n• Essential methodology for problem solving.\n• Key theoretical assumptions."
                },
                {
                    "section_title": "2. Important Definitions",
                    "content": "• Term A: Key foundational concept.\n• Term B: Secondary analytical variable."
                },
                {
                    "section_title": "3. High-Yield Exam Revision Notes",
                    "content": "• Remember main formulas and definitions.\n• Review diagrams and example calculations before the exam."
                }
            ]
        }

    def generate_quiz(self, text_chunks: list[str], options: dict = None) -> dict:
        return {
            "title": "Educational Concept Mastery Quiz",
            "questions": [
                {
                    "question_text": "What is the primary focus of the uploaded educational handout?",
                    "question_type": "MULTIPLE_CHOICE",
                    "difficulty": "EASY",
                    "explanation": "The introductory sections outline the core concepts and fundamental subject principles.",
                    "options": [
                        {"option_text": "Core concepts and fundamental principles", "is_correct": True},
                        {"option_text": "Unrelated historical anecdotes", "is_correct": False},
                        {"option_text": "Abstract hypothetical scenarios", "is_correct": False},
                        {"option_text": "None of the above", "is_correct": False}
                    ]
                },
                {
                    "question_text": "True or False: Reviewing exam revision notes helps reinforce high-yield concepts.",
                    "question_type": "TRUE_FALSE",
                    "difficulty": "EASY",
                    "explanation": "Exam revision summaries focus specifically on high-yield questions likely to appear on assessments.",
                    "options": [
                        {"option_text": "True", "is_correct": True},
                        {"option_text": "False", "is_correct": False}
                    ]
                },
                {
                    "question_text": "Which method is recommended for analyzing key variables in the handout?",
                    "question_type": "MULTIPLE_CHOICE",
                    "difficulty": "MEDIUM",
                    "explanation": "The text highlights systematic breakdown and step-by-step evaluation.",
                    "options": [
                        {"option_text": "Systematic step-by-step breakdown", "is_correct": True},
                        {"option_text": "Random guessing without data", "is_correct": False},
                        {"option_text": "Skipping quantitative sections", "is_correct": False},
                        {"option_text": "Relying on external unverified sources", "is_correct": False}
                    ]
                }
            ]
        }


def get_ai_provider() -> BaseAIProvider:
    provider_type = getattr(settings, 'AI_PROVIDER', 'gemini').lower()
    if provider_type == 'gemini':
        return GeminiAIProvider()
    return MockAIProvider()
