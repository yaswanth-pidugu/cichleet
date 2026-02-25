import requests
import json
import logging
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

logger = logging.getLogger("LeetCodeScraper.Scraper")


def _init_session():
    """Initializes a session using the robust CSRF logic verified in the notebook."""
    s = requests.Session()
    # High-reliability retry strategy for 429 and 5xx errors
    retry = Retry(
        total=5,
        backoff_factor=1.2,
        status_forcelist=[429, 500, 502, 503, 504]
    )
    s.mount("https://", HTTPAdapter(max_retries=retry))

    # Standard LeetCode session initialization
    s.get("https://leetcode.com/problemset/", headers={"User-Agent": "Mozilla/5.0"})

    # Correct CSRF token handling
    csrftoken = s.cookies.get("csrftoken", "")

    s.headers.update({
        "User-Agent": "Mozilla/5.0",
        "Referer": "https://leetcode.com/",
        "x-csrftoken": csrftoken,  # Correct header for LeetCode's API
        "Content-Type": "application/json",
    })
    return s


class LeetCodeScraper:
    def __init__(self):
        self.graphql_url = "https://leetcode.com/graphql/"
        self.session = _init_session()

    def fetch_batch_slugs(self, skip, limit):
        """Fetches a list of problem slugs using the paginated query."""
        query = """
        query qList($skip: Int, $limit: Int) {
          questionList(categorySlug: "", skip: $skip, limit: $limit, filters: {}) {
            totalNum
            data { titleSlug }
          }
        }"""
        resp = self.session.post(self.graphql_url, json={"query": query, "variables": {"skip": skip, "limit": limit}})
        data = resp.json().get("data")
        return data["questionList"]["totalNum"], [q["titleSlug"] for q in data["questionList"]["data"]]

    def fetch_detail(self, slug):
        """
        Fetches full problem details and returns a dictionary.
        This enables high-speed bulk upserts in the database manager.
        """
        query = """
        query qDetail($slug: String!) {
          question(titleSlug: $slug) {
            questionFrontendId, questionId, title, titleSlug,
            difficulty, isPaidOnly, acRate, content, stats,
            likes, dislikes, topicTags { name }, similarQuestions, discussionCount
          }
        }"""
        resp = self.session.post(self.graphql_url, json={"query": query, "variables": {"slug": slug}})
        q = resp.json().get("data")["question"]

        # Parse JSON strings for stats and similar questions
        stats = json.loads(q.get("stats", "{}"))
        similar = json.loads(q.get("similarQuestions", "[]"))

        # Return a dictionary directly to match the new pipeline
        return {
            "title_slug": slug,
            "frontend_id": q.get("questionFrontendId"),
            "internal_id": q.get("questionId"),
            "title": q.get("title"),
            "difficulty": q.get("difficulty"),
            "is_premium": q.get("isPaidOnly"),
            "topic_tags": [t["name"] for t in q.get("topicTags", [])],
            "similar_questions": [s.get("title") for s in similar] if similar else [],
            "acceptance": q.get("acRate"),
            "accepted": stats.get("totalAcceptedRaw"),
            "submission": stats.get("totalSubmissionRaw"),
            "discussion_count": q.get("discussionCount"),
            "likes": q.get("likes"),
            "dislikes": q.get("dislikes"),
            "description": q.get("content"),
            "problem_url": f"https://leetcode.com/problems/{slug}/",
            "solution_url": f"https://leetcode.com/problems/{slug}/solution/" if not q.get("isPaidOnly") else None
        }