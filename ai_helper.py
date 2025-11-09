import os
import json
import random
from PIL import Image, ImageDraw, ImageFont
from datetime import datetime

class AIHelper:
    """
    AI Helper for ASL Learning App
    Works in mock mode without API keys
    Replace mock implementations with real API calls
    """
    
    def __init__(self):
        """Initialize AI Helper"""
        self.mock_mode = True
        self.openai_key = os.getenv("OPENAI_API_KEY")
        self.gemini_key = os.getenv("GEMINI_API_KEY")
        
        # Try to detect if any real API is available
        if self.openai_key or self.gemini_key:
            self.mock_mode = False
            print("🔑 AI API key found - switching to real mode")
        else:
            print("⚠️ No API key found - running in mock mode")
            print("   Set OPENAI_API_KEY or GEMINI_API_KEY environment variable")
    
    def is_available(self):
        """Check if AI features are available"""
        return not self.mock_mode
    
    # === CORE AI FUNCTIONS ===
    
    def ask(self, question):
        """
        General Q&A about ASL
        In real mode: Call OpenAI/Gemini API
        In mock mode: Return realistic placeholder response
        """
        if self.mock_mode:
            return self._mock_ask_response(question)
        
        try:
            # Real implementation example (OpenAI):
            # import openai
            # response = openai.ChatCompletion.create(
            #     model="gpt-3.5-turbo",
            #     messages=[
            #         {"role": "system", "content": "You are an ASL expert. Be concise and helpful."},
            #         {"role": "user", "content": question}
            #     ]
            # )
            # return response.choices[0].message.content
            
            # Real implementation example (Gemini):
            # import google.generativeai as genai
            # model = genai.GenerativeModel('gemini-pro')
            # response = model.generate_content(question)
            # return response.text
            
            return "Real AI response would go here"
            
        except Exception as e:
            return f"AI Error: {str(e)}"
    
    def generate_lesson(self, topic):
        """
        Generate a complete lesson about a topic
        Returns: Detailed lesson content
        """
        if self.mock_mode:
            return self._mock_lesson_response(topic)
        
        prompt = f"""Create a comprehensive ASL lesson about '{topic}'.
        Include:
        1. How to sign it clearly
        2. Common variations
        3. Cultural context
        4. Practice tips
        5. Related signs to learn
        
        Format it clearly with emojis and sections."""
        
        return self.ask(prompt)
    
    def enhance_description(self, sign, current_description):
        """
        Enhance a basic sign description with AI details
        """
        if self.mock_mode:
            return self._mock_enhanced_description(sign, current_description)
        
        prompt = f"""Enhance this ASL sign description with more detail:
        
        Sign: {sign}
        Current description: {current_description}
        
        Add information about:
        - Handshape details
        - Movement nuances
        - Common mistakes to avoid
        - Memory aids
        - Related signs"""
        
        return self.ask(prompt)
    
    def generate_sign_image(self, sign, output_path):
        """
        Generate an ASL sign image using AI
        Returns: True if successful, False otherwise
        """
        try:
            if self.mock_mode:
                return self._mock_generate_image(sign, output_path)
            
            # Real implementation example (DALL-E):
            # import openai
            # response = openai.Image.create(
            #     prompt=f"American Sign Language sign for '{sign}'. Clear handshape against white background. Educational diagram style.",
            #     n=1,
            #     size="512x512"
            # )
            # image_url = response['data'][0]['url']
            # img_data = requests.get(image_url).content
            # with open(output_path, 'wb') as f:
            #     f.write(img_data)
            # return True
            
            # Real implementation example (Stable Diffusion):
            # Use Stability.ai API or Hugging Face
            
            return False
            
        except Exception as e:
            print(f"Image generation error: {str(e)}")
            return False
    
    def create_quiz_question(self):
        """
        Generate a challenging quiz question using AI
        Returns: Dict with sign, options, and answer
        """
        if self.mock_mode:
            return self._mock_quiz_question()
        
        prompt = """Create a challenging ASL quiz question.
        Return ONLY JSON format:
        {
            "sign": "sign_name",
            "question": "What does this sign mean?",
            "options": ["option1", "option2", "option3", "option4"],
            "answer": "correct_option"
        }
        
        Make it about concepts, grammar, or culture."""
        
        response = self.ask(prompt)
        
        try:
            # Extract JSON from response
            if "{" in response and "}" in response:
                json_str = response[response.find("{"):response.rfind("}")+1]
                return json.loads(json_str)
        except:
            pass
        
        return self._mock_quiz_question()
    
    # === MOCK IMPLEMENTATIONS ===
    
    def _mock_ask_response(self, question):
        """Mock realistic responses for common questions"""
        question_lower = question.lower()
        
        if "grammar" in question_lower:
            return """ASL grammar is visual and uses:
• Topic-Comment structure (different from English)
• Facial expressions as grammar markers
• Spatial referencing for pronouns
• Classifiers to show movement and shape
            
Example: Instead of "The car is red", you'd sign "CAR RED" with appropriate facial expression."""
        
        elif "practice" in question_lower:
            return """Great ASL practice tips:
1. Practice fingerspelling daily (start slow, build speed)
2. Record yourself and compare with native signers
3. Use facial expressions - they're essential!
4. Join Deaf community events
5. Use ASL everyday for common tasks"""
        
        elif "immerse" in question_lower:
            return """Immerse yourself in ASL:
• Watch Deaf YouTubers and vlogs
• Turn off sound and use ASL-only days
• Attend Deaf coffee chats
• Follow Deaf creators on social media
• Practice thinking in signs, not words"""
        
        else:
            return f"""Great question about: '{question}'
            
In mock mode, I can provide general ASL advice:
• Practice consistently every day
• Focus on facial expressions
• Learn from native signers
• Immerse yourself in Deaf culture
            
To enable full AI responses, set your OPENAI_API_KEY or GEMINI_API_KEY environment variable."""
    
    def _mock_lesson_response(self, topic):
        """Mock lesson generation"""
        topic_lower = topic.lower()
        
        lesson_template = f"""🤖 AI-GENERATED LESSON: {topic.upper()}

📚 OVERVIEW:
Learn how to sign '{topic}' in American Sign Language with proper grammar and cultural context.

✋ HANDSHAPE:
The handshape for '{topic}' typically uses [context-dependent description]. 
Practice forming this handshape in front of a mirror.

🎯 MOVEMENT:
Key movement patterns to master:
• Smooth, confident motion
• Precise start and end points
• Appropriate speed (not too fast/slow)

😊 FACIAL EXPRESSION:
Facial grammar is crucial! Use:
• Raised eyebrows for yes/no questions
• Furrowed brows for WH-questions
• Appropriate mouth morphemes

🌍 CULTURAL NOTES:
Understanding Deaf culture enhances your signing:
• Respect is shown through eye contact
• Introductions include name sign explanation
• Community values direct communication

💡 PRACTICE TIPS:
1. Practice 5 minutes daily
2. Record yourself signing
3. Compare with native signers online
4. Use it in sentences, not alone
5. Ask Deaf friends for feedback

🔗 RELATED SIGNS:
Learn these related concepts to build vocabulary...

📖 EXAMPLE SENTENCES:
Try using '{topic}' in these contexts:
• [Example 1]
• [Example 2]
• [Example 3]

Remember: Language learning is a journey. Keep practicing!"""
        
        return lesson_template
    
    def _mock_enhanced_description(self, sign, current_description):
        """Mock enhanced description"""
        return f"""📝 ENHANCED DESCRIPTION: {sign.upper()}

Original: {current_description}

✋ HANDSHAPE DETAILS:
The specific handshape uses fingers [detailed positioning]. Common mistakes include [common errors].

🎯 MOVEMENT NUANCES:
The movement should be [detailed motion description]. Pay attention to:
• Starting position: [details]
• Ending position: [details]
• Path: [arc/straight/circular]

⚠️ COMMON MISTAKES TO AVOID:
1. [Mistake 1 and why it's wrong]
2. [Mistake 2 and correction]
3. [Mistake 3 and tip]

💡 MEMORY AID:
Remember this sign by [mnemonic technique]. Associate it with [visual/semantic connection].

🔗 RELATED SIGNS:
Compare with: [related sign 1], [related sign 2]

🎯 PRACTICE DRILL:
Practice this sequence: [sign 1] → {sign} → [sign 2]"""
    
    def _mock_generate_image(self, sign, output_path):
        """Mock image generation - creates placeholder with sign text"""
        try:
            # Create a placeholder "AI generated" image
            img = Image.new('RGB', (512, 512), color='white')
            draw = ImageDraw.Draw(img)
            
            # Draw border
            draw.rectangle([10, 10, 502, 502], outline='#007acc', width=4)
            
            # Add "AI GENERATED" banner
            draw.rectangle([0, 0, 512, 60], fill='#007acc')
            try:
                font_banner = ImageFont.truetype("arial.ttf", 24)
            except Exception:
                font_banner = ImageFont.load_default()
            draw.text((256, 30), "AI GENERATED ASL", fill='white',
                      anchor="mm", font=font_banner)
            
            # Draw placeholder hand shape
            hand_color = '#fdbcb4'
            # Simple hand outline
            draw.ellipse([156, 156, 356, 356], fill=hand_color, outline='black', width=3)
            
            # Add sign name
            try:
                font = ImageFont.truetype("arial.ttf", 48)
                font_small = ImageFont.truetype("arial.ttf", 24)
            except Exception:
                font = ImageFont.load_default()
                font_small = ImageFont.load_default()

            draw.text((256, 400), sign.upper(), fill='black', anchor="mm", font=font)
            draw.text((256, 450), "Mock AI Image", fill='gray', anchor="mm", font=font_small)
            
            # Ensure output directory exists
            out_dir = os.path.dirname(output_path)
            if out_dir:
                os.makedirs(out_dir, exist_ok=True)

            # Save
            img.save(output_path, "PNG")
            return True
        except Exception as e:
            print(f"Mock image generation failed: {e}")
            return False
    
    def _mock_quiz_question(self):
        """Mock quiz question generation"""
        # Random challenging question
        questions = [
            {
                "sign": "COMPLEX",
                "question": "What does this sign mean?",
                "options": ["Simple", "Easy", "Complicated", "Basic"],
                "answer": "Complicated"
            },
            {
                "sign": "CULTURE",
                "question": "What is the best way to show respect in Deaf culture?",
                "options": ["Speak louder", "Maintain eye contact", "Look away", "Interrupt"],
                "answer": "Maintain eye contact"
            },
            {
                "sign": "GRAMMAR",
                "question": "What is the typical sentence structure in ASL?",
                "options": ["SVO like English", "Topic-Comment", "Random order", "Always SOV"],
                "answer": "Topic-Comment"
            }
        ]
        
        return random.choice(questions)
    
    # === UTILITY FUNCTIONS ===
    
    def load_api_key(self, filename):
        """Load API key from file"""
        try:
            with open(filename, 'r') as f:
                return f.read().strip()
        except:
            return None
    
    def save_conversation(self, conversation):
        """Save AI conversation to file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"asl_conversation_{timestamp}.txt"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(conversation)
            return filename
        except Exception as e:
            print(f"Failed to save conversation: {e}")
            return None