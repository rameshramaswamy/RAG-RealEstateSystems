import hashlib
import json
import asyncio
from redis import asyncio as redis
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser

from app.services.intent.schema import UserIntent
from app.core.config import settings
from app.core.logging import logger
from app.services.intent.rules import RuleBasedIntent

class IntentService:
    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-3.5-turbo", 
            temperature=0,
            max_retries=1, # Don't retry too much, just fail fast
            timeout=settings.INTENT_TIMEOUT_SECONDS
        )
        self.parser = PydanticOutputParser(pydantic_object=UserIntent)
        # OPTIMIZATION: Compact Prompt
        # We explicitly tell GPT to output JSON only, saving tokens on explanations
        template_str = (
            "You are a JSON-only extraction engine. "
            "Extract intent from the query into this schema: "
            "{format_instructions}\n"
            "Rules:\n"
            "- If vague, category='general'.\n"
            "- Extract 'min_capacity' as int if mentioned (e.g. 'for 5').\n"
            "- Rewrite 'search_query_optimized' to be keyword-heavy for vector search.\n\n"
            "User Query: {query}\n"
            "JSON:"
        )
        
        self.prompt = ChatPromptTemplate.from_template(template_str)
        
        # Redis Connection
        self.redis = redis.from_url(f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}")

    async def parse(self, query: str) -> UserIntent:
        """
        1. Check Cache.
        2. Call LLM with Timeout.
        3. Fallback to default if slow/error.
        """
        start_ts = asyncio.get_event_loop().time()

        fast_intent = RuleBasedIntent.extract(query)
        if fast_intent:
            logger.info("intent_fast_path_hit", query=query, category=fast_intent.category)
            return fast_intent
        
        # Step 1: Cache Lookup (The "Fast Path")
        cache_key = f"intent:{hashlib.md5(query.lower().strip().encode()).hexdigest()}"
        cached_data = await self.redis.get(cache_key)
        
        if cached_data:
            logger.info("intent_cache_hit", query=query)
            return UserIntent(**json.loads(cached_data))

        # Step 2: LLM Call with Circuit Breaker
        try:
            # We enforce a strict timeout. If LLM takes > 500ms, we abort.
            result = await asyncio.wait_for(
                self._invoke_llm(query), 
                timeout=settings.INTENT_TIMEOUT_SECONDS
            )
            
            # Write to Cache (Async, don't await completion)
            asyncio.create_task(self.redis.set(cache_key, result.model_dump_json(), ex=settings.INTENT_CACHE_TTL))
            
            return result

        except asyncio.TimeoutError:
            logger.warning("intent_timeout_fallback", query=query)
            # Fallback: Treat as keyword search
            return UserIntent(category="general", search_query_optimized=query)
            
        except Exception as e:
            logger.error("intent_failure_fallback", error=str(e))
            return UserIntent(category="general", search_query_optimized=query)

    async def _invoke_llm(self, query: str):
        chain = self.prompt | self.llm | self.parser
        return await chain.ainvoke({
            "query": query,
            "format_instructions": self.parser.get_format_instructions()
        })

intent_service = IntentService()