import tkinter as tk
import json
import os
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from tkinter import ttk

from game import ChristmasGame, QUESTIONS, REWARDS


class ChristmasApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Vánoční kvíz")
        self.root.geometry("960x700")
        self.root.minsize(760, 600)
        self.root.configure(bg="#f8f1df")

        self.game = ChristmasGame()
        self.questions: list = []
        self.question_index = 0
        self.name = ""
        self.difficulty = "Střední"

        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("Main.TFrame", background="#f8f1df")
        style.configure("Title.TLabel", background="#f8f1df", foreground="#b42318", font=("Helvetica", 28, "bold"))
        style.configure("Heading.TLabel", background="#f8f1df", foreground="#24523a", font=("Helvetica", 18, "bold"))
        style.configure("Text.TLabel", background="#f8f1df", foreground="#333333", font=("Helvetica", 13))
        style.configure("Status.TLabel", background="#f8f1df", foreground="#24523a", font=("Helvetica", 12, "bold"))
        style.configure("Primary.TButton", font=("Helvetica", 13, "bold"), padding=12)
        style.configure("Answer.TButton", font=("Helvetica", 13), padding=10)

        self.show_name_screen()

    def clear_screen(self) -> ttk.Frame:
        for widget in self.root.winfo_children():
            widget.destroy()

        frame = ttk.Frame(self.root, style="Main.TFrame", padding=30)
        frame.pack(fill="both", expand=True)
        return frame

    def show_name_screen(self) -> None:
        frame = self.clear_screen()

        ttk.Label(
            frame,
            text="🎄 Vánoční kvízová hra 🎁",
            style="Title.TLabel",
            anchor="center",
        ).pack(pady=(50, 20))

        ttk.Label(
            frame,
            text="Jak se jmenuješ?",
            style="Heading.TLabel",
            anchor="center",
        ).pack(pady=(20, 10))

        name_entry = ttk.Entry(frame, font=("Helvetica", 16), justify="center")
        name_entry.pack(ipadx=25, ipady=8, pady=10)
        name_entry.focus_set()

        error_label = ttk.Label(frame, text="", style="Text.TLabel", foreground="#b42318")
        error_label.pack(pady=8)

        ttk.Label(
            frame,
            text="Vyber obtížnost:",
            style="Heading.TLabel",
        ).pack(pady=(6, 8))

        difficulty_var = tk.StringVar(value="Střední")
        difficulty_row = ttk.Frame(frame, style="Main.TFrame")
        difficulty_row.pack(pady=4)
        difficulty_descriptions = (
            ("Lehká", "Lehká • 15 s"),
            ("Střední", "Střední • 10 s"),
            ("Těžká", "Těžká • 5 s"),
        )
        for difficulty, label in difficulty_descriptions:
            ttk.Radiobutton(
                difficulty_row,
                text=label,
                value=difficulty,
                variable=difficulty_var,
                style="TRadiobutton",
            ).pack(side="left", padx=8)

        def start_game(event=None) -> None:
            name = name_entry.get().strip()
            if not name:
                error_label.configure(text="Prosím zadej své jméno.")
                return
            self.name = name
            self.difficulty = difficulty_var.get()
            self.game = ChristmasGame(self.difficulty)
            self.questions = self.game.start()
            self.question_index = 0
            self.show_question()

        ttk.Button(
            frame,
            text="Začít hrát",
            style="Primary.TButton",
            command=start_game,
        ).pack(pady=18)
        name_entry.bind("<Return>", start_game)

    def show_question(self) -> None:
        frame = self.clear_screen()
        question = self.questions[self.question_index]
        number = self.question_index + 1

        header = ttk.Frame(frame, style="Main.TFrame")
        header.pack(fill="x")
        ttk.Label(header, text=f"Otázka {number}/15", style="Heading.TLabel").pack(side="left")
        ttk.Label(header, text=f"🎁 Dárky: {self.game.gifts}", style="Status.TLabel").pack(side="right")

        ttk.Label(
            frame,
            text=f"Hráč: {self.name}",
            style="Status.TLabel",
        ).pack(pady=(8, 22))

        question_row = ttk.Frame(frame, style="Main.TFrame")
        question_row.pack(pady=(10, 25))
        ttk.Label(
            question_row,
            text=question.text,
            style="Heading.TLabel",
            justify="center",
            wraplength=520,
        ).pack(side="left")
        answer_buttons: list[tuple[ttk.Button, str, int]] = []
        timeout_id = [None]
        advance_id = [None]

        def answer(selected_answer: int) -> None:
            if hasattr(answer, "answered") and answer.answered:
                return
            answer.answered = True
            if timeout_id[0] is not None:
                self.root.after_cancel(timeout_id[0])
                timeout_id[0] = None
            for child in frame.winfo_children():
                if isinstance(child, ttk.Button):
                    child.configure(state="disabled")

            is_correct = self.game.answer(question, selected_answer)
            correct_answer = chr(ord("A") + question.correct_answer)

            if is_correct:
                feedback = f"Správně, {self.name}! Získáváš 1 dárek."
                color = "#24523a"
            else:
                feedback = f"Nesprávně. Správná odpověď je {correct_answer}. "
                feedback += f"Získáváš 0 dárků."
                color = "#b42318"

            for answer_button, original_text, answer_index in answer_buttons:
                symbol = "● ✓" if answer_index == question.correct_answer else "● ×"
                answer_button.configure(text=f"{original_text}    {symbol}")

            feedback_label.configure(text=feedback, foreground=color)
            gift_label.configure(text=f"🎁 Momentálně máš {self.game.gifts} dárků.")
            next_button.configure(state="normal")
            advance_id[0] = self.root.after(1000, next_question)

        answer.answered = False

        def timeout_question() -> None:
            if answer.answered:
                return
            wrong_answer = (question.correct_answer + 1) % 3
            answer(wrong_answer)

        timeout_id[0] = self.root.after(
            self.game.answer_seconds * 1000,
            timeout_question,
        )

        for answer_index, option in enumerate(question.options):
            answer_button = ttk.Button(
                frame,
                text=option,
                style="Answer.TButton",
                command=lambda selected=answer_index: answer(selected),
            )
            answer_button.pack(fill="x", pady=6)
            answer_buttons.append((answer_button, option, answer_index))

        feedback_label = ttk.Label(
            frame,
            text="",
            style="Text.TLabel",
            justify="center",
            wraplength=620,
        )
        feedback_label.pack(pady=(18, 4))

        gift_label = ttk.Label(frame, text=f"🎁 Momentálně máš {self.game.gifts} dárků.", style="Status.TLabel")
        gift_label.pack(pady=4)

        def next_question() -> None:
            self.question_index += 1
            if self.question_index < len(self.questions):
                self.show_question()
            else:
                self.show_shop()

        def skip_question() -> None:
            if not answer.answered:
                timeout_question()
            else:
                if advance_id[0] is not None:
                    self.root.after_cancel(advance_id[0])
                    advance_id[0] = None
                next_question()

        next_button = ttk.Button(
            frame,
            text="Přeskočit otázku",
            style="Primary.TButton",
            command=skip_question,
            state="normal",
        )
        next_button.pack(pady=12)

    def show_shop(self) -> None:
        frame = self.clear_screen()

        ttk.Label(
            frame,
            text="🎉 Konec otázek!",
            style="Title.TLabel",
            anchor="center",
        ).pack(pady=(5, 8))

        ttk.Label(
            frame,
            text=f"{self.name}, správně jsi odpověděl/a na {self.game.earned_gifts} z 15 otázek.",
            style="Heading.TLabel",
        ).pack(pady=4)

        gift_label = ttk.Label(
            frame,
            text=f"🎁 Dárky k utracení: {self.game.gifts}",
            style="Status.TLabel",
        )
        gift_label.pack(pady=(8, 16))

        reward_message = ttk.Label(
            frame,
            text="",
            style="Text.TLabel",
            justify="center",
        )
        reward_message.pack(pady=5)

        def buy_reward(reward) -> None:
            if self.game.buy(reward):
                reward_message.configure(
                    text=f"Vyměnil/a jsi dárky za: {reward.name}",
                    foreground="#24523a",
                )
            else:
                reward_message.configure(
                    text=f"Na odměnu „{reward.name}“ nemáš dost dárků.",
                    foreground="#b42318",
                )
            gift_label.configure(text=f"🎁 Dárky k utracení: {self.game.gifts}")
            update_reward_buttons()

        def update_reward_buttons() -> None:
            for button, reward in reward_buttons:
                button.configure(state="normal" if reward.cost <= self.game.gifts else "disabled")

        reward_buttons = []
        for reward in REWARDS:
            row = ttk.Frame(frame, style="Main.TFrame")
            row.pack(fill="x", pady=5)
            ttk.Label(
                row,
                text=reward.icon,
                style="Heading.TLabel",
            ).pack(side="left", padx=(0, 10))
            ttk.Label(
                row,
                text=f"{reward.name}",
                style="Text.TLabel",
            ).pack(side="left", expand=True)
            button = ttk.Button(
                row,
                text=f"Získat za {reward.cost} dárků",
                style="Primary.TButton",
                command=lambda selected_reward=reward: buy_reward(selected_reward),
            )
            button.pack(side="right")
            reward_buttons.append((button, reward))

        update_reward_buttons()

        ttk.Label(
            frame,
            text="Děkujeme za hraní a veselé Vánoce! 🎄",
            style="Heading.TLabel",
            justify="center",
        ).pack(pady=(14, 2))

        ttk.Button(
            frame,
            text="Dokončit výběr a zobrazit profil",
            style="Primary.TButton",
            command=self.show_profile,
        ).pack(pady=(12, 4))

        ttk.Button(
            frame,
            text="Ukončit hru",
            style="Primary.TButton",
            command=self.root.destroy,
        ).pack(pady=16)

    def show_profile(self) -> None:
        self.game.finish()
        frame = self.clear_screen()

        ttk.Label(
            frame,
            text="✦ Vánoční profil hráče ✦",
            style="Title.TLabel",
            anchor="center",
        ).pack(pady=(10, 24))

        profile = ttk.Frame(frame, style="Main.TFrame", padding=20)
        profile.pack(fill="both", expand=True)

        stats = (
            ("Jméno", self.name),
            ("Správné odpovědi", f"{self.game.earned_gifts} z 15"),
            ("Špatné odpovědi", str(self.game.wrong_answers)),
            ("Procentuální úspěšnost", f"{self.game.success_percent():.1f} %"),
            ("Celkový čas", self.game.elapsed_text()),
            ("Dárky sebrané na pozadí", str(self.game.background_gifts)),
            ("Obtížnost", self.game.difficulty),
        )
        for label, value in stats:
            row = ttk.Frame(profile, style="Main.TFrame")
            row.pack(fill="x", pady=6)
            ttk.Label(row, text=label, style="Text.TLabel").pack(side="left")
            ttk.Label(row, text=value, style="Heading.TLabel").pack(side="right")

        ttk.Separator(profile, orient="horizontal").pack(fill="x", pady=15)
        ttk.Label(profile, text="Vybrané odměny", style="Heading.TLabel").pack(pady=(0, 8))
        if self.game.selected_rewards:
            for reward in self.game.selected_rewards:
                reward_row = ttk.Frame(profile, style="Main.TFrame")
                reward_row.pack(pady=3)
                ttk.Label(reward_row, text=reward.icon, style="Heading.TLabel").pack(side="left", padx=(0, 8))
                ttk.Label(reward_row, text=reward.name, style="Text.TLabel").pack(side="left")
        else:
            ttk.Label(
                profile,
                text="Žádné odměny nebyly vybrány.",
                style="Text.TLabel",
            ).pack(pady=3)

        ttk.Label(
            frame,
            text="Děkujeme za hraní a veselé Vánoce! 🎄",
            style="Heading.TLabel",
            justify="center",
        ).pack(pady=(10, 2))

        ttk.Button(
            frame,
            text="Ukončit hru",
            style="Primary.TButton",
            command=self.root.destroy,
        ).pack(pady=18)


