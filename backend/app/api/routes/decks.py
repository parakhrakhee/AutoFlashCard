from uuid import UUID

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.api.deps import CurrentUser, DbSession
from app.models.deck import Deck
from app.schemas.deck import DeckCreate, DeckRead

router = APIRouter(prefix="/decks", tags=["decks"])


@router.post("", response_model=DeckRead, status_code=status.HTTP_201_CREATED)
def create_deck(payload: DeckCreate, db: DbSession, current_user: CurrentUser) -> Deck:
    deck = Deck(owner_id=current_user.id, title=payload.title, description=payload.description)
    db.add(deck)
    db.commit()
    db.refresh(deck)
    return deck


@router.get("/{deck_id}", response_model=DeckRead)
def get_deck(deck_id: UUID, db: DbSession, current_user: CurrentUser) -> Deck:
    # Ownership is part of the query, so foreign and nonexistent IDs have identical responses.
    deck = db.scalar(select(Deck).where(Deck.id == deck_id, Deck.owner_id == current_user.id))
    if deck is None:
        raise HTTPException(status_code=404, detail="Deck not found")
    return deck
