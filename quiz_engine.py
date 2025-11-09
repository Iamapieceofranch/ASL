import random

class QuizEngine:
    def __init__(self, lesson_data):
        self.lesson_data = lesson_data
        self.score = 0
        self.total_questions = 0
        # current_question will be a dict with keys: sign, category, options, answer
        self.current_question = None

    def reset_session(self):
        """Reset session statistics."""
        self.score = 0
        self.total_questions = 0
        self.current_question = None
    
    def get_random_question(self):
        all_items = []
        for category, items in self.lesson_data.items():
            all_items.extend([(k, v, category) for k, v in items.items()])
        
        if not all_items:
            return None
        
        sign, description, category = random.choice(all_items)
        # Generate wrong answers (descriptions)
        wrong = [item[1] for item in all_items if item[0] != sign]
        wrong_answers = random.sample(wrong, min(3, len(wrong)))

        options = [description] + wrong_answers
        random.shuffle(options)

        question = {
            "sign": sign,
            "category": category,
            "options": options,
            "answer": description
        }

        self.current_question = question
        return question

    def generate_ai_question(self, ai_helper):
        """Generate a question using AI helper (falls back to mock)."""
        try:
            q = ai_helper.create_quiz_question()
        except Exception:
            q = None

        if not q or not isinstance(q, dict):
            # Fallback to local random question
            return self.get_random_question()

        # Normalize keys: expect 'sign', 'options', 'answer' (or 'correct')
        answer = q.get('answer') or q.get('correct')
        question = {
            'sign': q.get('sign'),
            'category': q.get('category', 'ai'),
            'options': q.get('options', []),
            'answer': answer
        }

        self.current_question = question
        return question
    
    def check_answer(self, user_answer):
        if not self.current_question or not isinstance(self.current_question, dict):
            return False

        correct = self.current_question.get('answer', '')
        is_correct = user_answer.strip().lower() == str(correct).strip().lower()

        if is_correct:
            self.score += 1

        self.total_questions += 1
        return is_correct
    
    def get_stats(self):
        return {
            "score": self.score,
            "total": self.total_questions,
            "percentage": (self.score / max(self.total_questions, 1)) * 100
        }