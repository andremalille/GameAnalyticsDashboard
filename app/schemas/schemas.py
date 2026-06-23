from pydantic import BaseModel, Field, ConfigDict
from typing import Dict, Any
from datetime import datetime


class GameEvent(BaseModel):
    """
    Game event structure class
    """

    game_id: str
    player_id: str
    session_id: str
    event_type: str
    timestamp: datetime = Field(default_factory=datetime.now)
    payload: Dict[str, Any]

    model_config = ConfigDict(from_attributes=True)


class UserRequest(BaseModel):
    """
    Structure for user creation
    """

    username: str
    email: str
    password: str


class PasswordRequest(BaseModel):
    """
    Change password schema
    """

    old_password: str
    new_password: str


class Token(BaseModel):
    """
    Model for token endpoint response
    """

    access_token: str
    token_type: str


class TokenData(BaseModel):
    """
    Model for token decoding
    """

    username: str
