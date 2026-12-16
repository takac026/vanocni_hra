from dataclasses import dataclass
from random import shuffle
from time import monotonic


DIFFICULTIES = {
    "Lehká": {"seconds": 15, "gift_multiplier": 2.0},
    "Střední": {"seconds": 10, "gift_multiplier": 1.0},
    "Těžká": {"seconds": 5, "gift_multiplier": 0.5},
}


@dataclass(frozen=True)
class Question:
    text: str
    options: tuple[str, str, str]
    correct_answer: int


@dataclass(frozen=True)
class Reward:
    name: str
    cost: int
    icon: str = "🎁"


QUESTIONS = (
    Question("Ve kterém měsíci se slaví Vánoce?", ("A) V listopadu", "B) V prosinci", "C) V lednu"), 1),
    Question("Kdo tradičně přináší dárky Ježíškům v Česku?", ("A) Ježíšek", "B) Mikuláš", "C) Santa Claus"), 0),
    Question("Jak se jmenuje strom, který zdobíme o Vánocích?", ("A) Borovice", "B) Dub", "C) Smrk"), 2),
    Question("Co bývá špička vánočního stromečku?", ("A) Hvězda", "B) Jablko", "C) Koule"), 0),
    Question("Které zvíře tahá Santovu saně?", ("A) Koně", "B) Sobové", "C) Medvědi"), 1),
    Question("Jak se jmenuje tradiční vánoční ryba v Česku?", ("A) Losos", "B) Kapr", "C) Pstruh"), 1),
    Question("Která jedlá pochoutka se obvykle peče ve tvaru kolečka nebo hvězdičky?", ("A) Vánočka", "B) Perník", "C) Česnek"), 1),
    Question("Jakou barvu má tradiční kabát Santa Clause?", ("A) Modrou", "B) Zelenou", "C) Červenou"), 2),
    Question("Kde žije Santa Claus podle známé pohádky?", ("A) Na jižním pólu", "B) Na severním pólu", "C) Na Mount Everestu"), 1),
    Question("Které ovoce se traduje k štědrovečernímu stolu?", ("A) Jablko", "B) Kiwi", "C) Pomeranč"), 0),
    Question("Jak se jmenuje sváteční třídenní období v Česku?", ("A) Vánoce", "B) Velikonoce", "C) Letnice"), 0),
    Question("Jak se jmenuje období před Vánoci?", ("A) Karneval", "B) Advent", "C) Půst"), 1),
    Question("Kolik svíček bývá na tradičním adventním věnci?", ("A) Jedna", "B) Tři", "C) Čtyři"), 2),
    Question("Co se večer 24. prosince rozsvěcuje na stromečku?", ("A) Lampiony", "B) Svíčky", "C) Lucerny"), 1),
    Question("Jak se jmenuje ozdoba ve tvaru koule na stromečku?", ("A) Bambule", "B) Stužka", "C) Baňka"), 2),
)


REWARDS = (
    Reward("Vánoční samolepky", 2, "✨"),
    Reward("Čokoládový Santův lízátko", 3, "🍭"),
    Reward("Malý vánoční pytlíček", 5, "🎒"),
    Reward("Dárkový poukaz 50 Kč", 8, "🎟️"),
    Reward("Tajná vánoční odměna", 12, "❓"),
)


class ChristmasGame:
    def __init__(self, difficulty: str = "Střední") -> None:
        if difficulty not in DIFFICULTIES:
            difficulty = "Střední"
        self.difficulty = difficulty
        self.answer_seconds = DIFFICULTIES[difficulty]["seconds"]
        self.gift_multiplier = DIFFICULTIES[difficulty]["gift_multiplier"]
        self.gifts = 0
        self.earned_gifts = 0
        self.answered = 0
        self.wrong_answers = 0
        self.selected_rewards: list[Reward] = []
        self.background_gifts = 0
        self.started_at = monotonic()
        self.finished_at: float | None = None

    def start(self) -> list[Question]:
        questions = list(QUESTIONS)
        shuffle(questions)
        return questions

    def finish(self) -> None:
        if self.finished_at is None:
            self.finished_at = monotonic()

    def elapsed_seconds(self) -> float:
        end = self.finished_at if self.finished_at is not None else monotonic()
        return max(0.0, end - self.started_at)

    def elapsed_text(self) -> str:
        total_seconds = int(round(self.elapsed_seconds()))
        minutes, seconds = divmod(total_seconds, 60)
        return f"{minutes}:{seconds:02d}"

    def answer(self, question: Question, selected_answer: int) -> bool:
        self.answered += 1
        if selected_answer == question.correct_answer:
            self.gifts += 1
            self.earned_gifts += 1
            return True
        self.wrong_answers += 1
        return False

    def success_percent(self) -> float:
        if self.answered == 0:
            return 0.0
        return round((self.earned_gifts / self.answered) * 100, 1)

    def buy(self, reward: Reward) -> bool:
        if reward.cost > self.gifts:
            return False
        self.gifts -= reward.cost
        self.selected_rewards.append(reward)
        return True

    def collect_gift(self) -> None:
        self.gifts += 1
        self.background_gifts += 1