WEB_HTML = r"""<!DOCTYPE html>
<html lang="cs">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Vánoční kvízová hra</title>
  <style>
    :root {
      --forest: #16372a;
      --emerald: #287557;
      --mint: #e9f4ee;
      --cream: #fffaf0;
      --red: #bd3145;
      --gold: #e5b95c;
      --ink: #1d2a25;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      background:
        radial-gradient(circle at 12% 18%, rgba(255,244,194,.20), transparent 18rem),
        radial-gradient(circle at 88% 82%, rgba(190,222,255,.14), transparent 24rem),
        linear-gradient(145deg, #071d17 0%, #12372a 42%, #1d5542 68%, #742635 100%);
      color: var(--ink);
      font-family: Inter, "Segoe UI", Arial, sans-serif;
      min-height: 100vh;
      display: flex;
      justify-content: center;
      align-items: center;
      padding: 24px;
      position: relative;
      overflow: hidden;
    }
    .background-scenery {
      position: fixed;
      inset: 0;
      z-index: 1;
      pointer-events: none;
      overflow: hidden;
    }
    .moon {
      position: absolute;
      width: 118px;
      height: 118px;
      right: 7%;
      top: 8%;
      border-radius: 50%;
      background: radial-gradient(circle at 38% 34%, #fffdf2 0 7%, #f6ecc0 20%, #d8c98e 58%, rgba(216,201,142,.2) 70%);
      box-shadow: 0 0 36px rgba(255,246,195,.42);
      opacity: .88;
    }
    .cabin {
      position: absolute;
      right: 4%;
      bottom: 12%;
      width: 170px;
      height: 110px;
      border-radius: 4px 4px 10px 10px;
      background:
        linear-gradient(90deg, transparent 49%, rgba(94,48,28,.22) 49% 51%, transparent 51%) 0 0 / 28px 100%,
        linear-gradient(135deg, #7a4933, #55301f);
      box-shadow: 0 16px 30px rgba(0,0,0,.22);
      opacity: .82;
    }
    .cabin::before {
      content: "";
      position: absolute;
      left: -22px;
      top: -48px;
      width: 214px;
      height: 74px;
      clip-path: polygon(50% 0, 100% 82%, 94% 100%, 6% 100%, 0 82%);
      background: linear-gradient(150deg, #eef5f1 0 58%, #b9cbc2 59%);
      filter: drop-shadow(0 8px 8px rgba(0,0,0,.12));
    }
    .cabin::after {
      content: "";
      position: absolute;
      left: 50%;
      bottom: 0;
      width: 46px;
      height: 64px;
      transform: translateX(-50%);
      border-radius: 22px 22px 4px 4px;
      background: #3a241b;
      box-shadow:
        -58px 18px 0 -12px #e8c875,
        58px 18px 0 -12px #e8c875;
    }
    .outdoor-tree {
      position: absolute;
      left: 7%;
      bottom: 7%;
      width: 170px;
      height: 230px;
      filter: drop-shadow(0 18px 16px rgba(0,0,0,.24));
      opacity: .96;
    }
    .outdoor-tree::before {
      content: "★";
      position: absolute;
      z-index: 4;
      left: 50%;
      top: -24px;
      transform: translateX(-50%);
      color: #f6cf67;
      font-size: 38px;
      text-shadow: 0 0 18px rgba(246,207,103,.7);
    }
    .outdoor-tree .tree-level {
      position: absolute;
      left: 50%;
      width: var(--tree-width);
      height: var(--tree-height);
      transform: translateX(-50%);
      top: var(--tree-top);
      clip-path: polygon(50% 0, 100% 100%, 0 100%);
      background:
        radial-gradient(circle at 28% 45%, #c94f5b 0 5px, transparent 6px),
        radial-gradient(circle at 68% 58%, #e3c56b 0 5px, transparent 6px),
        radial-gradient(circle at 52% 78%, #82aee5 0 5px, transparent 6px),
        linear-gradient(135deg, #2f7155, #123e2c);
    }
    .outdoor-tree .tree-level:nth-child(1) { --tree-width: 82px; --tree-height: 82px; --tree-top: 8px; }
    .outdoor-tree .tree-level:nth-child(2) { --tree-width: 125px; --tree-height: 100px; --tree-top: 58px; }
    .outdoor-tree .tree-level:nth-child(3) { --tree-width: 170px; --tree-height: 112px; --tree-top: 118px; }
    .outdoor-tree::after {
      content: "";
      position: absolute;
      left: 50%;
      bottom: -12px;
      width: 48px;
      height: 38px;
      transform: translateX(-50%);
      background: #5b3824;
      border-radius: 4px;
    }
    .snow-hill {
      position: absolute;
      width: 75vw;
      height: 30vh;
      left: -14vw;
      bottom: -18vh;
      border-radius: 50%;
      background: linear-gradient(160deg, #eaf4ef, #a9c9bb);
      opacity: .42;
      transform: rotate(4deg);
    }
    .snow-hill.two {
      width: 82vw;
      left: auto;
      right: -28vw;
      bottom: -20vh;
      transform: rotate(-7deg);
      background: linear-gradient(160deg, #edf5f1, #92b9a5);
      opacity: .34;
    }
    .background-pines,
    .background-pines::before,
    .background-pines::after {
      position: absolute;
      bottom: 4%;
      left: 3%;
      width: 0;
      height: 0;
      border-left: 34px solid transparent;
      border-right: 34px solid transparent;
      border-bottom: 110px solid rgba(7,48,34,.72);
      filter: drop-shadow(13px 0 0 rgba(7,48,34,.55));
    }
    .background-pines::before,
    .background-pines::after {
      content: "";
      bottom: -105px;
      left: 86px;
      transform: scale(.78);
      opacity: .72;
    }
    .background-pines::after {
      left: -76px;
      transform: scale(.62);
    }
    .background-pines.right {
      left: auto;
      right: 11%;
      transform: scale(1.2);
      opacity: .68;
    }
    .frame-shell {
      position: relative;
      z-index: 3;
      width: min(980px, calc(100vw - 48px));
      padding: 18px;
      border-radius: 38px;
      background:
        linear-gradient(135deg, rgba(255,255,255,.98), rgba(246,237,210,.96)),
        #fffaf0;
      border: 3px solid rgba(229,185,92,.95);
      box-shadow:
        0 0 0 8px rgba(22,55,42,.88),
        0 0 0 12px rgba(229,185,92,.72),
        0 28px 90px rgba(3,19,13,.58);
    }
    .frame-shell::before,
    .frame-shell::after {
      content: "❄";
      position: absolute;
      z-index: 5;
      width: 42px;
      height: 42px;
      display: grid;
      place-items: center;
      border-radius: 50%;
      color: #fff;
      background: linear-gradient(135deg, #bd3145, #84253a);
      border: 3px solid #f2c96f;
      box-shadow: 0 8px 18px rgba(0,0,0,.28);
      font-size: 24px;
    }
    .frame-shell::before { left: -20px; top: -22px; }
    .frame-shell::after { right: -20px; bottom: -22px; }
    .card {
      width: 100%;
      max-height: calc(100vh - 116px);
      overflow-y: auto;
      background:
        linear-gradient(145deg, rgba(235,246,239,.98), rgba(255,250,232,.98)),
        #fffaf0;
      border: 7px solid rgba(255,250,240,.96);
      outline: 3px solid rgba(229,185,92,.95);
      outline-offset: -14px;
      border-radius: 28px;
      box-shadow: 0 28px 80px rgba(5,25,17,.38);
      padding: clamp(24px, 5vw, 44px);
      text-align: center;
      backdrop-filter: blur(16px);
    }
    .card::before,
    .card::after {
      content: "";
      position: absolute;
      z-index: -1;
      pointer-events: none;
      border-radius: 34px;
    }
    .card::before {
      inset: 10px;
      border: 2px dotted rgba(229,185,92,.66);
      box-shadow: inset 0 0 0 5px rgba(40,117,87,.10);
    }
    .card::after {
      display: none;
    }
    h1 {
      color: var(--red);
      margin: 0 0 12px;
      font-size: clamp(28px, 5vw, 44px);
      letter-spacing: -.04em;
    }
    h1, h2 {
      text-shadow: 0 1px 0 rgba(255,255,255,.8);
    }
    h2 { color: var(--forest); margin: 10px 0; }
    input {
      width: min(420px, 100%);
      padding: 15px 18px;
      font-size: 17px;
      text-align: center;
      border: 2px solid #cbd9d1;
      border-radius: 14px;
      background: white;
      outline: none;
    }
    input:focus { border-color: var(--emerald); box-shadow: 0 0 0 4px rgba(40,117,87,.12); }
    button {
      width: 100%;
      margin: 8px 0;
      padding: 14px 18px;
      border: 0;
      border-radius: 14px;
      background: linear-gradient(135deg, var(--emerald), var(--forest));
      color: white;
      font-size: 15px;
      font-weight: 750;
      cursor: pointer;
      border: 1px solid rgba(255,255,255,.16);
      box-shadow: 0 8px 18px rgba(22,55,42,.10);
      transition: transform .15s ease, box-shadow .15s ease, opacity .15s ease, filter .15s ease;
    }
    button:hover:not(:disabled) {
      transform: translateY(-2px);
      box-shadow: 0 14px 28px rgba(22,55,42,.24);
      filter: saturate(1.08);
    }
    button:disabled { background: #b9c2bd; cursor: not-allowed; opacity: .75; }
    .answer {
      position: relative;
      background: rgba(255,255,255,.88);
      color: var(--forest);
      border: 2px solid #bdd1c5;
      padding-right: 58px;
      backdrop-filter: blur(8px);
    }
    .answer-marker.answer-position {
      position: absolute;
      right: 14px;
      top: 50%;
      transform: translateY(-50%);
      margin: 0;
    }
    .answer:hover { background: var(--mint); }
    .status { color: var(--emerald); font-weight: 800; }
    .error { color: var(--red); font-weight: 800; }
    .hidden { display: none; }
    .difficulty-options {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 10px;
      margin: 8px 0 18px;
    }
    .difficulty-btn {
      background: rgba(255,255,255,.82);
      color: var(--forest);
      border: 2px solid #bdd1c5;
      margin: 0;
    }
    .difficulty-btn.selected {
      background: linear-gradient(135deg, var(--emerald), var(--forest));
      color: white;
      border-color: var(--emerald);
      box-shadow: 0 10px 22px rgba(22,55,42,.18);
    }
    .screen-reveal {
      animation: screenReveal .85s cubic-bezier(.18,.78,.24,1) both;
    }
    .screen-reveal > * {
      opacity: 0;
      transform: translateY(14px);
      animation: revealItem .58s cubic-bezier(.18,.78,.24,1) forwards;
    }
    .screen-reveal > *:nth-child(1) { animation-delay: .06s; }
    .screen-reveal > *:nth-child(2) { animation-delay: .16s; }
    .screen-reveal > *:nth-child(3) { animation-delay: .26s; }
    .screen-reveal > *:nth-child(4) { animation-delay: .36s; }
    .screen-reveal > *:nth-child(5) { animation-delay: .46s; }
    .screen-reveal > *:nth-child(n+6) { animation-delay: .56s; }
    @keyframes screenReveal {
      from {
        opacity: 0;
        transform: scale(.985) translateY(12px);
        filter: blur(5px);
      }
      to {
        opacity: 1;
        transform: scale(1) translateY(0);
        filter: blur(0);
      }
    }
    @keyframes revealItem {
      to {
        opacity: 1;
        transform: translateY(0);
      }
    }
    .thank-you {
      margin: 18px 0 4px;
      color: var(--forest);
      font-size: 15px;
      font-weight: 800;
    }
    .decor-layer {
      position: fixed;
      inset: 0;
      z-index: 0;
      pointer-events: none;
      overflow: hidden;
    }
    .snow-particle {
      position: absolute;
      z-index: 1;
      top: -20px;
      width: var(--snow-size);
      height: var(--snow-size);
      border-radius: 50%;
      background: rgba(255,255,255,.92);
      box-shadow: 0 0 5px rgba(255,255,255,.72);
      pointer-events: none;
      animation: naturalSnowFall var(--snow-duration) linear var(--snow-delay) infinite;
    }
    .card { position: relative; z-index: 2; }
    .decoration {
      position: absolute;
      user-select: none;
      pointer-events: none;
      filter: drop-shadow(0 8px 8px rgba(0,0,0,.15));
      animation: floatDecoration var(--duration, 12s) ease-in-out infinite alternate;
    }
    .ornament {
      width: var(--size, 42px);
      height: var(--size, 42px);
      border-radius: 50%;
      background: var(--ornament, #d94a5c);
      border: 3px solid rgba(255,255,255,.65);
      box-shadow: inset -8px -8px 14px rgba(0,0,0,.12), inset 8px 8px 10px rgba(255,255,255,.25);
    }
    .ornament::before {
      content: "";
      position: absolute;
      left: 50%;
      top: -10px;
      width: 10px;
      height: 10px;
      transform: translateX(-50%);
      border-radius: 3px;
      background: #e5b95c;
    }
    .gingerbread {
      font-size: var(--size, 44px);
      line-height: 1;
      transform-origin: center;
    }
    .snowflake,
    .candy,
    .pine,
    .bell,
    .star {
      font-size: var(--size, 38px);
      line-height: 1;
      text-shadow: 0 5px 10px rgba(0,0,0,.18);
    }
    .candy { filter: drop-shadow(0 7px 7px rgba(0,0,0,.17)); }
    .pine { filter: saturate(.9) drop-shadow(0 8px 8px rgba(0,0,0,.18)); }
    .bell { filter: sepia(.15) drop-shadow(0 8px 8px rgba(0,0,0,.17)); }
    .flying-gift {
      position: absolute;
      z-index: 3;
      border: 0;
      padding: 0;
      margin: 0;
      width: 48px;
      height: 48px;
      border-radius: 50%;
      background: transparent;
      font-size: 38px;
      line-height: 48px;
      pointer-events: auto;
      cursor: pointer;
      filter: drop-shadow(0 8px 12px rgba(0,0,0,.28));
      animation: giftFloat var(--duration, 7s) ease-in-out infinite alternate;
    }
    .flying-gift:hover {
      transform: scale(1.18) rotate(5deg);
      box-shadow: none;
    }
    .collected {
      animation: collectGift .35s ease-out forwards;
      pointer-events: none;
    }
    @keyframes floatDecoration {
      from { transform: translate3d(-10px, -13px, 0) rotate(calc(var(--rotation, 0deg) - 8deg)); }
      to { transform: translate3d(14px, 16px, 0) rotate(calc(var(--rotation, 0deg) + 10deg)); }
    }
    @keyframes giftFloat {
      from { margin-left: -14px; margin-top: -10px; transform: rotate(-7deg); }
      to { margin-left: 14px; margin-top: 12px; transform: rotate(8deg); }
    }
    @keyframes collectGift {
      to { transform: scale(.15) translateY(-50px); opacity: 0; }
    }
    .plus-one {
      position: absolute;
      z-index: 10;
      color: #fff;
      font-size: 28px;
      font-weight: 900;
      text-shadow:
        0 2px 0 #16372a,
        0 4px 12px rgba(22,55,42,.55);
      pointer-events: none;
      animation: plusOneFloat 1s ease-out forwards;
    }
    @keyframes plusOneFloat {
      0% { opacity: 0; transform: translate(-50%, 8px) scale(.65); }
      20% { opacity: 1; transform: translate(-50%, -4px) scale(1.12); }
      100% { opacity: 0; transform: translate(-50%, -58px) scale(.9); }
    }
    .answer-marker {
      display: inline-grid;
      place-items: center;
      width: 30px;
      height: 30px;
      margin-left: 10px;
      border-radius: 50%;
      color: #fff;
      font-size: 18px;
      font-weight: 900;
      vertical-align: middle;
      box-shadow: 0 4px 10px rgba(22,55,42,.15);
    }
    .answer-marker.correct {
      background: #27a05b;
      border: 2px solid #b9edca;
    }
    .answer-marker.wrong {
      background: #bd3145;
      border: 2px solid #ffd0d7;
    }
    @keyframes naturalSnowFall {
      0% {
        transform: translate3d(0, -10vh, 0);
        opacity: 0;
      }
      8% { opacity: .9; }
      100% {
        transform: translate3d(var(--snow-drift), 110vh, 0);
        opacity: .65;
      }
    }
    .top-status {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 10px;
      margin-bottom: 18px;
    }
    .status-chip {
      padding: 10px;
      border-radius: 12px;
      background: rgba(233,244,238,.92);
      color: var(--forest);
      font-weight: 800;
      border: 1px solid rgba(40,117,87,.10);
    }
    .status-chip.timer {
      color: #84253a;
      background: #fff0f1;
      font-variant-numeric: tabular-nums;
    }
    .shop-row {
      display: flex;
      gap: 12px;
      align-items: center;
      justify-content: space-between;
      margin: 10px 0;
      padding: 12px 14px;
      border: 1px solid rgba(40,117,87,.12);
      border-radius: 16px;
      background: rgba(255,255,255,.82);
      backdrop-filter: blur(8px);
    }
    .shop-row span { text-align: left; font-weight: 700; }
    .shop-icon {
      display: grid;
      place-items: center;
      width: 58px;
      height: 58px;
      flex: 0 0 58px;
      border-radius: 16px;
      background: linear-gradient(145deg, #fff8dc, #edf6ef);
      border: 1px solid rgba(229,185,92,.45);
      font-size: 34px;
      filter: drop-shadow(0 6px 8px rgba(22,55,42,.12));
      animation: rewardBounce 2.8s ease-in-out infinite;
    }
    .shop-name { flex: 1; }
    @keyframes rewardBounce {
      0%, 100% { transform: translateY(0) rotate(-2deg); }
      50% { transform: translateY(-5px) rotate(3deg); }
    }
    .profile-reward {
      display: inline-flex;
      align-items: center;
      gap: 9px;
      border-radius: 999px;
      background: #fff3ca;
      border: 1px solid #e9cb7e;
      color: #725319;
      padding: 7px 13px 7px 8px;
      font-weight: 800;
      animation: rewardEntrance .55s cubic-bezier(.18,.78,.24,1) both;
    }
    .profile-reward-icon {
      display: grid;
      place-items: center;
      width: 38px;
      height: 38px;
      border-radius: 50%;
      background: white;
      font-size: 23px;
    }
    @keyframes rewardEntrance {
      from { opacity: 0; transform: translateY(10px) scale(.8); }
      to { opacity: 1; transform: translateY(0) scale(1); }
    }
    .shop-row button { width: auto; min-width: 150px; margin: 0; }
    .profile-grid {
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 12px;
      margin: 20px 0;
    }
    .profile-card {
      padding: 18px 12px;
      border-radius: 16px;
      background: linear-gradient(145deg, rgba(233,244,238,.98), rgba(250,247,224,.96));
      border: 1px solid rgba(40,117,87,.16);
      box-shadow: 0 8px 20px rgba(22,55,42,.07);
    }
    .profile-card strong {
      display: block;
      margin-top: 6px;
      color: var(--forest);
      font-size: 22px;
    }
    .reward-list {
      display: flex;
      flex-wrap: wrap;
      justify-content: center;
      gap: 8px;
    }
    .reward-pill {
      border-radius: 999px;
      background: #fff3ca;
      border: 1px solid #e9cb7e;
      color: #725319;
      padding: 9px 13px;
      font-weight: 800;
    }
    .success-meter {
      width: min(520px, 100%);
      margin: 18px auto 22px;
    }
    .success-meter-top {
      display: flex;
      align-items: baseline;
      justify-content: space-between;
      margin-bottom: 8px;
      color: var(--forest);
      font-weight: 800;
    }
    .success-meter-top strong {
      font-size: 26px;
      font-variant-numeric: tabular-nums;
    }
    .success-track {
      position: relative;
      height: 30px;
      overflow: hidden;
      border-radius: 999px;
      background: rgba(220,232,225,.95);
      border: 1px solid rgba(22,55,42,.10);
      box-shadow: inset 0 3px 8px rgba(22,55,42,.08);
    }
    .success-track::before {
      content: "";
      position: absolute;
      inset: 0;
      z-index: 2;
      background:
        linear-gradient(90deg, transparent calc(25% - 1px), rgba(22,55,42,.28) calc(25% - 1px), rgba(22,55,42,.28) 25%, transparent 25%, transparent calc(50% - 1px), rgba(22,55,42,.28) calc(50% - 1px), rgba(22,55,42,.28) 50%, transparent 50%, transparent calc(75% - 1px), rgba(22,55,42,.28) calc(75% - 1px), rgba(22,55,42,.28) 75%, transparent 75%);
      pointer-events: none;
    }
    .success-fill {
      position: absolute;
      inset: 0 auto 0 0;
      width: 0%;
      border-radius: 999px;
      background: linear-gradient(90deg, #bd3145, #d89b45 48%, #27a05b);
      background-size: 300% 100%;
      box-shadow: 0 5px 16px rgba(39,160,91,.20);
      transition:
        width 1.8s cubic-bezier(.22,.75,.22,1),
        background-position 1.8s ease,
        filter .35s ease;
    }
    .success-marks {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      margin-top: 7px;
      color: #62736b;
      font-size: 12px;
      font-weight: 800;
    }
    .success-marks span:nth-child(1) { text-align: left; padding-left: 22%; }
    .success-marks span:nth-child(2) { text-align: center; }
    .success-marks span:nth-child(3) { text-align: right; padding-right: 22%; }
    @media (max-width: 620px) {
      body { padding: 12px; }
      .frame-shell {
        width: calc(100vw - 24px);
        padding: 11px;
        border-radius: 26px;
      }
      .card { max-height: calc(100vh - 24px); border-radius: 20px; }
      .top-status, .profile-grid { grid-template-columns: 1fr 1fr; }
      .shop-row { align-items: stretch; flex-direction: column; }
      .shop-row button { width: 100%; }
    }
  </style>
</head>
<body>
  <div class="decor-layer" id="decor-layer" aria-hidden="true"></div>
  <div class="background-scenery" aria-hidden="true">
    <div class="moon"></div>
    <div class="cabin"></div>
    <div class="outdoor-tree">
      <div class="tree-level"></div>
      <div class="tree-level"></div>
      <div class="tree-level"></div>
    </div>
    <div class="snow-hill"></div>
    <div class="snow-hill two"></div>
    <div class="background-pines"></div>
    <div class="background-pines right"></div>
  </div>
  <div class="frame-shell">
  <main class="card">
    <section id="name-screen">
      <h1>🎄 Vánoční kvízová hra 🎁</h1>
      <h2>Jak se jmenuješ?</h2>
      <input id="name" type="text" autocomplete="name" placeholder="Tvé jméno">
      <p id="name-error" class="error"></p>
      <h2>Vyber obtížnost</h2>
      <div class="difficulty-options" id="difficulty-options">
        <button class="difficulty-btn" data-difficulty="Lehká">Lehká<br><strong>15 s</strong></button>
        <button class="difficulty-btn selected" data-difficulty="Střední">Střední<br><strong>10 s</strong></button>
        <button class="difficulty-btn" data-difficulty="Těžká">Těžká<br><strong>5 s</strong></button>
      </div>
      <button id="start">Začít hrať</button>
    </section>

    <section id="game-screen" class="hidden">
      <div class="top-status">
        <div class="status-chip" id="question-number"></div>
        <div class="status-chip" id="player"></div>
        <div class="status-chip" id="gifts"></div>
        <div class="status-chip timer" id="question-timer">10 s</div>
      </div>
      <h2 id="question-text"></h2>
      <div id="answers"></div>
      <p id="feedback"></p>
      <button id="next" disabled>Přeskočit otázku</button>
    </section>

    <section id="shop-screen" class="hidden">
      <h1>🎉 Konec otázek!</h1>
      <h2 id="result"></h2>
      <p class="status" id="shop-gifts"></p>
      <div id="shop"></div>
      <p id="shop-message"></p>
      <p class="thank-you">Děkujeme za hraní a veselé Vánoce! 🎄</p>
      <button id="finish">Dokončit výběr a zobrazit profil</button>
    </section>

    <section id="profile-screen" class="hidden">
      <h1>✦ Vánoční profil hráče ✦</h1>
      <h2 id="profile-name"></h2>
      <div class="success-meter">
        <div class="success-meter-top">
          <span>Procentuální úspěšnost</span>
          <strong id="profile-percent">0 %</strong>
        </div>
        <div class="success-track" id="success-track">
          <div class="success-fill" id="success-fill"></div>
        </div>
        <div class="success-marks" aria-hidden="true">
          <span>25 %</span>
          <span>50 %</span>
          <span>75 %</span>
        </div>
      </div>
      <div class="profile-grid">
        <div class="profile-card">Správné odpovědi<strong id="profile-correct"></strong></div>
        <div class="profile-card">Špatné odpovědi<strong id="profile-wrong"></strong></div>
        <div class="profile-card">Úspěšnost<strong id="profile-success"></strong></div>
        <div class="profile-card">Zbývající dárky<strong id="profile-gifts"></strong></div>
        <div class="profile-card">Celkový čas<strong id="profile-time"></strong></div>
        <div class="profile-card">Dárky sebrané na pozadí<strong id="profile-background-gifts"></strong></div>
        <div class="profile-card">Obtížnost<strong id="profile-difficulty"></strong></div>
      </div>
      <h2>Vybrané odměny</h2>
      <div class="reward-list" id="profile-rewards"></div>
      <p class="thank-you">Děkujeme za hraní a veselé Vánoce! 🎄</p>
      <button onclick="location.reload()">Hrát znovu</button>
    </section>
  </main>
  </div>
  <script>
    const nameScreen = document.getElementById("name-screen");
    const gameScreen = document.getElementById("game-screen");
    const shopScreen = document.getElementById("shop-screen");
    const profileScreen = document.getElementById("profile-screen");
    const nameInput = document.getElementById("name");
    const decorLayer = document.getElementById("decor-layer");
    let selectedDifficulty = "Střední";
    let giftSpawnInterval = null;
    let giftsEnabled = true;
    let questionTimerInterval = null;
    let questionAutoAdvanceTimeout = null;
    let questionAnswered = false;

    function spawnSnow() {
      for (let i = 0; i < 90; i++) {
        const flake = document.createElement("span");
        flake.className = "snow-particle";
        flake.style.left = `${Math.random() * 100}%`;
        flake.style.setProperty("--snow-size", `${2 + Math.random() * 5}px`);
        flake.style.setProperty("--snow-duration", `${7 + Math.random() * 11}s`);
        flake.style.setProperty("--snow-delay", `${-Math.random() * 18}s`);
        flake.style.setProperty("--snow-drift", `${-70 + Math.random() * 140}px`);
        decorLayer.appendChild(flake);
      }
    }

    const decorationItems = [
      ["ornament", "12%", "18%", "#bd3145", "48px", "9s", "-18deg"],
      ["gingerbread", "83%", "14%", null, "52px", "11s", "14deg"],
      ["ornament", "88%", "72%", "#e5b95c", "38px", "8s", "32deg"],
      ["gingerbread", "8%", "78%", null, "46px", "13s", "-24deg"],
      ["ornament", "91%", "38%", "#287557", "56px", "10s", "10deg"],
      ["ornament", "5%", "48%", "#4a78c2", "34px", "12s", "-42deg"],
      ["gingerbread", "75%", "88%", null, "42px", "9s", "20deg"],
      ["pine", "20%", "8%", null, "44px", "13s", "-12deg"],
      ["bell", "68%", "7%", null, "39px", "9s", "16deg"],
      ["star", "96%", "24%", null, "34px", "11s", "-8deg"],
      ["snowflake", "3%", "27%", null, "36px", "15s", "24deg"],
      ["candy", "16%", "91%", null, "40px", "10s", "-31deg"],
      ["ornament", "27%", "86%", "#e7d3a2", "42px", "14s", "44deg"],
      ["bell", "94%", "55%", null, "46px", "12s", "-15deg"],
      ["star", "72%", "93%", null, "35px", "8s", "28deg"],
      ["snowflake", "8%", "12%", null, "31px", "16s", "-20deg"],
      ["candy", "86%", "90%", null, "38px", "11s", "38deg"],
      ["pine", "58%", "4%", null, "42px", "10s", "8deg"],
      ["ornament", "42%", "94%", "#8e3040", "36px", "12s", "-35deg"],
      ["gingerbread", "31%", "5%", null, "36px", "14s", "36deg"],
      ["snowflake", "2%", "68%", null, "44px", "12s", "-28deg"],
      ["candy", "97%", "8%", null, "34px", "15s", "15deg"],
      ["star", "20%", "67%", null, "31px", "10s", "-40deg"],
      ["bell", "62%", "91%", null, "43px", "13s", "22deg"],
      ["pine", "78%", "61%", null, "35px", "11s", "-22deg"],
      ["ornament", "48%", "3%", "#d94a5c", "32px", "9s", "18deg"],
      ["snowflake", "93%", "82%", null, "41px", "14s", "50deg"],
      ["gingerbread", "53%", "96%", null, "38px", "12s", "-16deg"]
    ];

    function spawnDecorations() {
      const symbols = {
        gingerbread: "🍪",
        pine: "🎄",
        bell: "🔔",
        star: "⭐",
        snowflake: "❄️",
        candy: "🍭"
      };
      decorationItems.forEach(([kind, left, top, color, size, duration, rotation]) => {
        const element = document.createElement("span");
        element.className = kind === "ornament"
          ? "decoration ornament"
          : `decoration ${kind}`;
        element.textContent = kind === "ornament" ? "" : symbols[kind];
        element.style.left = left;
        element.style.top = top;
        element.style.setProperty("--size", size);
        element.style.setProperty("--duration", duration);
        element.style.setProperty("--rotation", rotation);
        if (color) element.style.setProperty("--ornament", color);
        decorLayer.appendChild(element);
      });
    }

    function spawnGift() {
      if (!giftsEnabled) return;
      if (document.querySelectorAll(".flying-gift").length >= 3) return;
      const gift = document.createElement("button");
      gift.type = "button";
      gift.className = "flying-gift";
      gift.textContent = "🎁";
      gift.setAttribute("aria-label", "Sebrat dárek");
      gift.style.left = `${8 + Math.random() * 84}%`;
      gift.style.top = `${10 + Math.random() * 76}%`;
      gift.style.setProperty("--duration", `${5 + Math.random() * 5}s`);
      gift.onclick = collectGift;
      decorLayer.appendChild(gift);
      window.setTimeout(() => {
        if (gift.isConnected) gift.remove();
      }, 18000);
    }

    async function collectGift(event) {
      const gift = event.currentTarget;
      gift.classList.add("collected");
      gift.disabled = true;
      const plusOne = document.createElement("span");
      plusOne.className = "plus-one";
      plusOne.textContent = "+1";
      plusOne.style.left = gift.style.left;
      plusOne.style.top = gift.style.top;
      decorLayer.appendChild(plusOne);
      window.setTimeout(() => plusOne.remove(), 1000);
      const state = await post("/api/collect-gift");
      window.setTimeout(() => gift.remove(), 350);
      document.getElementById("gifts").textContent = `🎁 Dárky: ${state.gifts}`;
      document.getElementById("shop-gifts").textContent =
        `🎁 Dárky k utracení: ${state.gifts}`;
      if (!shopScreen.classList.contains("hidden")) renderShop(state);
    }

    spawnSnow();
    spawnDecorations();

    async function post(url, body = {}) {
      const response = await fetch(url, {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(body)
      });
      return response.json();
    }

    async function start() {
      const name = nameInput.value.trim();
      if (!name) {
        document.getElementById("name-error").textContent = "Prosím zadej své jméno.";
        return;
      }
      const state = await post("/api/start", {name, difficulty: selectedDifficulty});
      const baseGiftInterval = 8500;
      const giftInterval = baseGiftInterval / state.gift_multiplier;
      if (giftSpawnInterval !== null) window.clearInterval(giftSpawnInterval);
      giftSpawnInterval = window.setInterval(spawnGift, giftInterval);
      window.setTimeout(spawnGift, giftInterval * 0.19);
      nameScreen.classList.add("hidden");
      gameScreen.classList.remove("hidden");
      renderQuestion(state);
    }

    function renderQuestion(state) {
      if (questionTimerInterval !== null) window.clearInterval(questionTimerInterval);
      if (questionAutoAdvanceTimeout !== null) window.clearTimeout(questionAutoAdvanceTimeout);
      questionAnswered = false;
      let secondsLeft = state.answer_seconds;
      const timer = document.getElementById("question-timer");
      timer.textContent = `${state.answer_seconds} s`;

      questionTimerInterval = window.setInterval(() => {
        secondsLeft -= 1;
        timer.textContent = `${secondsLeft} s`;
        if (secondsLeft <= 5) timer.style.color = "#bd3145";
        else timer.style.color = "#84253a";

        if (secondsLeft <= 0 && !questionAnswered) {
          window.clearInterval(questionTimerInterval);
          questionTimerInterval = null;
          timeOutQuestion();
        }
      }, 1000);

      document.getElementById("question-number").textContent =
        `Otázka ${state.question_index + 1}/15`;
      document.getElementById("player").textContent = `Hráč: ${state.name}`;
      document.getElementById("gifts").textContent = `🎁 Dárky: ${state.gifts}`;
      document.getElementById("question-text").textContent = state.question.text;
      document.getElementById("feedback").textContent = "";
      document.getElementById("next").disabled = false;

      const answers = document.getElementById("answers");
      answers.replaceChildren();
      state.question.options.forEach((option, index) => {
        const button = document.createElement("button");
        button.className = "answer";
        button.textContent = option;
        button.onclick = () => answer(index);
        answers.appendChild(button);
      });
    }

    async function answer(index) {
      if (questionAnswered) return;
      questionAnswered = true;
      if (questionTimerInterval !== null) {
        window.clearInterval(questionTimerInterval);
        questionTimerInterval = null;
      }
      const state = await post("/api/answer", {index});
      const feedback = document.getElementById("feedback");
      feedback.textContent = state.feedback;
      feedback.className = state.correct ? "status" : "error";
      document.getElementById("gifts").textContent = `🎁 Dárky: ${state.gifts}`;
      document.querySelectorAll(".answer").forEach(button => button.disabled = true);
      document.getElementById("next").disabled = false;

      document.querySelectorAll(".answer").forEach((button, buttonIndex) => {
        const isCorrectAnswer = buttonIndex === state.correct_index;
        const marker = document.createElement("span");
        marker.className =
          `answer-marker answer-position ${isCorrectAnswer ? "correct" : "wrong"}`;
        marker.textContent = isCorrectAnswer ? "✓" : "×";
        marker.setAttribute(
          "aria-label",
          isCorrectAnswer ? "Správná odpověď" : "Špatná odpověď"
        );
        button.appendChild(marker);
      });

      questionAutoAdvanceTimeout = window.setTimeout(nextQuestion, 1000);
    }

    async function timeOutQuestion() {
      if (questionAnswered) return;
      questionAnswered = true;
      const state = await post("/api/timeout");
      const feedback = document.getElementById("feedback");
      feedback.textContent = state.feedback;
      feedback.className = "error";
      document.getElementById("question-timer").textContent = "Čas vypršel";

      document.querySelectorAll(".answer").forEach((button, buttonIndex) => {
        button.disabled = true;
        const isCorrectAnswer = buttonIndex === state.correct_index;
        const marker = document.createElement("span");
        marker.className =
          `answer-marker answer-position ${isCorrectAnswer ? "correct" : "wrong"}`;
        marker.textContent = isCorrectAnswer ? "✓" : "×";
        button.appendChild(marker);
      });

      questionAutoAdvanceTimeout = window.setTimeout(nextQuestion, 1000);
    }

    async function nextQuestion() {
      if (questionTimerInterval !== null) {
        window.clearInterval(questionTimerInterval);
        questionTimerInterval = null;
      }
      if (questionAutoAdvanceTimeout !== null) {
        window.clearTimeout(questionAutoAdvanceTimeout);
        questionAutoAdvanceTimeout = null;
      }
      const state = await post("/api/next");
      if (state.done) {
        giftsEnabled = false;
        if (giftSpawnInterval !== null) {
          window.clearInterval(giftSpawnInterval);
          giftSpawnInterval = null;
        }
        document.querySelectorAll(".flying-gift").forEach(gift => gift.remove());
        gameScreen.classList.add("hidden");
        shopScreen.classList.remove("hidden");
        renderShop(state);
        revealScreen(shopScreen);
      } else {
        renderQuestion(state);
      }
    }

    function skipQuestion() {
      if (!questionAnswered) {
        timeOutQuestion();
      } else {
        nextQuestion();
      }
    }

    function renderShop(state) {
      document.getElementById("result").textContent =
        `${state.name}, správně jsi odpověděl/a na ${state.earned_gifts} z 15 otázek.`;
      document.getElementById("shop-gifts").textContent =
        `🎁 Dárky k utracení: ${state.gifts}`;
      const shop = document.getElementById("shop");
      shop.replaceChildren();
      state.rewards.forEach((reward, index) => {
        const row = document.createElement("div");
        row.className = "shop-row";
        const icon = document.createElement("span");
        icon.className = "shop-icon";
        icon.textContent = reward.icon;
        const label = document.createElement("span");
        label.className = "shop-name";
        label.textContent = `${reward.name} – ${reward.cost} dárků`;
        const button = document.createElement("button");
        button.textContent = "Získat";
        button.disabled = reward.cost > state.gifts;
        button.onclick = () => buy(index);
        row.append(icon, label, button);
        shop.appendChild(row);
      });
    }

    async function buy(index) {
      const state = await post("/api/buy", {index});
      document.getElementById("shop-gifts").textContent =
        `🎁 Dárky k utracení: ${state.gifts}`;
      const message = document.getElementById("shop-message");
      message.textContent = state.message;
      message.className = state.success ? "status" : "error";
      renderShop(state);
    }

    function revealScreen(screen) {
      screen.classList.remove("screen-reveal");
      void screen.offsetWidth;
      screen.classList.add("screen-reveal");
    }

    function successColor(percent) {
      if (percent < 25) return "#bd3145";
      if (percent < 50) return "#d28745";
      if (percent < 75) return "#d4a947";
      return "#27a05b";
    }

    function animateSuccessMeter(targetPercent) {
      const fill = document.getElementById("success-fill");
      const percentLabel = document.getElementById("profile-percent");
      const checkpoints = [25, 50, 75];
      let current = 0;
      let frameId = null;

      if (frameId !== null) window.cancelAnimationFrame(frameId);
      fill.style.width = "0%";
      fill.style.backgroundPosition = "100% 50%";
      percentLabel.textContent = "0 %";

      function step() {
        const remaining = targetPercent - current;
        if (remaining <= 0.1) {
          current = targetPercent;
        } else {
          current += Math.max(0.1, remaining / 12);
        }

        const rounded = Math.round(current);
        fill.style.width = `${current}%`;
        fill.style.filter = `hue-rotate(${(rounded - 50) * 0.35}deg) saturate(1.08)`;
        fill.style.backgroundPosition = `${100 - current}% 50%`;
        percentLabel.textContent = `${rounded} %`;
        percentLabel.style.color = successColor(current);

        checkpoints.forEach(mark => {
          if (rounded >= mark) {
            percentLabel.dataset[`passed${mark}`] = "true";
          }
        });

        if (current < targetPercent) {
          frameId = window.requestAnimationFrame(step);
        } else {
          fill.style.filter = "saturate(1.12)";
        }
      }

      window.requestAnimationFrame(() => {
        fill.style.width = `${targetPercent}%`;
        frameId = window.requestAnimationFrame(step);
      });
    }

    async function finishProfile() {
      const state = await post("/api/profile");
      shopScreen.classList.add("hidden");
      profileScreen.classList.remove("hidden");
      revealScreen(profileScreen);
      document.getElementById("profile-name").textContent = state.name;
      document.getElementById("profile-correct").textContent =
        `${state.correct_answers} z 15`;
      document.getElementById("profile-wrong").textContent = state.wrong_answers;
      document.getElementById("profile-success").textContent =
        `${state.success_percent.toFixed(1)} %`;
      document.getElementById("profile-gifts").textContent = state.gifts;
      document.getElementById("profile-time").textContent = state.elapsed_text;
      document.getElementById("profile-background-gifts").textContent =
        state.background_gifts;
      document.getElementById("profile-difficulty").textContent = state.difficulty;
      animateSuccessMeter(state.success_percent);

      const rewardList = document.getElementById("profile-rewards");
      rewardList.replaceChildren();
      if (state.rewards.length === 0) {
        const empty = document.createElement("span");
        empty.className = "reward-pill";
        empty.textContent = "Žádné odměny nebyly vybrány";
        rewardList.appendChild(empty);
      } else {
        state.rewards.forEach(reward => {
          const pill = document.createElement("span");
          pill.className = "profile-reward";
          const icon = document.createElement("span");
          icon.className = "profile-reward-icon";
          icon.textContent = reward.icon;
          const name = document.createElement("span");
          name.textContent = reward.name;
          pill.append(icon, name);
          rewardList.appendChild(pill);
        });
      }
    }

    document.getElementById("start").onclick = start;
    document.querySelectorAll(".difficulty-btn").forEach(button => {
      button.onclick = () => {
        selectedDifficulty = button.dataset.difficulty;
        document.querySelectorAll(".difficulty-btn").forEach(item => {
          item.classList.toggle("selected", item === button);
        });
      };
    });
    nameInput.addEventListener("keydown", event => {
      if (event.key === "Enter") start();
    });
    document.getElementById("next").onclick = skipQuestion;
    document.getElementById("finish").onclick = finishProfile;
  </script>
</body>
</html>
"""


