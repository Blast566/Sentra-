import os
import threading
import tkinter as tk
from tkinter import ttk, messagebox

try:
    import openai
except ImportError as exc:
    raise ImportError("OpenAI client library is required. Install it via 'pip install openai'.") from exc

class RiskDetector:
    def detect(self, text):
        text = text.lower()
        high_risk = ["kill myself", "suicide", "end my life", "die"]
        for phrase in high_risk:
            if phrase in text:
                return "high"
        return "low"


class DataStore:
    def __init__(self):
        self.session_count = 0
        self.total_intensity = 0.0

    def record_session(self, intensity):
        self.session_count += 1
        self.total_intensity += intensity

    @property
    def average_intensity(self):
        if self.session_count == 0:
            return 0.0
        return self.total_intensity / self.session_count 
class LLMEmotionalSupportGUI:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Sentra")
        self.root.geometry("720x640")
        self.root.configure(bg="#f4f7fb")

        self.risk_detector = RiskDetector()
        self.data_store = DataStore()

        self.chat_history = [
            {
                "role": "system",
                "content": (
                    "You are Sentra, a supportive, non-clinical emotional support assistant. "
                    "Listen carefully, reflect what the user says, and ask thoughtful follow-up questions. "
                    "Do not give medical advice. If the user seems in crisis, encourage them to contact "
                    "a trusted person or hotline immediately."
                ),
            }
        ]

        self.session_active = False
        self.total_intensity = 0.0
        self.intensity_count = 0
        self.tone_var = tk.StringVar(value="supportive")

        self._build_widgets()

    def _build_widgets(self) -> None:
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass

        style.configure("TButton", font=("Helvetica", 10))
        style.configure("TRadiobutton", font=("Helvetica", 10))
        style.configure("TLabel", font=("Helvetica", 10))

        header = tk.Label(
            self.root,
            text="Sentra",
            font=("Helvetica", 20, "bold"),
            bg="#f4f7fb",
            fg="#1f3b64",
        )
        header.pack(pady=(12, 4))

        subheader = tk.Label(
            self.root,
            text="A supportive space to talk",
            font=("Helvetica", 10),
            bg="#f4f7fb",
            fg="#5b6f8a",
        )
        subheader.pack(pady=(0, 10))

        top_frame = ttk.LabelFrame(self.root, text="Tone")
        top_frame.pack(fill="x", padx=14, pady=(0, 10))

        tones = [
            ("Supportive", "supportive"),
            ("Neutral", "neutral"),
            ("Motivational", "motivational"),
        ]

        for i, (label, value) in enumerate(tones):
            ttk.Radiobutton(
                top_frame,
                text=label,
                variable=self.tone_var,
                value=value,
            ).grid(row=0, column=i, padx=8, pady=6, sticky="w")

        controls = tk.Frame(self.root, bg="#f4f7fb")
        controls.pack(fill="x", padx=14, pady=(0, 8))

        self.start_button = ttk.Button(
            controls, text="Start Session", command=self.start_session
        )
        self.start_button.pack(side="left")

        self.stop_button = ttk.Button(
            controls, text="Stop Session", command=self.finish_session, state="disabled"
        )
        self.stop_button.pack(side="left", padx=(8, 0))

        self.status_var = tk.StringVar(
            value="Sessions completed: 0 | Average intensity: 0.000"
        )
        self.status_label = tk.Label(
            self.root,
            textvariable=self.status_var,
            font=("Helvetica", 9, "italic"),
            bg="#f4f7fb",
            fg="#5b6f8a",
        )
        self.status_label.pack(fill="x", padx=14, pady=(0, 8))

        chat_outer = tk.Frame(self.root, bg="#f4f7fb")
        chat_outer.pack(fill="both", expand=True, padx=14, pady=(0, 10))

        self.chat_canvas = tk.Canvas(
            chat_outer,
            bg="#eef3f9",
            highlightthickness=0,
        )
        self.chat_scrollbar = ttk.Scrollbar(
            chat_outer, orient="vertical", command=self.chat_canvas.yview
        )
        self.chat_canvas.configure(yscrollcommand=self.chat_scrollbar.set)

        self.chat_scrollbar.pack(side="right", fill="y")
        self.chat_canvas.pack(side="left", fill="both", expand=True)

        self.messages_frame = tk.Frame(self.chat_canvas, bg="#eef3f9")
        self.canvas_window = self.chat_canvas.create_window(
            (0, 0),
            window=self.messages_frame,
            anchor="nw"
        )

        self.messages_frame.bind("<Configure>", self._on_frame_configure)
        self.chat_canvas.bind("<Configure>", self._on_canvas_configure)

        self.typing_label = tk.Label(
            self.root,
            text="",
            font=("Helvetica", 9, "italic"),
            bg="#f4f7fb",
            fg="#5b6f8a",
            anchor="w",
        )
        self.typing_label.pack(fill="x", padx=18, pady=(0, 6))

        input_frame = tk.Frame(self.root, bg="#f4f7fb")
        input_frame.pack(fill="x", padx=14, pady=(0, 14))

        self.user_entry = tk.Entry(
            input_frame,
            font=("Helvetica", 11),
            relief="solid",
            bd=1,
        )
        self.user_entry.pack(side="left", fill="x", expand=True, ipady=8, padx=(0, 8))
        self.user_entry.bind("<Return>", lambda event: self.handle_user_input())

        self.send_button = ttk.Button(
            input_frame,
            text="Send",
            command=self.handle_user_input,
            state="disabled",
        )
        self.send_button.pack(side="right")

    def _on_frame_configure(self, event=None):
        self.chat_canvas.configure(scrollregion=self.chat_canvas.bbox("all"))
        self.chat_canvas.yview_moveto(1.0)

    def _on_canvas_configure(self, event):
        self.chat_canvas.itemconfig(self.canvas_window, width=event.width)

    def start_session(self) -> None:
        if not os.getenv("OPENAI_API_KEY"):
            messagebox.showerror(
                "API Key Missing",
                "Please set the OPENAI_API_KEY environment variable before starting.",
            )
            return

        self.session_active = True
        self.total_intensity = 0.0
        self.intensity_count = 0

        for widget in self.messages_frame.winfo_children():
            widget.destroy()

        self.chat_history = self.chat_history[:1]

        self.append_message(
            "Session started. I'm here to listen. What's on your mind today?",
            sender="assistant",
        )

        self.user_entry.config(state="normal")
        self.send_button.config(state="normal")
        self.start_button.config(state="disabled")
        self.stop_button.config(state="normal")
        self.user_entry.focus_set()

    def append_message(self, message: str, sender: str = "assistant") -> None:
        row = tk.Frame(self.messages_frame, bg="#eef3f9")
        row.pack(fill="x", pady=6, padx=10)

        if sender == "user":
            row.columnconfigure(0, weight=1)
            bubble = tk.Label(
                row,
                text=message,
                font=("Helvetica", 11),
                bg="#d7ebff",
                fg="#1f2d3d",
                wraplength=420,
                justify="left",
                padx=12,
                pady=8,
                relief="flat",
            )
            bubble.grid(row=0, column=1, sticky="e")
        else:
            row.columnconfigure(1, weight=1)
            bubble = tk.Label(
                row,
                text=message,
                font=("Helvetica", 11),
                bg="#ffffff",
                fg="#1f2d3d",
                wraplength=420,
                justify="left",
                padx=12,
                pady=8,
                relief="flat",
            )
            bubble.grid(row=0, column=0, sticky="w")

        self.root.update_idletasks()
        self.chat_canvas.configure(scrollregion=self.chat_canvas.bbox("all"))
        self.chat_canvas.yview_moveto(1.0)

    def show_typing(self, text="Sentra is typing..."):
        self.typing_label.config(text=text)

    def hide_typing(self):
        self.typing_label.config(text="")

    def handle_user_input(self) -> None:
        if not self.session_active:
            return

        user_text = self.user_entry.get().strip()
        if not user_text:
            return

        self.user_entry.delete(0, "end")
        self.append_message(user_text, sender="user")
        self.chat_history.append({"role": "user", "content": user_text})

        risk_level = self.risk_detector.detect(user_text)
        if risk_level == "high":
            self.append_message(
                "It sounds like you might be in crisis. Please reach out to a trusted person or call a local hotline immediately.",
                sender="assistant",
            )
            self.finish_session()
            return

        self.user_entry.config(state="disabled")
        self.send_button.config(state="disabled")
        self.show_typing()

        threading.Thread(target=self._get_ai_response, daemon=True).start()

        from Sentra import EmotionAnalyzer
        ea = EmotionAnalyzer()
        _, intensity = ea.analyze(user_text)
        self.total_intensity += intensity
        self.intensity_count += 1

    def _get_ai_response(self):
        try:
            client = openai.OpenAI()
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=self.chat_history,
                temperature=0.7,
            )
            ai_reply = response.choices[0].message.content.strip()
        except Exception as exc:
            ai_reply = "I'm sorry, I encountered an error while generating my response. Please try again later."
            print(f"OpenAI API error: {exc}")

        self.chat_history.append({"role": "assistant", "content": ai_reply})
        self.root.after(0, lambda: self._display_ai_reply(ai_reply))

    def _display_ai_reply(self, ai_reply: str):
        self.hide_typing()
        self.append_message(ai_reply, sender="assistant")

        if self.session_active:
            self.user_entry.config(state="normal")
            self.send_button.config(state="normal")
            self.user_entry.focus_set()

    def finish_session(self) -> None:
        if not self.session_active:
            return

        avg_intensity = (
            self.total_intensity / self.intensity_count if self.intensity_count > 0 else 0.0
        )

        self.data_store.record_session(avg_intensity)

        self.append_message(
            f"Session ended. Your average emotional intensity was {avg_intensity:.3f}.",
            sender="assistant",
        )
        self.append_message(
            f"Sessions completed: {self.data_store.session_count} | Overall average intensity: {self.data_store.average_intensity:.3f}",
            sender="assistant",
        )

        self.status_var.set(
            f"Sessions completed: {self.data_store.session_count} | Average intensity: {self.data_store.average_intensity:.3f}"
        )

        self.session_active = False
        self.user_entry.config(state="disabled")
        self.send_button.config(state="disabled")
        self.start_button.config(state="normal")
        self.stop_button.config(state="disabled")
        self.hide_typing()

        self.chat_history = self.chat_history[:1]
        self.total_intensity = 0.0
        self.intensity_count = 0


def run_llm_gui() -> None:
    root = tk.Tk()
    app = LLMEmotionalSupportGUI(root)
    root.mainloop()

if __name__ == "__main__":
    run_llm_gui()