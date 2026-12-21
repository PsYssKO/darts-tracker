"""Matches endpoints for the darts tracker.

Mounted at /api/v1/matches (file-based routing adds the filename as segment).
"""

from datetime import datetime
from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from db.accessors.match import (
    create_match,
    get_match,
    list_matches,
    update_match_score,
    update_match_status,
)
from db.models.match import Match

router = APIRouter()


class MatchCreate(BaseModel):
    stage: str
    player1_id: int
    player2_id: int
    round_number: Optional[int] = None
    scheduled_date: Optional[datetime] = None


class MatchScoreUpdate(BaseModel):
    player1_score: int
    player2_score: int
    status: str = "completed"


class MatchStatusUpdate(BaseModel):
    status: str


class MatchResponse(BaseModel):
    id: int
    stage: str
    round_number: Optional[int]
    player1_id: int
    player2_id: int
    player1_score: int
    player2_score: int
    status: str
    scheduled_date: Optional[datetime]

    class Config:
        from_attributes = True


@router.get("", response_model=list[MatchResponse], operation_id="list_matches")
async def list_matches_endpoint(
    stage: Optional[str] = None,
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
) -> list[Match]:
    return await list_matches(stage=stage, status=status, skip=skip, limit=limit)


@router.get("/{match_id}", response_model=MatchResponse, operation_id="get_match")
async def get_match_endpoint(match_id: int) -> Match:
    match = await get_match(match_id)
    if match is None:
        raise HTTPException(status_code=404, detail="Match not found")
    return match


@router.post("", response_model=MatchResponse, operation_id="create_match", status_code=201)
async def create_match_endpoint(data: MatchCreate) -> Match:
    return await create_match(
        stage=data.stage,
        player1_id=data.player1_id,
        player2_id=data.player2_id,
        round_number=data.round_number,
        scheduled_date=data.scheduled_date,
    )


@router.patch("/{match_id}/score", response_model=MatchResponse, operation_id="update_match_score")
async def update_match_score_endpoint(match_id: int, data: MatchScoreUpdate) -> Match:
    match = await update_match_score(
        match_id,
        player1_score=data.player1_score,
        player2_score=data.player2_score,
        status=data.status,
    )
    if match is None:
        raise HTTPException(status_code=404, detail="Match not found")
    return match


@router.patch("/{match_id}/status", response_model=MatchResponse, operation_id="update_match_status")
async def update_match_status_endpoint(match_id: int, data: MatchStatusUpdate) -> Match:
    match = await update_match_status(match_id, status=data.status)
    if match is None:
        raise HTTPException(status_code=404, detail="Match not found")
    return match
