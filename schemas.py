from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Characters(BaseModel):
    user_id: int
    name: str
    health: int
    max_health: int
    sanity: int
    strength: int
    corruption_index: int
    experience_points: int
    level: int
    current_location_id: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadCharacters(BaseModel):
    user_id: int
    name: str
    health: int
    max_health: int
    sanity: int
    strength: int
    corruption_index: int
    experience_points: int
    level: int
    current_location_id: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GameSessions(BaseModel):
    character_id: int
    world_state_flags: Optional[str]=None
    blood_moon_cycle_count: int
    current_narrative_node_id: str
    saved_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadGameSessions(BaseModel):
    character_id: int
    world_state_flags: Optional[str]=None
    blood_moon_cycle_count: int
    current_narrative_node_id: str
    saved_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class InventoryItems(BaseModel):
    session_id: int
    item_name: str
    item_type: str
    description: Optional[str]=None
    effect_stat: Optional[str]=None
    effect_value: Optional[Union[int, float]]=None
    is_equipped: Optional[Union[int, float]]=None
    is_cursed: Optional[Union[int, float]]=None
    acquired_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadInventoryItems(BaseModel):
    session_id: int
    item_name: str
    item_type: str
    description: Optional[str]=None
    effect_stat: Optional[str]=None
    effect_value: Optional[Union[int, float]]=None
    is_equipped: Optional[Union[int, float]]=None
    is_cursed: Optional[Union[int, float]]=None
    acquired_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class JournalEntries(BaseModel):
    session_id: int
    entry_type: str
    narrative_text: str
    choice_made: Optional[str]=None
    consequence_summary: Optional[str]=None
    blood_moon_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadJournalEntries(BaseModel):
    session_id: int
    entry_type: str
    narrative_text: str
    choice_made: Optional[str]=None
    consequence_summary: Optional[str]=None
    blood_moon_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostCharacters(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=255)
    health: Union[int, float] = Field(...)
    max_health: Union[int, float] = Field(...)
    sanity: Union[int, float] = Field(...)
    strength: Union[int, float] = Field(...)
    corruption_index: Union[int, float] = Field(...)
    experience_points: Union[int, float] = Field(...)
    level: Union[int, float] = Field(...)
    current_location_id: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCharactersId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=255)
    health: Union[int, float] = Field(...)
    max_health: Union[int, float] = Field(...)
    sanity: Union[int, float] = Field(...)
    strength: Union[int, float] = Field(...)
    corruption_index: Union[int, float] = Field(...)
    experience_points: Union[int, float] = Field(...)
    level: Union[int, float] = Field(...)
    current_location_id: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostJournalEntries(BaseModel):
    session_id: Union[int, float] = Field(...)
    entry_type: str = Field(..., max_length=100)
    narrative_text: str = Field(..., max_length=100)
    choice_made: Optional[str]=None
    consequence_summary: Optional[str]=None
    blood_moon_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutJournalEntriesId(BaseModel):
    id: str = Field(..., max_length=100)
    session_id: Union[int, float] = Field(...)
    entry_type: str = Field(..., max_length=100)
    narrative_text: str = Field(..., max_length=100)
    choice_made: Optional[str]=None
    consequence_summary: Optional[str]=None
    blood_moon_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostInventoryItems(BaseModel):
    session_id: Union[int, float] = Field(...)
    item_name: str = Field(..., max_length=255)
    item_type: str = Field(..., max_length=100)
    description: Optional[str]=None
    effect_stat: Optional[str]=None
    effect_value: Optional[Union[int, float]]=None
    is_equipped: Optional[Union[int, float]]=None
    is_cursed: Optional[Union[int, float]]=None
    acquired_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutInventoryItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    session_id: Union[int, float] = Field(...)
    item_name: str = Field(..., max_length=255)
    item_type: str = Field(..., max_length=100)
    description: Optional[str]=None
    effect_stat: Optional[str]=None
    effect_value: Optional[Union[int, float]]=None
    is_equipped: Optional[Union[int, float]]=None
    is_cursed: Optional[Union[int, float]]=None
    acquired_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGameSessions(BaseModel):
    character_id: Union[int, float] = Field(...)
    world_state_flags: Optional[str]=None
    blood_moon_cycle_count: Union[int, float] = Field(...)
    current_narrative_node_id: str = Field(..., max_length=255)
    saved_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGameSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    character_id: Union[int, float] = Field(...)
    world_state_flags: Optional[str]=None
    blood_moon_cycle_count: Union[int, float] = Field(...)
    current_narrative_node_id: str = Field(..., max_length=255)
    saved_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetCharactersIdQueryParams(BaseModel):
    """Query parameter validation for get_characters_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetJournalEntriesIdQueryParams(BaseModel):
    """Query parameter validation for get_journal_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteJournalEntriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_journal_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetInventoryItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_inventory_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGameSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_game_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCharactersIdQueryParams(BaseModel):
    """Query parameter validation for delete_characters_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGameSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_game_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteInventoryItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_inventory_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
