from pytrends.request import TrendReq
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any
import asyncio
import aiohttp
from cachetools import TTLCache
from pydantic import BaseModel

class TrendsData(BaseModel):
    topics: List[str]
    interest_over_time: Dict[str, Any]
    geo: str
    error: Optional[str] = None

class NewsHeadline(BaseModel):
    title: str
    source: str
    published_at: str
    description: str

class NewsData(BaseModel):
    headlines: List[NewsHeadline]
    error: Optional[str] = None

class ContextualData(BaseModel):
    trends: TrendsData
    news: NewsData
    fetched_at: datetime

class ContextualDataService:
    """
    Fetches real-time contextual data (trends, news) relevant to persona and question.
    """

    def __init__(
        self,
        news_api_key: str,
        cache_ttl: int = 3600  # 1 hour cache
    ):
        self.trends = TrendReq(hl='en-CA', tz=360)
        self.news_api_key = news_api_key
        self.cache = TTLCache(maxsize=1000, ttl=cache_ttl)

    async def get_contextual_enrichment(
        self,
        topics: List[str],
        persona_location: str,
        persona_interests: List[str]
    ) -> ContextualData:
        """
        Fetch relevant contextual data for persona response generation.
        """
        cache_key = f"{':'.join(sorted(topics))}:{persona_location}"
        if cache_key in self.cache:
            return self.cache[cache_key]

        # Parallel fetch
        trends_task = self._get_trends(topics, persona_location)
        news_task = self._get_news(topics, persona_location)

        trends_data, news_data = await asyncio.gather(
            trends_task,
            news_task,
            return_exceptions=True
        )

        # Handle failures gracefully
        if isinstance(trends_data, Exception):
            trends_data = TrendsData(topics=topics, interest_over_time={}, geo="", error=str(trends_data))
        if isinstance(news_data, Exception):
            news_data = NewsData(headlines=[], error=str(news_data))

        # Filter news by persona interests
        filtered_news = self._filter_by_interests(news_data.headlines, persona_interests)

        result = ContextualData(
            trends=trends_data,
            news=NewsData(headlines=filtered_news[:5]),
            fetched_at=datetime.utcnow()
        )

        self.cache[cache_key] = result
        return result

    async def _get_trends(
        self,
        topics: List[str],
        location: str
    ) -> TrendsData:
        """Fetch Google Trends data"""
        # Map location to geo code
        geo = self._location_to_geo(location)

        # Run in executor (pytrends is synchronous)
        loop = asyncio.get_event_loop()

        def fetch_trends():
            self.trends.build_payload(
                topics[:5],  # Max 5 topics
                cat=0,
                timeframe='now 7-d',
                geo=geo
            )
            interest = self.trends.interest_over_time()
            return interest.to_dict() if not interest.empty else {}

        interest_data = await loop.run_in_executor(None, fetch_trends)

        return TrendsData(
            topics=topics,
            interest_over_time=interest_data,
            geo=geo
        )

    async def _get_news(
        self,
        topics: List[str],
        location: str
    ) -> NewsData:
        """Fetch relevant news headlines"""
        country = self._location_to_country_code(location)
        query = " OR ".join(topics[:3])

        async with aiohttp.ClientSession() as session:
            url = "https://newsapi.org/v2/top-headlines"
            params = {
                "q": query,
                "country": country,
                "apiKey": self.news_api_key,
                "pageSize": 10
            }

            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    headlines = [
                        NewsHeadline(
                            title=article["title"],
                            source=article["source"]["name"],
                            published_at=article["publishedAt"],
                            description=article.get("description", "")
                        )
                        for article in data.get("articles", [])
                    ]
                    return NewsData(headlines=headlines)
                else:
                    return NewsData(headlines=[], error=f"API error: {response.status}")

    def _filter_by_interests(
        self,
        headlines: List[NewsHeadline],
        interests: List[str]
    ) -> List[NewsHeadline]:
        """Filter news by persona interests"""
        interest_keywords = set()
        for interest in interests:
            interest_keywords.update(interest.lower().split("_"))

        scored = []
        for headline in headlines:
            text = f"{headline.title} {headline.description}".lower()
            score = sum(1 for kw in interest_keywords if kw in text)
            if score > 0:
                scored.append((score, headline))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [h for _, h in scored]

    def format_for_prompt(self, data: ContextualData) -> str:
        """Format contextual data for inclusion in prompt"""
        sections = []

        if data.trends and data.trends.interest_over_time:
            trending = []
            for topic, values in data.trends.interest_over_time.items():
                if topic != 'isPartial':
                    recent = list(values.values())[-7:]  # Last 7 days
                    if recent:
                        trend = "↑" if recent[-1] > recent[0] else "↓" if recent[-1] < recent[0] else "→"
                        trending.append(f"- {topic}: {trend}")
            if trending:
                sections.append("Current Trends:\n" + "\n".join(trending))

        if data.news and data.news.headlines:
            news_items = [f"- {h.title} ({h.source})" for h in data.news.headlines[:3]]
            sections.append("Recent Headlines:\n" + "\n".join(news_items))

        return "\n\n".join(sections) if sections else ""

    def _location_to_geo(self, location: str) -> str:
        """Map location to Google Trends geo code"""
        mapping = {
            "ontario": "CA-ON",
            "quebec": "CA-QC",
            "british columbia": "CA-BC",
            "alberta": "CA-AB",
            "canada": "CA"
        }
        return mapping.get(location.lower(), "CA")

    def _location_to_country_code(self, location: str) -> str:
        """Map location to news API country code"""
        # Simplified - expand as needed
        return "ca"
