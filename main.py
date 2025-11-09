import customtkinter as ctk
from PIL import Image, ImageDraw, ImageFont, ImageTk
import tkinter as tk
import random
import requests
import os
import webbrowser
from io import BytesIO
from ai_helper import AIHelper
from asl_lessons import ASL_CONTENT, get_lesson
from quiz_engine import QuizEngine
from datetime import datetime

class ASLApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("ASL Learning Hub - AI Enhanced with Scrolling")
        self.geometry("1400x900")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        # UI constants (for consistent spacing and fonts)
        self.UI_PADDING = 10
        self.BUTTON_FONT = ctk.CTkFont(size=13, weight="bold")
        self.TITLE_FONT = ctk.CTkFont(size=18, weight="bold")
        self.ALPHABET_FONT = ctk.CTkFont(size=64, weight="bold")
        self.NORMAL_FONT = ctk.CTkFont(size=13)

        # Tracking variables
        self.current_items = []
        self.current_index = 0
        self.current_category = ""
        self.image_practice_score = 0
        self.image_practice_total = 0
        self.current_practice_item = None
        self.auto_advance_timer = None
        self.auto_advance = False
        self.quiz_session_active = False
        self.quiz_time_limit = None
        
        # Initialize components
        self.ai_helper = AIHelper()
        self.quiz_engine = QuizEngine(ASL_CONTENT)
        self.setup_directories()
        print("🚀 LAUNCHING WITH SCROLL WHEEL SUPPORT...")
        self.setup_ui()
        # Debounced resize handling for responsive image sizing
        self._resize_after_id = None
        self.bind('<Configure>', self._on_root_resize)
    
    def setup_directories(self):
        """Create asset directories"""
        folders = [
            'assets/asl_alphabet', 
            'assets/asl_numbers', 
            'assets/asl_common_phrases',
            'assets/ai_generated',
            'assets/ai_custom'
        ]
        for folder in folders:
            # If a file exists with the directory name, remove it so we can create the directory
            if os.path.exists(folder) and os.path.isfile(folder):
                try:
                    print(f"[DEBUG] Removing file blocking directory creation: {folder}")
                    os.remove(folder)
                except Exception as e:
                    print(f"[DEBUG] Failed to remove file {folder}: {e}")
            if not os.path.exists(folder):
                try:
                    os.makedirs(folder, exist_ok=True)
                except Exception as e:
                    print(f"[DEBUG] Failed to create directory {folder}: {e}")
    
    def get_asl_image(self, sign, category):
        """Get image with fallback chain: local -> web -> AI -> placeholder"""
        local_path = f"assets/asl_{category}/{sign}.png"
        print(f"[DEBUG] get_asl_image: sign={sign} category={category} local_path={local_path}")

        if os.path.exists(local_path):
            try:
                print(f"[DEBUG] Found local image at {local_path}")
                return Image.open(local_path)
            except Exception as e:
                print(f"[DEBUG] Failed opening local image: {e}")
                pass
        
        web_img = self.download_from_web(sign, category, local_path)
        if web_img:
            return web_img
        
        ai_path = f"assets/ai_generated/{sign}.png"
        if os.path.exists(ai_path):
            try:
                return Image.open(ai_path)
            except:
                pass
        
        print("[DEBUG] No local/web/ai image found; creating placeholder")
        return self.create_placeholder_image(sign, category)
    
    def get_video_url_for_phrase(self, sign):
        """Get LifePrint video URL for phrases"""
        sign_lower = sign.lower()
        sign_nospace = sign_lower.replace(" ", "")
        # LifePrint uses format: /pages-signs/h/hello.htm
        return f"https://www.lifeprint.com/asl101/pages-signs/{sign_nospace[0]}/{sign_nospace}.htm"
    
    def open_video_in_browser(self, url):
        """Open video URL in default browser"""
        try:
            print(f"[DEBUG] Opening video in browser: {url}")
            webbrowser.open(url)
        except Exception as e:
            print(f"[DEBUG] Failed to open browser: {e}")
    
    def download_from_web(self, sign, category, local_path):
        """Download ASL image from web sources"""
        urls_to_try = []
        
        if category == "alphabet":
            # Try LifePrint for alphabet (these work well)
            urls_to_try.append(f"https://www.lifeprint.com/asl101/fingerspelling/images/{sign.lower()}.gif")
        elif category == "numbers":
            # Try LifePrint numbers with correct URL pattern
            sign_num = sign.strip()
            
            # LifePrint has number01.jpg through number10.jpg, but not number00.jpg
            if sign_num == "0":
                # Zero uses the letter O handshape
                urls_to_try.append(f"https://www.lifeprint.com/asl101/fingerspelling/images/o.gif")
            else:
                # Format: number01.jpg, number02.jpg, etc.
                padded_num = sign_num.zfill(2)  # Pad with zero: "1" -> "01"
                urls_to_try.append(f"https://www.lifeprint.com/asl101/signjpegs/numbers/number{padded_num}.jpg")
        elif category == "common_phrases":
            # For phrases, we'll use video - return None to trigger video display
            print(f"[DEBUG] Phrases use video - skipping image download for: {sign}")
            return None
        
        # Try each URL pattern
        for url in urls_to_try:
            try:
                print(f"[DEBUG] Attempting: {url}")
                response = requests.get(url, timeout=5)
                if response.status_code == 200:
                    # Check if it's actually an image
                    content_type = response.headers.get('content-type', '')
                    if 'image' in content_type or url.endswith(('.gif', '.jpg', '.png', '.jpeg')):
                        try:
                            img = Image.open(BytesIO(response.content))
                            # Ensure directory exists
                            out_dir = os.path.dirname(local_path)
                            if out_dir:
                                os.makedirs(out_dir, exist_ok=True)
                            img.save(local_path, "PNG")
                            print(f"[DEBUG] ✓ Downloaded: {sign}")
                            return img
                        except Exception as e:
                            print(f"[DEBUG] Failed to process image: {e}")
                            continue
            except Exception as e:
                print(f"[DEBUG] Failed: {e}")
                continue
        
        print(f"[DEBUG] ✗ No images found for: {sign}")
        return None
    
    def create_placeholder_image(self, sign, category):
        """Create placeholder image"""
        img = Image.new('RGB', (380, 380), color='#2b2b2b')
        draw = ImageDraw.Draw(img)
        draw.rounded_rectangle([10, 10, 370, 370], radius=20, 
                              outline='#ffaa00', width=4)
        
        try:
            font = ImageFont.truetype("arial.ttf", 80)
            font_small = ImageFont.truetype("arial.ttf", 22)
        except:
            font = ImageFont.load_default()
            font_small = ImageFont.load_default()
        
        draw.text((190, 150), sign, fill='white', anchor="mm", font=font)
        draw.text((190, 230), "NO IMAGE FOUND", fill='#ffaa00', anchor="mm", font=font_small)
        draw.text((190, 260), f"Category: {category}", fill='gray', anchor="mm", font=font_small)
        
        return img
    
    def setup_ui(self):
        """Setup main interface with GRID layout"""
        # Header bar (title + status)
        header_bar = ctk.CTkFrame(self, fg_color="transparent")
        header_bar.pack(fill='x', padx=self.UI_PADDING, pady=(self.UI_PADDING, 6))

        header = ctk.CTkLabel(header_bar, text="🤟 ASL Learning Hub", font=self.TITLE_FONT)
        header.grid(row=0, column=0, sticky='w')

        self.api_status = ctk.CTkLabel(
            header_bar,
            text=f"AI Status: {'✅ Ready' if self.ai_helper.is_available() else '❌ Mock Mode'}",
            font=self.NORMAL_FONT,
            text_color="green" if self.ai_helper.is_available() else "orange"
        )
        self.api_status.grid(row=0, column=1, sticky='e')
        header_bar.grid_columnconfigure(0, weight=1)
        
        # Main TabView
        self.main_tabs = ctk.CTkTabview(self)
        self.main_tabs.pack(fill="both", expand=True, padx=self.UI_PADDING, pady=(0, self.UI_PADDING))
        
        # Create tabs
        self.tab_lessons = self.main_tabs.add("📖 Lessons")
        self.tab_quiz = self.main_tabs.add("🎯 Quiz")
        self.tab_image_practice = self.main_tabs.add("🖼️ Image Practice")
        self.tab_ai = self.main_tabs.add("🤖 AI Assistant")
        self.tab_progress = self.main_tabs.add("📊 Progress")
        
        # Setup each tab with GRID
        self.setup_lessons_tab_grid()
        self.setup_quiz_tab_grid()
        self.setup_image_practice_tab_grid()
        self.setup_ai_tab_grid()
        self.setup_progress_tab_grid()

        # Load a default lesson so the UI isn't empty on start (helps debugging)
        try:
            print("[DEBUG] Loading default lesson: alphabet")
            self.load_lesson("alphabet")
        except Exception as e:
            print(f"[DEBUG] load_lesson failed: {e}")
    
    # === GRID-BASED TAB SETUPS ===
    
    def setup_lessons_tab_grid(self):
        """📖 Lessons tab - single row toolbar + 3 column layout"""
        # Configure grid weights
        self.tab_lessons.grid_columnconfigure(0, weight=1)
        self.tab_lessons.grid_rowconfigure(0, weight=0)  # toolbar row
        self.tab_lessons.grid_rowconfigure(1, weight=1)  # content row expands
        
        # Row 0: Single-row toolbar with all 5 buttons
        toolbar = ctk.CTkFrame(self.tab_lessons, fg_color='transparent')
        toolbar.grid(row=0, column=0, pady=(6, 10), padx=self.UI_PADDING, sticky='ew')
        
        # All 5 buttons in a horizontal row
        ctk.CTkButton(toolbar, text="ALPHABET", command=lambda: self.load_lesson("alphabet"), width=110, height=32, fg_color="blue", font=self.BUTTON_FONT).pack(side="left", padx=4)
        ctk.CTkButton(toolbar, text="NUMBERS", command=lambda: self.load_lesson("numbers"), width=110, height=32, fg_color="green", font=self.BUTTON_FONT).pack(side="left", padx=4)
        ctk.CTkButton(toolbar, text="PHRASES", command=lambda: self.load_lesson("common_phrases"), width=110, height=32, fg_color="purple", font=self.BUTTON_FONT).pack(side="left", padx=4)
        self.gen_lesson_btn = ctk.CTkButton(toolbar, text="✨ CUSTOM", command=self.generate_ai_lesson, width=110, height=32, fg_color="orange", font=self.BUTTON_FONT)
        self.gen_lesson_btn.pack(side="left", padx=4)
        self.enhance_btn = ctk.CTkButton(toolbar, text="📝 ENHANCE", command=self.enhance_description, width=110, height=32, fg_color="purple", font=self.BUTTON_FONT)
        self.enhance_btn.pack(side="left", padx=4)
        
        # Row 1: Three-column content layout (alphabet sign | image | description)
        content_frame = ctk.CTkFrame(self.tab_lessons, fg_color='transparent')
        content_frame.grid(row=1, column=0, sticky='nsew', padx=self.UI_PADDING, pady=(0, self.UI_PADDING))
        
        # Configure 3 equal-width columns
        content_frame.grid_columnconfigure(0, weight=1)
        content_frame.grid_columnconfigure(1, weight=1)
        content_frame.grid_columnconfigure(2, weight=2)
        content_frame.grid_rowconfigure(0, weight=1)
        
        # Column 1: Alphabet sign (prominent, large)
        left_col = ctk.CTkFrame(content_frame, fg_color='transparent')
        left_col.grid(row=0, column=0, sticky='nsew', padx=(0, 8))
        
        self.lessons_sign_label = ctk.CTkLabel(left_col, text="A", font=self.ALPHABET_FONT, text_color="#00ff00")
        self.lessons_sign_label.pack(expand=True, pady=20)
        self.lessons_sign_label.bind('<MouseWheel>', self.on_lesson_mouse_wheel)
        self.lessons_sign_label.bind('<Button-4>', self.on_lesson_mouse_wheel)
        self.lessons_sign_label.bind('<Button-5>', self.on_lesson_mouse_wheel)
        
        # Navigation buttons under alphabet sign (compact)
        nav_frame = ctk.CTkFrame(left_col, fg_color='transparent')
        nav_frame.pack(pady=(0, 10))
        ctk.CTkButton(nav_frame, text="◀", command=self.previous_sign, width=50, height=28, font=self.BUTTON_FONT).pack(side='left', padx=4)
        self.auto_btn = ctk.CTkButton(nav_frame, text="AUTO", command=self.toggle_auto_advance, width=60, height=28, fg_color="gray", font=self.BUTTON_FONT)
        self.auto_btn.pack(side='left', padx=4)
        ctk.CTkButton(nav_frame, text="▶", command=self.next_sign, width=50, height=28, font=self.BUTTON_FONT).pack(side='left', padx=4)
        
        # Column 2: Image
        center_col = ctk.CTkFrame(content_frame, fg_color='transparent')
        center_col.grid(row=0, column=1, sticky='nsew', padx=(0, 8))
        
        self.lessons_image_label = ctk.CTkLabel(center_col, text="")
        self.lessons_image_label.pack(expand=True, pady=20)
        
        # Column 3: Description
        right_col = ctk.CTkFrame(content_frame, fg_color='transparent')
        right_col.grid(row=0, column=2, sticky='nsew')
        
        self.lessons_description = ctk.CTkTextbox(right_col, font=self.NORMAL_FONT, text_color="white")
        self.lessons_description.pack(fill='both', expand=True)
        self.lessons_description.insert("1.0", "Welcome! Select a lesson above. Use mouse wheel over the alphabet to navigate signs.")

    # === RESPONSIVE HELPERS ===

    def _on_root_resize(self, event):
        """Debounced resize handler to update responsive image sizes."""
        try:
            if self._resize_after_id:
                self.after_cancel(self._resize_after_id)
        except Exception:
            pass
        self._resize_after_id = self.after(150, self._refresh_responsive_images)

    def _compute_image_size(self):
        """Compute a responsive square image size based on current window width."""
        try:
            # Smaller image so it fits in the center column
            w = max(200, int(self.winfo_width() * 0.22))
        except Exception:
            w = 280
        # clamp to reasonable desktop sizes
        return min(380, max(200, w))

    def _refresh_responsive_images(self):
        """Refresh displayed images when window resizes.
        Only refreshes the currently visible lesson/practice image to avoid heavy work.
        """
        try:
            size = self._compute_image_size()
            # refresh lesson image
            if getattr(self, 'current_items', None):
                # re-render current sign image at new size
                try:
                    sign, _ = self.current_items[self.current_index]
                    img = self.get_asl_image(sign, self.current_category)
                    img = img.resize((size, size), Image.Resampling.LANCZOS)
                    try:
                        ctk_img = ctk.CTkImage(light_image=img, size=(size, size))
                        self.lessons_image_label.configure(image=ctk_img, text="")
                        self.lessons_image_label.image = ctk_img
                    except Exception:
                        img_tk = ImageTk.PhotoImage(img)
                        self.lessons_image_label.configure(image=img_tk, text="")
                        self.lessons_image_label.image = img_tk
                except Exception:
                    pass
            # refresh practice image
            if getattr(self, 'current_practice_item', None):
                try:
                    sign = self.current_practice_item[0]
                    img = self.get_asl_image(sign, self.current_practice_item[2])
                    img = img.resize((size, size), Image.Resampling.LANCZOS)
                    try:
                        ctk_img = ctk.CTkImage(light_image=img, size=(size, size))
                        self.practice_image_label.configure(image=ctk_img, text="")
                        self.practice_image_label.image = ctk_img
                    except Exception:
                        img_tk = ImageTk.PhotoImage(img)
                        self.practice_image_label.configure(image=img_tk, text="")
                        self.practice_image_label.image = img_tk
                except Exception:
                    pass
        finally:
            self._resize_after_id = None
    
    def setup_quiz_tab_grid(self):
        """🎯 Quiz tab using GRID layout"""
        self.tab_quiz.grid_columnconfigure(0, weight=1)
        
        # Row 0: Title
        ctk.CTkLabel(self.tab_quiz, text="ASL Quiz", 
                    font=ctk.CTkFont(size=24, weight="bold")).grid(row=0, column=0, pady=20)
        
        # Row 1: Quiz mode selector
        mode_frame = ctk.CTkFrame(self.tab_quiz)
        mode_frame.grid(row=1, column=0, pady=10)
        
        ctk.CTkLabel(mode_frame, text="Mode:", 
                    font=ctk.CTkFont(size=18)).pack(side="left", padx=10)
        
        self.quiz_mode = ctk.StringVar(value="normal")
        modes = [("Normal", "normal"), ("Timed", "timed"), ("AI Questions", "ai")]
        for text, value in modes:
            ctk.CTkRadioButton(mode_frame, text=text, variable=self.quiz_mode, 
                              value=value).pack(side="left", padx=10)
        
        # Row 2: Question display
        self.quiz_question = ctk.CTkLabel(self.tab_quiz, text="Press 'START QUIZ' to begin!",
                                         font=ctk.CTkFont(size=22))
        self.quiz_question.grid(row=2, column=0, pady=30)
        
        # Row 3-6: Answer buttons (4 options)
        self.quiz_buttons = []
        option_labels = ["A)", "B)", "C)", "D)"]
        for i in range(4):
            btn = ctk.CTkButton(
                self.tab_quiz, 
                text=f"{option_labels[i]} (answer option {i+1})", 
                width=500, 
                height=60,
                command=lambda idx=i: self.answer_quiz(idx),
                font=ctk.CTkFont(size=18),
                state="disabled",
                fg_color="gray"
            )
            btn.grid(row=3+i, column=0, pady=10)
            self.quiz_buttons.append(btn)
        
        # Row 7: Feedback
        self.quiz_feedback = ctk.CTkLabel(self.tab_quiz, text="", 
                                         font=ctk.CTkFont(size=22, weight="bold"),
                                         height=60)
        self.quiz_feedback.grid(row=7, column=0, pady=20)
        
        # Row 8: Control buttons
        control_frame = ctk.CTkFrame(self.tab_quiz, fg_color="transparent")
        control_frame.grid(row=8, column=0, pady=20)
        control_frame.grid_columnconfigure((0,1), weight=1)
        
        self.start_quiz_btn = ctk.CTkButton(
            control_frame, 
            text="🚀 START QUIZ", 
            command=self.start_quiz_session, 
            width=200, height=55,
            font=ctk.CTkFont(size=20, weight="bold"), 
            fg_color="green"
        )
        self.start_quiz_btn.grid(row=0, column=0, padx=10)
        
        self.next_q_btn = ctk.CTkButton(
            control_frame, 
            text="➡️ NEXT", 
            command=self.load_quiz_question, 
            width=200, height=55,
            font=ctk.CTkFont(size=20, weight="bold")
        )
        self.next_q_btn.grid(row=0, column=1, padx=10)
        
        # Row 9: Stats
        self.quiz_stats = ctk.CTkLabel(self.tab_quiz, text="Session: 0/0 | Score: 0%", 
                                      font=ctk.CTkFont(size=16))
        self.quiz_stats.grid(row=9, column=0, pady=10)
        
        # Row 10: Timer display
        self.quiz_timer_label = ctk.CTkLabel(self.tab_quiz, text="", 
                                            font=ctk.CTkFont(size=18, weight="bold"))
        self.quiz_timer_label.grid(row=10, column=0, pady=5)
    
    def setup_image_practice_tab_grid(self):
        """🖼️ Image Practice using GRID with SCROLL WHEEL"""
        self.tab_image_practice.grid_columnconfigure(0, weight=1)
        
        # Row 0: Title with scroll wheel hint
        title_frame = ctk.CTkFrame(self.tab_image_practice, fg_color="transparent")
        title_frame.grid(row=0, column=0, pady=20)
        
        ctk.CTkLabel(title_frame, text="Image Practice Mode", 
                    font=ctk.CTkFont(size=24, weight="bold")).pack()
        ctk.CTkLabel(title_frame, text="🖱️ Scroll wheel to load next image", 
                    font=ctk.CTkFont(size=14), text_color="gray").pack()
        
        # Row 1: Image (scrollable container)
        img_container = ctk.CTkFrame(self.tab_image_practice, border_width=2, border_color="#444")
        img_container.grid(row=1, column=0, pady=20, padx=20)
        # Bind wheel events when hovering the image container for reliable scrolling
        img_container.bind("<Enter>", lambda e: self._bind_mousewheel_for_image_practice())
        img_container.bind("<Leave>", lambda e: self._unbind_mousewheel_for_image_practice())
        
        self.practice_image_label = ctk.CTkLabel(
            img_container, 
            text="Scroll wheel or click buttons\n🖱️ ↕️",
            width=420, height=420
        )
        self.practice_image_label.pack(pady=20, padx=20)
        
        # Row 2: Answer input
        answer_frame = ctk.CTkFrame(self.tab_image_practice)
        answer_frame.grid(row=2, column=0, pady=20)
        
        ctk.CTkLabel(answer_frame, text="What sign is this?", 
                    font=ctk.CTkFont(size=20)).pack(side="left")
        self.practice_answer = ctk.CTkEntry(answer_frame, placeholder_text="Type answer...",
                                           width=300, font=ctk.CTkFont(size=18))
        self.practice_answer.pack(side="left", padx=15)
        
        # Row 3: Buttons
        button_frame = ctk.CTkFrame(self.tab_image_practice, fg_color="transparent")
        button_frame.grid(row=3, column=0, pady=20)
        button_frame.grid_columnconfigure((0,1,2), weight=1)
        
        self.new_img_btn = ctk.CTkButton(
            button_frame, 
            text="NEW IMAGE", 
            command=self.load_image_practice,
            width=150, height=50, fg_color="blue",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.new_img_btn.grid(row=0, column=0, padx=10)
        
        self.gen_ai_img_btn = ctk.CTkButton(
            button_frame, 
            text="🎨 GENERATE AI IMAGE", 
            command=self.generate_ai_image,
            width=180, height=50, fg_color="orange",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.gen_ai_img_btn.grid(row=0, column=1, padx=10)
        
        self.submit_btn = ctk.CTkButton(
            button_frame, 
            text="SUBMIT ANSWER", 
            command=self.check_image_answer,
            width=150, height=50, fg_color="green",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.submit_btn.grid(row=0, column=2, padx=10)
        
        # Row 4: Feedback
        self.practice_feedback = ctk.CTkLabel(
            self.tab_image_practice, 
            text="", 
            font=ctk.CTkFont(size=26, weight="bold"),
            height=80
        )
        self.practice_feedback.grid(row=4, column=0, pady=20)
        
        # Row 5: Stats
        self.practice_stats = ctk.CTkLabel(self.tab_image_practice, 
                                          text="Score: 0/0 (0%)",
                                          font=ctk.CTkFont(size=18))
        self.practice_stats.grid(row=5, column=0, pady=10)
    
    def setup_ai_tab_grid(self):
        """🤖 AI Assistant using GRID layout"""
        self.tab_ai.grid_columnconfigure(0, weight=1)
        
        # Row 0: Title
        ctk.CTkLabel(self.tab_ai, text="AI Assistant", 
                    font=ctk.CTkFont(size=24, weight="bold")).grid(row=0, column=0, pady=20)
        
        # Row 1: Chat display
        self.chat_display = ctk.CTkTextbox(self.tab_ai, width=750, height=500,
                                          font=ctk.CTkFont(size=14))
        self.chat_display.grid(row=1, column=0, pady=10, padx=10)
        self.chat_display.insert("end", "AI: Hello! Ask me anything about ASL!\n\n")
        
        # Row 2: Input area
        input_frame = ctk.CTkFrame(self.tab_ai)
        input_frame.grid(row=2, column=0, pady=10, padx=10, sticky="ew")
        input_frame.grid_columnconfigure(0, weight=1)
        
        self.ai_input = ctk.CTkEntry(input_frame, 
                                    placeholder_text="Type your question here...",
                                    width=600, font=ctk.CTkFont(size=16))
        self.ai_input.grid(row=0, column=0, sticky="ew", padx=(0, 15))
        
        ctk.CTkButton(input_frame, text="SEND", width=100, height=40,
                     command=self.send_ai_message, 
                     font=ctk.CTkFont(size=16)).grid(row=0, column=1)
        
        self.ai_input.bind("<Return>", lambda e: self.send_ai_message())
        
        # Row 3: Quick action buttons
        quick_frame = ctk.CTkFrame(self.tab_ai)
        quick_frame.grid(row=3, column=0, pady=10)
        
        ctk.CTkButton(quick_frame, text="Explain Grammar", 
                     command=lambda: self.quick_ai_ask("Explain ASL grammar"),
                     width=150).pack(side="left", padx=5)
        ctk.CTkButton(quick_frame, text="Practice Tips", 
                     command=lambda: self.quick_ai_ask("Give me ASL practice tips"),
                     width=150).pack(side="left", padx=5)
    
    def setup_progress_tab_grid(self):
        """📊 Progress using GRID layout"""
        self.tab_progress.grid_columnconfigure(0, weight=1)
        
        # Row 0: Title
        ctk.CTkLabel(self.tab_progress, text="Your Learning Progress", 
                    font=ctk.CTkFont(size=24, weight="bold")).grid(row=0, column=0, pady=20)
        
        # Row 1: Stats textbox
        self.stats_text = ctk.CTkTextbox(self.tab_progress, width=600, height=450,
                                        font=ctk.CTkFont(size=16))
        self.stats_text.grid(row=1, column=0, pady=20)
        self.update_stats()
        
        # Row 2: Export button
        ctk.CTkButton(self.tab_progress, text="📤 Export Progress", 
                     command=self.export_progress, width=200, height=40,
                     font=ctk.CTkFont(size=16)).grid(row=2, column=0, pady=10)
    
    # === MOUSE WHEEL HANDLERS ===
    
    def on_lesson_mouse_wheel(self, event):
        """Handle mouse wheel in lessons tab"""
        if not self.current_items:
            return
        # Determine scroll direction (cross-platform)
        delta = 0
        # Windows and macOS: event.delta (positive = up, negative = down)
        if hasattr(event, 'delta') and event.delta:
            delta = event.delta
        else:
            # Linux: use event.num 4 (up) and 5 (down)
            num = getattr(event, 'num', None)
            if num == 5:
                delta = -1
            elif num == 4:
                delta = 1

        print(f"[DEBUG] on_lesson_mouse_wheel delta={delta}")
        if delta < 0:
            print("[DEBUG] lesson scroll -> next_sign")
            self.next_sign()
        elif delta > 0:
            print("[DEBUG] lesson scroll -> previous_sign")
            self.previous_sign()
    
    def on_image_practice_wheel(self, event):
        """Handle mouse wheel in image practice tab"""
        # Load next random image on scroll (same behavior for up/down)
        delta = 0
        if hasattr(event, 'delta') and event.delta:
            delta = event.delta
        else:
            num = getattr(event, 'num', None)
            if num == 5:
                delta = -1
            elif num == 4:
                delta = 1

        print(f"[DEBUG] on_image_practice_wheel delta={delta}")
        if delta != 0:
            # For image practice, either direction loads a new image
            print("[DEBUG] image-practice scroll -> load_image_practice")
            self.load_image_practice()

    def _on_lessons_enter(self, event):
        """Called when mouse enters lessons scroll container."""
        print("[DEBUG] Mouse entered lessons container")
        self._bind_mousewheel_for_lessons()

    def _on_lessons_leave(self, event):
        """Called when mouse leaves lessons scroll container."""
        print("[DEBUG] Mouse left lessons container")
        self._unbind_mousewheel_for_lessons()

    # Helper methods to bind/unbind mousewheel globally when hovering frames
    def _bind_mousewheel_for_lessons(self):
        try:
            self.bind_all("<MouseWheel>", self.on_lesson_mouse_wheel)
            self.bind_all("<Button-4>", self.on_lesson_mouse_wheel)
            self.bind_all("<Button-5>", self.on_lesson_mouse_wheel)
        except Exception:
            pass

    def _unbind_mousewheel_for_lessons(self):
        try:
            self.unbind_all("<MouseWheel>")
            self.unbind_all("<Button-4>")
            self.unbind_all("<Button-5>")
        except Exception:
            pass

    def _bind_mousewheel_for_image_practice(self):
        try:
            self.bind_all("<MouseWheel>", self.on_image_practice_wheel)
            self.bind_all("<Button-4>", self.on_image_practice_wheel)
            self.bind_all("<Button-5>", self.on_image_practice_wheel)
        except Exception:
            pass

    def _unbind_mousewheel_for_image_practice(self):
        try:
            self.unbind_all("<MouseWheel>")
            self.unbind_all("<Button-4>")
            self.unbind_all("<Button-5>")
        except Exception:
            pass
    
    # === CORE FUNCTIONALITY ===
    
    def load_lesson(self, category):
        """Load standard lesson"""
        self.current_category = category
        self.current_items = list(get_lesson(category).items())
        self.current_index = 0
        self.show_lesson_sign()
    
    def show_lesson_sign(self):
        """Display current sign in lesson"""
        if not self.current_items:
            return
        
        sign, description = self.current_items[self.current_index]
        print(f"[DEBUG] show_lesson_sign -> sign={sign} category={self.current_category}")
        self.lessons_sign_label.configure(text=sign, text_color="#00ff00")
        
        # Destroy any existing video frame
        if hasattr(self, '_video_frame') and self._video_frame:
            try:
                self._video_frame.destroy()
                self._video_frame = None
            except:
                pass
        
        # For phrases, show video player instead of static image
        if self.current_category == "common_phrases":
            video_url = self.get_video_url_for_phrase(sign)
            print(f"[DEBUG] Phrase detected - video URL: {video_url}")
            
            # Create a clickable frame with video icon and auto-open
            self._video_frame = ctk.CTkFrame(self.lessons_image_label.master, fg_color="#1a1a1a", corner_radius=15)
            self._video_frame.place(relx=0.5, rely=0.5, anchor="center")
            
            # Video icon and text
            ctk.CTkLabel(self._video_frame, text="🎬", font=ctk.CTkFont(size=80)).pack(pady=(30, 10))
            ctk.CTkLabel(self._video_frame, text="ASL Video", font=ctk.CTkFont(size=20, weight="bold"), 
                        text_color="#4a9eff").pack()
            ctk.CTkLabel(self._video_frame, text=f"'{sign}'", font=ctk.CTkFont(size=16), 
                        text_color="white").pack(pady=5)
            
            play_btn = ctk.CTkButton(
                self._video_frame, 
                text="▶ PLAY VIDEO",
                command=lambda: self.open_video_in_browser(video_url),
                width=200, height=45,
                font=ctk.CTkFont(size=16, weight="bold"),
                fg_color="#4a9eff",
                hover_color="#3a7fdf"
            )
            play_btn.pack(pady=(15, 30))
            
            # Auto-play video on load
            self.after(500, lambda: self.open_video_in_browser(video_url))
            
            # Hide the image label
            self.lessons_image_label.configure(text="")
            
        else:
            # For alphabet and numbers, show image as before
            img = self.get_asl_image(sign, self.current_category)
            img = img.resize((380, 380), Image.Resampling.LANCZOS)
            try:
                ctk_img = ctk.CTkImage(light_image=img, size=(380, 380))
                self.lessons_image_label.configure(image=ctk_img, text="")
                self.lessons_image_label.image = ctk_img
            except Exception as e:
                print(f"[DEBUG] CTkImage failed: {e}, trying PhotoImage")
                # Fallback to PhotoImage if CTkImage fails
                img_tk = ImageTk.PhotoImage(img)
                self.lessons_image_label.configure(image=img_tk, text="")
                self.lessons_image_label.image = img_tk
        
        self.lessons_description.delete("1.0", "end")
        self.lessons_description.insert("end", f"📝 HOW TO SIGN '{sign.upper()}':\n\n")
        self.lessons_description.insert("end", description)
        if self.current_category == "common_phrases":
            self.lessons_description.insert("end", "\n\n🎬 VIDEO: Watch the video demonstration to learn this sign!")
        else:
            self.lessons_description.insert("end", "\n\n💡 TIP: Practice in front of a mirror!")
        
        if self.auto_advance:
            self.schedule_auto_advance()
    
    def generate_ai_lesson(self):
        """Generate custom lesson using AI"""
        # Mock mode now works - no need to block it
        
        dialog = ctk.CTkInputDialog(
            text="What topic would you like to learn about?",
            title="Generate Custom Lesson"
        )
        topic = dialog.get_input()
        
        if not topic or not topic.strip():
            return
        
        self.lessons_sign_label.configure(text=f"🤖 Generating: {topic}")
        self.lessons_description.delete("1.0", "end")
        self.lessons_description.insert("end", f"Generating personalized lesson about '{topic}'...\n\n")
        self.update()
        
        try:
            lesson_content = self.ai_helper.generate_lesson(topic)
            
            self.lessons_description.delete("1.0", "end")
            self.lessons_description.insert("end", f"✨ AI-GENERATED LESSON: {topic.upper()}\n\n")
            self.lessons_description.insert("end", lesson_content)
            
            img_path = f"assets/ai_generated/{topic.replace(' ', '_')}.png"
            if not os.path.exists(img_path):
                # Ensure directory exists
                os.makedirs(os.path.dirname(img_path), exist_ok=True)
                self.ai_helper.generate_sign_image(topic, img_path)
            
            if os.path.exists(img_path):
                img = Image.open(img_path)
                img = img.resize((380, 380), Image.Resampling.LANCZOS)
                try:
                    ctk_img = ctk.CTkImage(light_image=img, size=(380, 380))
                    self.lessons_image_label.configure(image=ctk_img, text="")
                    self.lessons_image_label.image = ctk_img
                except Exception:
                    img_tk = ImageTk.PhotoImage(img)
                    self.lessons_image_label.configure(image=img_tk, text="")
                    self.lessons_image_label.image = img_tk
            
        except Exception as e:
            self.lessons_description.insert("end", f"\n❌ Error: {str(e)}")
    
    def enhance_description(self):
        """Enhance current description with AI"""
        if not self.current_items:
            return
        
        sign, description = self.current_items[self.current_index]
        
        # Show loading state
        self.lessons_description.delete("1.0", "end")
        self.lessons_description.insert("end", f"🤖 Enhancing description for '{sign}'...\n\nPlease wait...")
        self.update()
        
        try:
            enhanced = self.ai_helper.enhance_description(sign, description)
            self.lessons_description.delete("1.0", "end")
            self.lessons_description.insert("end", enhanced)
        except Exception as e:
            self.lessons_description.delete("1.0", "end")
            self.lessons_description.insert("end", f"📝 HOW TO SIGN '{sign.upper()}':\n\n{description}\n\n❌ Enhancement error: {str(e)}")
    
    def start_quiz_session(self):
        """Initialize quiz session"""
        mode = self.quiz_mode.get()
        
        if mode == "ai" and not self.ai_helper.is_available():
            self.quiz_question.configure(text="❌ AI mode requires API configuration")
            return
        
        self.quiz_engine.reset_session()
        self.quiz_session_active = True
        
        if mode == "timed":
            self.quiz_time_limit = 10
        else:
            self.quiz_time_limit = None
        
        self.quiz_feedback.configure(text="", fg_color="transparent")
        self.update_quiz_stats()
        
        # Change START QUIZ button appearance
        self.start_quiz_btn.configure(text="🔄 RESTART QUIZ", fg_color="orange")
        
        # Auto-load first question
        self.load_quiz_question()
    
    def load_quiz_question(self):
        """Load next quiz question"""
        if not self.quiz_session_active:
            self.quiz_question.configure(text="❌ Please start a quiz session first!")
            return
        
        mode = self.quiz_mode.get()
        
        # Stop any existing timer
        if hasattr(self, '_quiz_timer_id') and self._quiz_timer_id:
            try:
                self.after_cancel(self._quiz_timer_id)
                self._quiz_timer_id = None
            except:
                pass
        
        try:
            if mode == "ai":
                q = self.quiz_engine.generate_ai_question(self.ai_helper)
            else:
                q = self.quiz_engine.get_random_question()
            
            if not q:
                self.quiz_question.configure(text="❌ No questions available!")
                return
            
            self.quiz_question.configure(text=f"What is '{q['sign']}'?")
            option_labels = ["A)", "B)", "C)", "D)"]
            for i, option in enumerate(q['options']):
                self.quiz_buttons[i].configure(
                    text=f"{option_labels[i]} {option}",
                    state="normal",
                    fg_color=["#3B8ED0", "#1F6AA5"]
                )
            
            self.quiz_feedback.configure(text="")
            self.quiz_timer_label.configure(text="")
            
            if self.quiz_time_limit:
                self.quiz_time_remaining = self.quiz_time_limit
                self.start_quiz_timer()
                
        except Exception as e:
            self.quiz_question.configure(text=f"❌ Error: {str(e)}")
    
    def start_quiz_timer(self):
        """Start countdown timer for timed quiz mode"""
        if not hasattr(self, 'quiz_time_remaining'):
            self.quiz_time_remaining = self.quiz_time_limit
        
        if self.quiz_time_remaining > 0:
            self.quiz_timer_label.configure(text=f"⏱️ Time: {self.quiz_time_remaining}s")
            self.quiz_time_remaining -= 1
            self._quiz_timer_id = self.after(1000, self.start_quiz_timer)
        else:
            self.quiz_timer_label.configure(text="⏱️ TIME'S UP!", text_color="red")
            # Auto-advance to next question
            self.after(1500, self.load_quiz_question)
    
    def answer_quiz(self, button_index):
        """Process quiz answer"""
        if not self.quiz_session_active:
            return
        
        # Stop timer if running
        if hasattr(self, '_quiz_timer_id'):
            try:
                self.after_cancel(self._quiz_timer_id)
                self._quiz_timer_id = None
            except:
                pass
        
        selected = self.quiz_buttons[button_index].cget("text")
        # Strip the "A) ", "B) ", etc. prefix
        if len(selected) > 2 and selected[1] == ')':
            selected = selected[3:]  # Remove "A) " or similar
        
        is_correct = self.quiz_engine.check_answer(selected)

        if is_correct:
            text = "✅ CORRECT! Well done!"
            fg = "darkgreen"
            # Highlight the correct button briefly
            self.quiz_buttons[button_index].configure(fg_color="green")
            self.after(800, lambda: self.quiz_buttons[button_index].configure(fg_color=["#3B8ED0", "#1F6AA5"]))
        else:
            # current_question is a dict (see QuizEngine)
            correct = None
            try:
                correct = self.quiz_engine.current_question.get('answer')
            except Exception:
                correct = None
            text = f"❌ WRONG!\nCorrect answer: {correct if correct is not None else 'N/A'}"
            fg = "darkred"
            # Briefly show red on the wrong button
            self.quiz_buttons[button_index].configure(fg_color="darkred")
            self.after(800, lambda: self.quiz_buttons[button_index].configure(fg_color=["#3B8ED0", "#1F6AA5"]))
        
        self.quiz_feedback.configure(text=text, text_color="white", fg_color=fg)
        self.quiz_timer_label.configure(text="")  # Clear timer
        self.update_quiz_stats()
        self.update_stats()
    
    def update_quiz_stats(self):
        """Update quiz statistics"""
        stats = self.quiz_engine.get_stats()
        self.quiz_stats.configure(
            text=f"Session: {stats['score']}/{stats['total']} | Accuracy: {stats['percentage']:.1f}%"
        )
    
    def load_image_practice(self):
        """Load random image for practice"""
        all_items = []
        for cat, items in ASL_CONTENT.items():
            all_items.extend([(k, v, cat) for k, v in items.items()])
        
        if not all_items:
            return
        
        sign, desc, category = random.choice(all_items)
        self.current_practice_item = (sign, desc, category)
        
        img = self.get_asl_image(sign, category)
        img = img.resize((380, 380), Image.Resampling.LANCZOS)
        try:
            ctk_img = ctk.CTkImage(light_image=img, size=(380, 380))
            self.practice_image_label.configure(image=ctk_img, text="")
            self.practice_image_label.image = ctk_img
        except Exception:
            img_tk = ImageTk.PhotoImage(img)
            self.practice_image_label.configure(image=img_tk, text="")
            self.practice_image_label.image = img_tk
        
        self.practice_feedback.configure(text="", fg_color="transparent")
        self.practice_answer.delete(0, "end")
        self.practice_answer.focus()
    
    def generate_ai_image(self):
        """Generate image using AI"""
        if not self.ai_helper.is_available():
            self.practice_feedback.configure(
                text="⚠️ AI unavailable. Add API key for image generation.",
                text_color="white", fg_color="orange"
            )
            return
        
        dialog = ctk.CTkInputDialog(
            text="Enter the sign to generate:",
            title="AI Image Generation"
        )
        sign = dialog.get_input()
        
        if not sign or not sign.strip():
            return
        
        self.practice_feedback.configure(
            text=f"🎨 Generating image for '{sign}'...",
            text_color="white", fg_color="blue"
        )
        self.update()
        
        try:
            output_path = f"assets/ai_custom/{sign.replace(' ', '_')}.png"
            os.makedirs("assets/ai_custom", exist_ok=True)
            
            success = self.ai_helper.generate_sign_image(sign, output_path)
            
            if success:
                img = Image.open(output_path)
                img = img.resize((380, 380), Image.Resampling.LANCZOS)
                try:
                    ctk_img = ctk.CTkImage(light_image=img, size=(380, 380))
                    self.practice_image_label.configure(image=ctk_img, text="")
                    self.practice_image_label.image = ctk_img
                except Exception:
                    img_tk = ImageTk.PhotoImage(img)
                    self.practice_image_label.configure(image=img_tk, text="")
                    self.practice_image_label.image = img_tk
                
                self.current_practice_item = (sign, "AI Generated", "ai_custom")
                self.practice_feedback.configure(
                    text="✅ AI image generated!",
                    text_color="white", fg_color="darkgreen"
                )
            else:
                self.practice_feedback.configure(
                    text="❌ Generation failed",
                    text_color="white", fg_color="darkred"
                )
        except Exception as e:
            self.practice_feedback.configure(
                text=f"❌ Error: {str(e)}",
                text_color="white", fg_color="darkred"
            )
    
    def check_image_answer(self):
        """Check practice answer"""
        if not self.current_practice_item:
            return
        
        user_answer = self.practice_answer.get().strip().lower()
        correct_answer = self.current_practice_item[0].lower()
        
        self.image_practice_total += 1
        
        if user_answer == correct_answer:
            self.image_practice_score += 1
            text = "✅ CORRECT!"
            fg = "darkgreen"
        else:
            text = f"❌ WRONG! Answer: {self.current_practice_item[0]}"
            fg = "darkred"
        
        self.practice_feedback.configure(text=text, text_color="white", fg_color=fg)
        
        acc = (self.image_practice_score / max(self.image_practice_total, 1)) * 100
        self.practice_stats.configure(
            text=f"Score: {self.image_practice_score}/{self.image_practice_total} ({acc:.0f}%)"
        )
    
    def send_ai_message(self):
        """Send message to AI assistant"""
        question = self.ai_input.get().strip()
        if not question:
            return
        
        self.chat_display.insert("end", f"You: {question}\n")
        self.ai_input.delete(0, "end")
        self.chat_display.insert("end", "AI: Thinking...\n")
        self.chat_display.see("end")
        self.update()
        
        try:
            response = self.ai_helper.ask(question)
            try:
                self.chat_display.delete("end-2l", "end-1l")
            except Exception:
                # If deletion range is invalid, silently continue
                pass
            self.chat_display.insert("end", f"AI: {response}\n\n")
            self.chat_display.see("end")
        except Exception as e:
            try:
                self.chat_display.delete("end-2l", "end-1l")
            except Exception:
                pass
            self.chat_display.insert("end", f"AI: Error - {str(e)}\n\n")
    
    def quick_ai_ask(self, question):
        """Quick ask function for preset buttons"""
        self.ai_input.delete(0, "end")
        self.ai_input.insert(0, question)
        self.send_ai_message()
    
    def update_stats(self):
        """Update progress statistics"""
        stats = self.quiz_engine.get_stats()
        img_acc = 0
        if self.image_practice_total > 0:
            img_acc = (self.image_practice_score / self.image_practice_total) * 100
        
        self.stats_text.delete("1.0", "end")
        self.stats_text.insert("end", "📊 LEARNING STATISTICS\n\n")
        self.stats_text.insert("end", f"Quiz Performance:\n")
        self.stats_text.insert("end", f"  • Correct: {stats['score']}/{stats['total']}\n")
        self.stats_text.insert("end", f"  • Accuracy: {stats['percentage']:.1f}%\n\n")
        self.stats_text.insert("end", f"Image Practice:\n")
        self.stats_text.insert("end", f"  • Score: {self.image_practice_score}/{self.image_practice_total}\n")
        self.stats_text.insert("end", f"  • Accuracy: {img_acc:.1f}%\n\n")
        
        if stats['total'] >= 5:
            if stats['percentage'] >= 80:
                self.stats_text.insert("end", "🏆 Excellent! You're mastering ASL!\n")
            elif stats['percentage'] >= 60:
                self.stats_text.insert("end", "👍 Good progress! Keep practicing!\n")
            else:
                self.stats_text.insert("end", "💪 Keep going! Practice makes perfect!\n")
        
        if img_acc >= 80 and self.image_practice_total >= 10:
            self.stats_text.insert("end", "🌟 Image recognition expert!")
    
    def export_progress(self):
        """Export progress to file"""
        try:
            stats = self.quiz_engine.get_stats()
            img_acc = 0
            if self.image_practice_total > 0:
                img_acc = (self.image_practice_score / self.image_practice_total) * 100
            
            content = f"""ASL Learning Progress Report
============================
Quiz Score: {stats['score']}/{stats['total']} ({stats['percentage']:.1f}%)
Image Practice: {self.image_practice_score}/{self.image_practice_total} ({img_acc:.1f}%)
Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
            
            with open("asl_progress_report.txt", "w") as f:
                f.write(content)
            
            self.stats_text.insert("end", "\n\n✅ Progress exported to 'asl_progress_report.txt'")
        except Exception as e:
            self.stats_text.insert("end", f"\n\n❌ Export failed: {str(e)}")
    
    def schedule_auto_advance(self):
        """Schedule auto-advance"""
        if self.auto_advance_timer:
            self.after_cancel(self.auto_advance_timer)
        self.auto_advance_timer = self.after(3000, self.next_sign)
    
    def toggle_auto_advance(self):
        """Toggle auto-advance"""
        self.auto_advance = not self.auto_advance
        self.auto_btn.configure(
            text=f"AUTO: {'ON' if self.auto_advance else 'OFF'}",
            fg_color="green" if self.auto_advance else "gray"
        )
        
        # If turned ON, start the timer; if OFF, cancel it
        if self.auto_advance:
            self.schedule_auto_advance()
        else:
            if self.auto_advance_timer:
                self.after_cancel(self.auto_advance_timer)
                self.auto_advance_timer = None
    
    def previous_sign(self):
        """Show previous sign"""
        if hasattr(self, 'current_items') and self.current_index > 0:
            self.current_index -= 1
            self.show_lesson_sign()
    
    def next_sign(self):
        """Show next sign"""
        if hasattr(self, 'current_items') and hasattr(self, 'current_index'):
            if self.current_index < len(self.current_items) - 1:
                self.current_index += 1
                self.show_lesson_sign()

if __name__ == "__main__":
    print("🚀 LAUNCHING WITH SCROLL WHEEL NAVIGATION...")
    app = ASLApp()
    app.mainloop()