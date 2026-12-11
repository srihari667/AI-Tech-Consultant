
import unittest

from retrieval.answer_builder import build_answer


# ==========================================
# 1. TEST ARTICLE DATA
# ==========================================

MASS_EMAIL_ARTICLE = {

    "article_title": (
        "Can I Send A Mass Email Campaign "
        "Using Brilliant Directories?"
    ),

    "article_url": (
        "https://support.brilliantdirectories.com/"
        "support/solutions/articles/5000558357"
    ),

    "content": (
        "The built-in email system is designed "
        "for emailing active members who have "
        "requested to receive emails from the site. "
        "You can send a monthly newsletter to "
        "members who have opted in to receive updates. "
        "Sending unsolicited emails can violate "
        "email compliance laws."
    )
}


EMAIL_FORWARDER_ARTICLE = {

    "article_title": "Email Forwarders",

    "article_url": (
        "https://support.brilliantdirectories.com/"
        "support/solutions/articles/5000558373"
    ),

    "content": (
        "Email forwarding allows messages to be "
        "sent to another email account."
    )
}


# ==========================================
# 2. AUTOMATED TESTS
# ==========================================

class TestAnswerBuilder(unittest.TestCase):

    def test_relevant_question(self):

        response = build_answer(
            "Can I send a mass email campaign?",
            [MASS_EMAIL_ARTICLE]
        )

        self.assertTrue(response["answered"])

        self.assertGreater(
            len(response["sources"]),
            0
        )

    def test_unrelated_article(self):

        response = build_answer(
            "Can I send a mass email campaign?",
            [EMAIL_FORWARDER_ARTICLE]
        )

        self.assertFalse(response["answered"])

        self.assertEqual(
            response["sources"],
            []
        )

    def test_no_search_results(self):

        response = build_answer(
            "How can I configure my website?",
            []
        )

        self.assertFalse(response["answered"])

        self.assertEqual(
            response["sources"],
            []
        )

    def test_correct_source_citation(self):

        response = build_answer(
            "Can I send a mass email campaign?",
            [MASS_EMAIL_ARTICLE]
        )

        self.assertEqual(
            len(response["sources"]),
            1
        )

        self.assertEqual(
            response["sources"][0]["article_title"],
            MASS_EMAIL_ARTICLE["article_title"]
        )

        self.assertEqual(
            response["sources"][0]["source_url"],
            MASS_EMAIL_ARTICLE["article_url"]
        )


# ==========================================
# 3. RUN ALL TESTS
# ==========================================

if __name__ == "__main__":

    unittest.main(verbosity=2)