web_game = ChristmasGame()
web_name = ""
web_questions = []
web_question_index = 0
web_feedback = ""


class GameHandler(BaseHTTPRequestHandler):
    def send_json(self, data: dict, status: int = 200) -> None:
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        if self.path != "/":
            self.send_error(404)
            return
        body = WEB_HTML.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self) -> None:
        global web_game, web_name, web_questions, web_question_index

        length = int(self.headers.get("Content-Length", "0"))
        try:
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
        except json.JSONDecodeError:
            self.send_json({"error": "Neplatný JSON"}, 400)
            return

        if self.path == "/api/start":
            web_name = str(payload.get("name", "")).strip()
            if not web_name:
                self.send_json({"error": "Chybí jméno"}, 400)
                return
            difficulty = str(payload.get("difficulty", "Střední"))
            web_game = ChristmasGame(difficulty)
            web_questions = web_game.start()
            web_question_index = 0
            question = web_questions[0]
            self.send_json({
                "name": web_name,
                "gifts": web_game.gifts,
                "difficulty": web_game.difficulty,
                "answer_seconds": web_game.answer_seconds,
                "gift_multiplier": web_game.gift_multiplier,
                "question_index": web_question_index,
                "question": {"text": question.text, "options": question.options},
            })
            return

        if self.path == "/api/answer":
            question = web_questions[web_question_index]
            index = int(payload.get("index", -1))
            correct = web_game.answer(question, index)
            correct_answer = chr(ord("A") + question.correct_answer)
            feedback = (
                f"Správně, {web_name}! Získáváš 1 dárek."
                if correct
                else f"Nesprávně. Správná odpověď je {correct_answer}. Získáváš 0 dárků."
            )
            self.send_json({
                "correct": correct,
                "correct_index": question.correct_answer,
                "feedback": feedback,
                "gifts": web_game.gifts,
            })
            return

        if self.path == "/api/timeout":
            question = web_questions[web_question_index]
            correct_answer = chr(ord("A") + question.correct_answer)
            wrong_answer = (question.correct_answer + 1) % 3
            web_game.answer(question, wrong_answer)
            self.send_json({
                "correct": False,
                "correct_index": question.correct_answer,
                "feedback": f"Čas vypršel. Správná odpověď je {correct_answer}. Získáváš 0 dárků.",
                "gifts": web_game.gifts,
            })
            return

        if self.path == "/api/next":
            web_question_index += 1
            if web_question_index >= len(web_questions):
                web_game.finish()
                self.send_json({
                    "done": True,
                    "name": web_name,
                    "gifts": web_game.gifts,
                    "earned_gifts": web_game.earned_gifts,
                    "rewards": [{"name": reward.name, "cost": reward.cost, "icon": reward.icon} for reward in REWARDS],
                })
                return
            question = web_questions[web_question_index]
            self.send_json({
                "done": False,
                "name": web_name,
                "gifts": web_game.gifts,
                "question_index": web_question_index,
                "answer_seconds": web_game.answer_seconds,
                "question": {"text": question.text, "options": question.options},
            })
            return

        if self.path == "/api/buy":
            index = int(payload.get("index", -1))
            if not 0 <= index < len(REWARDS):
                self.send_json({"error": "Neplatná odměna"}, 400)
                return
            reward = REWARDS[index]
            success = web_game.buy(reward)
            message = (
                f"Vyměnil/a jsi dárky za: {reward.name}"
                if success
                else f"Na odměnu „{reward.name}“ nemáš dost dárků."
            )
            self.send_json({
                "success": success,
                "message": message,
                "name": web_name,
                "gifts": web_game.gifts,
                "earned_gifts": web_game.earned_gifts,
                "rewards": [{"name": item.name, "cost": item.cost, "icon": item.icon} for item in REWARDS],
            })
            return

        if self.path == "/api/profile":
            self.send_json({
                "name": web_name,
                "correct_answers": web_game.earned_gifts,
                "wrong_answers": web_game.wrong_answers,
                "success_percent": web_game.success_percent(),
                "gifts": web_game.gifts,
                "elapsed_text": web_game.elapsed_text(),
                "background_gifts": web_game.background_gifts,
                "difficulty": web_game.difficulty,
                "rewards": [{"name": reward.name, "icon": reward.icon} for reward in web_game.selected_rewards],
            })
            return

        if self.path == "/api/collect-gift":
            web_game.collect_gift()
            self.send_json({
                "success": True,
                "name": web_name,
                "gifts": web_game.gifts,
                "earned_gifts": web_game.earned_gifts,
                "rewards": [{"name": item.name, "cost": item.cost, "icon": item.icon} for item in REWARDS],
            })
            return

        self.send_error(404)

    def log_message(self, format: str, *args) -> None:
        return


def play_web() -> None:
    host = "0.0.0.0"
    port = 8000
    server = ThreadingHTTPServer((host, port), GameHandler)
    url = f"http://127.0.0.1:{port}"
    print(f"Vánoční hra běží na: {url}")
    print("Otevři tento adresu v prohlížeči.")
    webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


def play() -> None:
    if os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"):
        try:
            root = tk.Tk()
        except tk.TclError:
            play_web()
            return
        ChristmasApp(root)
        root.mainloop()
    else:
        play_web()


if __name__ == "__main__":
    play()
