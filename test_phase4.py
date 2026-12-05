
import unittest
from unittest.mock import patch, Mock

from research.extractor import (
    fetch_webpage,
    extract_webpage_content,
    extract_metadata,
    extract_webpage,
    normalize_url
)

from research.graph import generate_final_report
from research.agents import run_research_agent


class TestPhase4(unittest.TestCase):

    # Test 1: Valid HTML extraction
    def test_extract_webpage_content(self):
        html = """
        <html>
            <head><title>AI Research</title></head>
            <body>
                <nav>Navigation</nav>
                <h1>Generative AI</h1>
                <p>AI is transforming software engineering.</p>
                <script>unwanted_script()</script>
                <footer>Footer content</footer>
            </body>
        </html>
        """

        result = extract_webpage_content(html)

        self.assertEqual(result["title"], "AI Research")
        self.assertIn("Generative AI", result["content"])
        self.assertNotIn("Navigation", result["content"])
        self.assertNotIn("Footer content", result["content"])
        self.assertNotIn("unwanted_script", result["content"])

    # Test 2: Empty HTML handling
    def test_empty_html(self):
        result = extract_webpage_content("")
        self.assertIsNone(result)

    # Test 3: URL normalization
    def test_url_normalization(self):
        url = "https://www.example.com/article/?utm_source=google#section"

        result = normalize_url(url)

        self.assertEqual(
            result,
            "https://example.com/article"
        )

    # Test 4: Metadata extraction
    def test_metadata_extraction(self):
        result = extract_metadata(
            "https://example.com/article",
            "AI Research"
        )

        self.assertEqual(result["title"], "AI Research")
        self.assertEqual(result["domain"], "example.com")
        self.assertEqual(
            result["url"],
            "https://example.com/article"
        )

    # Test 5: Invalid URL handling
    def test_invalid_url(self):
        result = fetch_webpage("ftp://example.com/file")
        self.assertIsNone(result)

    # Test 6: Webpage extraction integration
    @patch("research.extractor.fetch_webpage")
    def test_extract_webpage(self, mock_fetch):

        mock_fetch.return_value = """
        <html>
            <head><title>AI Article</title></head>
            <body>
                <p>Artificial intelligence is evolving.</p>
            </body>
        </html>
        """

        result = extract_webpage(
            "https://example.com/article"
        )

        self.assertIsNotNone(result)
        self.assertEqual(result["title"], "AI Article")
        self.assertEqual(
            result["url"],
            "https://example.com/article"
        )
        self.assertIn(
            "Artificial intelligence",
            result["content"]
        )

    # Test 7: Content length control
    def test_content_length_limit(self):

        html = f"""
        <html>
            <body>
                <p>{"A" * 6000}</p>
            </body>
        </html>
        """

        result = extract_webpage_content(html)

        self.assertLessEqual(
            len(result["content"]),
            5000
        )

    # Test 8: Duplicate URL detection
    @patch("research.graph.generate_research_report")
    def test_duplicate_source_removal(self, mock_report):

        mock_report.return_value = "Test research report"

        state = {
            "query": "AI research",
            "research_plan": {},
            "research_results": [
                {
                    "findings": [
                        {
                            "title": "Source 1",
                            "url": "https://www.example.com/article/",
                            "content": "Finding one"
                        },
                        {
                            "title": "Source 2",
                            "url": "https://example.com/article?utm_source=google",
                            "content": "Finding two"
                        }
                    ]
                }
            ]
        }

        result = generate_final_report(state)

        self.assertEqual(len(result["sources"]), 1)

    # Test 9: Extraction failure fallback
    @patch("research.agents.search_web")
    @patch("research.agents.extract_webpage")
    @patch("research.agents.process_search_results")
    def test_extraction_fallback(
        self,
        mock_process,
        mock_extract,
        mock_search
    ):

        mock_search.return_value = {"results": []}

        mock_process.return_value = [
            {
                "title": "AI Article",
                "url": "https://example.com/article",
                "content": "Original Tavily snippet"
            }
        ]

        mock_extract.return_value = None

        result = run_research_agent({
            "subtopic": "Generative AI",
            "research_questions": [
                "How is AI changing software engineering?"
            ]
        })

        findings = result["research_results"][0]["findings"]

        self.assertEqual(
            findings[0]["content"],
            "Original Tavily snippet"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
