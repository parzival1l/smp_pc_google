from typing import List
from langchain_community.llms import Replicate
from ..config.settings import settings
import asyncio

class InsightExtractor:
    """
    Extracts insights from focus group transcripts.
    """

    def __init__(self):
        self.llm = Replicate(
            model="meta/meta-llama-3-70b-instruct",
            model_kwargs={"temperature": 0.3, "max_length": 1000},
            replicate_api_token=settings.REPLICATE_API_TOKEN
        )

    async def extract(self, transcript: List[dict]) -> List[str]:
        """Extract key insights from transcript"""

        transcript_text = self._format_transcript(transcript)

        prompt = f"""
        Analyze this focus group transcript and extract 3-5 key insights or themes.
        Focus on consensus points, strong disagreements, and unique perspectives.

        TRANSCRIPT:
        {transcript_text[:3000]}  # Truncate to fit context

        Return as a bulleted list.
        """

        result = await asyncio.to_thread(self.llm.invoke, prompt)

        # Simple parsing
        insights = [line.strip().lstrip("- ").strip() for line in result.split("\n") if line.strip().startswith("-")]
        return insights if insights else [result]

    async def summarize(self, transcript: List[dict]) -> str:
        """Generate a summary of the session"""

        transcript_text = self._format_transcript(transcript)

        prompt = f"""
        Summarize this focus group session in 1 paragraph.

        TRANSCRIPT:
        {transcript_text[:3000]}
        """

        result = await asyncio.to_thread(self.llm.invoke, prompt)
        return result.strip()

    def _format_transcript(self, transcript: List[dict]) -> str:
        lines = []
        for entry in transcript:
            speaker = entry["speaker"]
            content = entry["content"]
            lines.append(f"{speaker}: {content}")
        return "\n".join(lines)
