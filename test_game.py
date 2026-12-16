import unittest

from game import ChristmasGame, QUESTIONS, REWARDS


class ChristmasGameTest(unittest.TestCase):
    def test_difficulty_settings(self):
        easy = ChristmasGame("Lehká")
        medium = ChristmasGame("Střední")
        hard = ChristmasGame("Těžká")

        self.assertEqual(easy.answer_seconds, 15)
        self.assertEqual(easy.gift_multiplier, 2.0)
        self.assertEqual(medium.answer_seconds, 10)
        self.assertEqual(medium.gift_multiplier, 1.0)
        self.assertEqual(hard.answer_seconds, 5)
        self.assertEqual(hard.gift_multiplier, 0.5)
    def test_there_are_exactly_fifteen_questions(self):
        self.assertEqual(len(QUESTIONS), 15)

    def test_correct_answer_adds_one_gift(self):
        game = ChristmasGame()
        question = QUESTIONS[0]

        self.assertTrue(game.answer(question, question.correct_answer))
        self.assertEqual(game.gifts, 1)
        self.assertEqual(game.earned_gifts, 1)

    def test_wrong_answer_does_not_add_gift(self):
        game = ChristmasGame()
        question = QUESTIONS[0]
        wrong_answer = (question.correct_answer + 1) % 3

        self.assertFalse(game.answer(question, wrong_answer))
        self.assertEqual(game.gifts, 0)

    def test_every_question_has_three_options(self):
        for question in QUESTIONS:
            self.assertEqual(len(question.options), 3)

    def test_reward_purchase_checks_cost_and_reduces_gifts(self):
        game = ChristmasGame()
        game.gifts = 5

        self.assertTrue(game.buy(REWARDS[2]))
        self.assertEqual(game.gifts, 0)

    def test_reward_cannot_be_bought_without_enough_gifts(self):
        game = ChristmasGame()
        game.gifts = 1

        self.assertFalse(game.buy(REWARDS[0]))
        self.assertEqual(game.gifts, 1)

    def test_profile_statistics_and_selected_rewards(self):
        game = ChristmasGame()
        question = QUESTIONS[0]

        game.answer(question, question.correct_answer)
        wrong_answer = (question.correct_answer + 1) % 3
        game.answer(question, wrong_answer)

        self.assertEqual(game.wrong_answers, 1)
        self.assertEqual(game.success_percent(), 50.0)
        game.gifts = 3
        self.assertTrue(game.buy(REWARDS[1]))
        self.assertEqual(game.selected_rewards, [REWARDS[1]])

    def test_collectible_gift_increases_gift_count(self):
        game = ChristmasGame()

        game.collect_gift()

        self.assertEqual(game.gifts, 1)
        self.assertEqual(game.background_gifts, 1)

    def test_elapsed_time_can_be_formatted(self):
        game = ChristmasGame()
        game.started_at = 100.0
        game.finished_at = 165.4

        self.assertEqual(game.elapsed_text(), "1:05")


if __name__ == "__main__":
    unittest.main()
