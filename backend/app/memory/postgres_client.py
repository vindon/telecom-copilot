"""Long-term memory using PostgreSQL + SQLAlchemy async."""
from __future__ import annotations

from contextlib import asynccontextmanager
from typing import Any, AsyncGenerator, Dict, List, Optional

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config import settings
from app.memory.models import Base, Feedback, RecommendationHistory, UserSession


class PostgresMemory:
    def __init__(self):
        self.engine = create_async_engine(settings.database_url, echo=False, future=True)
        self.session_factory = async_sessionmaker(self.engine, expire_on_commit=False)

    async def init_db(self):
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    @asynccontextmanager
    async def session(self) -> AsyncGenerator[AsyncSession, None]:
        async with self.session_factory() as sess:
            yield sess

    async def get_or_create_session(self, session_id: str) -> Dict[str, Any]:
        async with self.session() as sess:
            result = await sess.execute(select(UserSession).where(UserSession.session_id == session_id))
            row = result.scalar_one_or_none()
            if row:
                return {"session_id": row.session_id, "user_profile": row.user_profile}
            new = UserSession(session_id=session_id, user_profile={})
            sess.add(new)
            await sess.commit()
            return {"session_id": session_id, "user_profile": {}}

    async def save_user_profile(self, session_id: str, profile: Dict[str, Any]) -> None:
        async with self.session() as sess:
            await sess.execute(
                update(UserSession)
                .where(UserSession.session_id == session_id)
                .values(user_profile=profile)
            )
            await sess.commit()

    async def record_recommendation(self, rec: Dict[str, Any]) -> None:
        async with self.session() as sess:
            rh = RecommendationHistory(
                session_id=rec["session_id"],
                recommendation_id=rec["recommendation_id"],
                carrier=rec["carrier"],
                plan_name=rec.get("plan_name", ""),
                estimated_monthly=rec.get("estimated_monthly", 0.0),
                data=rec,
            )
            sess.add(rh)
            await sess.commit()

    async def save_feedback(self, fb: Dict[str, Any]) -> None:
        async with self.session() as sess:
            f = Feedback(
                session_id=fb["session_id"],
                trace_id=fb.get("trace_id"),
                rating=fb["rating"],
                comment=fb.get("comment"),
            )
            sess.add(f)
            await sess.commit()


postgres_memory = PostgresMemory()
