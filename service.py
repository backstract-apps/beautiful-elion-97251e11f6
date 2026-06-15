from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_characters(
    request: Request,
    db: Session,
):

    query = db.query(models.Characters)

    characters_all = query.all()
    characters_all = (
        [new_data.to_dict() for new_data in characters_all]
        if characters_all
        else characters_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"characters_all": characters_all},
    }
    return res


async def get_characters_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Characters)
    query = query.filter(and_(models.Characters.id == id))

    characters_one = query.first()

    characters_one = (
        (
            characters_one.to_dict()
            if hasattr(characters_one, "to_dict")
            else vars(characters_one)
        )
        if characters_one
        else characters_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"characters_one": characters_one},
    }
    return res


async def post_characters(
    request: Request,
    db: Session,
    raw_data: schemas.PostCharacters,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    health: Union[int, float] = raw_data.health
    max_health: Union[int, float] = raw_data.max_health
    sanity: Union[int, float] = raw_data.sanity
    strength: Union[int, float] = raw_data.strength
    corruption_index: Union[int, float] = raw_data.corruption_index
    experience_points: Union[int, float] = raw_data.experience_points
    level: Union[int, float] = raw_data.level
    current_location_id: str = raw_data.current_location_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "level": level,
        "health": health,
        "sanity": sanity,
        "user_id": user_id,
        "strength": strength,
        "max_health": max_health,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "corruption_index": corruption_index,
        "experience_points": experience_points,
        "current_location_id": current_location_id,
    }
    new_characters = models.Characters(**record_to_be_added)
    db.add(new_characters)
    db.commit()
    db.refresh(new_characters)
    characters_inserted_record = new_characters.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"characters_inserted_record": characters_inserted_record},
    }
    return res


async def put_characters_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCharactersId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    health: Union[int, float] = raw_data.health
    max_health: Union[int, float] = raw_data.max_health
    sanity: Union[int, float] = raw_data.sanity
    strength: Union[int, float] = raw_data.strength
    corruption_index: Union[int, float] = raw_data.corruption_index
    experience_points: Union[int, float] = raw_data.experience_points
    level: Union[int, float] = raw_data.level
    current_location_id: str = raw_data.current_location_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Characters)
    query = query.filter(and_(models.Characters.id == id))
    characters_edited_record = query.first()

    if characters_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "level": level,
            "health": health,
            "sanity": sanity,
            "user_id": user_id,
            "strength": strength,
            "max_health": max_health,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "corruption_index": corruption_index,
            "experience_points": experience_points,
            "current_location_id": current_location_id,
        }.items():
            setattr(characters_edited_record, key, value)

        db.commit()

        db.refresh(characters_edited_record)

        characters_edited_record = (
            characters_edited_record.to_dict()
            if hasattr(characters_edited_record, "to_dict")
            else vars(characters_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"characters_edited_record": characters_edited_record},
    }
    return res


async def get_journal_entries(
    request: Request,
    db: Session,
):

    query = db.query(models.JournalEntries)

    journal_entries_all = query.all()
    journal_entries_all = (
        [new_data.to_dict() for new_data in journal_entries_all]
        if journal_entries_all
        else journal_entries_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"journal_entries_all": journal_entries_all},
    }
    return res


async def get_journal_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.JournalEntries)
    query = query.filter(and_(models.JournalEntries.id == id))

    journal_entries_one = query.first()

    journal_entries_one = (
        (
            journal_entries_one.to_dict()
            if hasattr(journal_entries_one, "to_dict")
            else vars(journal_entries_one)
        )
        if journal_entries_one
        else journal_entries_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"journal_entries_one": journal_entries_one},
    }
    return res


async def post_journal_entries(
    request: Request,
    db: Session,
    raw_data: schemas.PostJournalEntries,
):
    session_id: Union[int, float] = raw_data.session_id
    entry_type: str = raw_data.entry_type
    narrative_text: str = raw_data.narrative_text
    choice_made: str = raw_data.choice_made
    consequence_summary: str = raw_data.consequence_summary
    blood_moon_active: Union[int, float] = raw_data.blood_moon_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "entry_type": entry_type,
        "session_id": session_id,
        "choice_made": choice_made,
        "created_at_dt": created_at_dt,
        "narrative_text": narrative_text,
        "blood_moon_active": blood_moon_active,
        "consequence_summary": consequence_summary,
    }
    new_journal_entries = models.JournalEntries(**record_to_be_added)
    db.add(new_journal_entries)
    db.commit()
    db.refresh(new_journal_entries)
    journal_entries_inserted_record = new_journal_entries.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"journal_entries_inserted_record": journal_entries_inserted_record},
    }
    return res


async def put_journal_entries_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutJournalEntriesId,
):
    id: str = raw_data.id
    session_id: Union[int, float] = raw_data.session_id
    entry_type: str = raw_data.entry_type
    narrative_text: str = raw_data.narrative_text
    choice_made: str = raw_data.choice_made
    consequence_summary: str = raw_data.consequence_summary
    blood_moon_active: Union[int, float] = raw_data.blood_moon_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.JournalEntries)
    query = query.filter(and_(models.JournalEntries.id == id))
    journal_entries_edited_record = query.first()

    if journal_entries_edited_record:
        for key, value in {
            "id": id,
            "entry_type": entry_type,
            "session_id": session_id,
            "choice_made": choice_made,
            "created_at_dt": created_at_dt,
            "narrative_text": narrative_text,
            "blood_moon_active": blood_moon_active,
            "consequence_summary": consequence_summary,
        }.items():
            setattr(journal_entries_edited_record, key, value)

        db.commit()

        db.refresh(journal_entries_edited_record)

        journal_entries_edited_record = (
            journal_entries_edited_record.to_dict()
            if hasattr(journal_entries_edited_record, "to_dict")
            else vars(journal_entries_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"journal_entries_edited_record": journal_entries_edited_record},
    }
    return res


async def delete_journal_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.JournalEntries)
    query = query.filter(and_(models.JournalEntries.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        journal_entries_deleted = record_to_delete.to_dict()
    else:
        journal_entries_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"journal_entries_deleted": journal_entries_deleted},
    }
    return res


async def get_inventory_items(
    request: Request,
    db: Session,
):

    query = db.query(models.InventoryItems)

    inventory_items_all = query.all()
    inventory_items_all = (
        [new_data.to_dict() for new_data in inventory_items_all]
        if inventory_items_all
        else inventory_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"inventory_items_all": inventory_items_all},
    }
    return res


async def get_inventory_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.InventoryItems)
    query = query.filter(and_(models.InventoryItems.id == id))

    inventory_items_one = query.first()

    inventory_items_one = (
        (
            inventory_items_one.to_dict()
            if hasattr(inventory_items_one, "to_dict")
            else vars(inventory_items_one)
        )
        if inventory_items_one
        else inventory_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"inventory_items_one": inventory_items_one},
    }
    return res


async def post_inventory_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostInventoryItems,
):
    session_id: Union[int, float] = raw_data.session_id
    item_name: str = raw_data.item_name
    item_type: str = raw_data.item_type
    description: str = raw_data.description
    effect_stat: str = raw_data.effect_stat
    effect_value: Union[int, float] = raw_data.effect_value
    is_equipped: Union[int, float] = raw_data.is_equipped
    is_cursed: Union[int, float] = raw_data.is_cursed
    acquired_at_dt: str = convert_to_datetime(raw_data.acquired_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "is_cursed": is_cursed,
        "item_name": item_name,
        "item_type": item_type,
        "session_id": session_id,
        "description": description,
        "effect_stat": effect_stat,
        "is_equipped": is_equipped,
        "effect_value": effect_value,
        "created_at_dt": created_at_dt,
        "acquired_at_dt": acquired_at_dt,
    }
    new_inventory_items = models.InventoryItems(**record_to_be_added)
    db.add(new_inventory_items)
    db.commit()
    db.refresh(new_inventory_items)
    inventory_items_inserted_record = new_inventory_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"inventory_items_inserted_record": inventory_items_inserted_record},
    }
    return res


async def put_inventory_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutInventoryItemsId,
):
    id: str = raw_data.id
    session_id: Union[int, float] = raw_data.session_id
    item_name: str = raw_data.item_name
    item_type: str = raw_data.item_type
    description: str = raw_data.description
    effect_stat: str = raw_data.effect_stat
    effect_value: Union[int, float] = raw_data.effect_value
    is_equipped: Union[int, float] = raw_data.is_equipped
    is_cursed: Union[int, float] = raw_data.is_cursed
    acquired_at_dt: str = convert_to_datetime(raw_data.acquired_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.InventoryItems)
    query = query.filter(and_(models.InventoryItems.id == id))
    inventory_items_edited_record = query.first()

    if inventory_items_edited_record:
        for key, value in {
            "id": id,
            "is_cursed": is_cursed,
            "item_name": item_name,
            "item_type": item_type,
            "session_id": session_id,
            "description": description,
            "effect_stat": effect_stat,
            "is_equipped": is_equipped,
            "effect_value": effect_value,
            "created_at_dt": created_at_dt,
            "acquired_at_dt": acquired_at_dt,
        }.items():
            setattr(inventory_items_edited_record, key, value)

        db.commit()

        db.refresh(inventory_items_edited_record)

        inventory_items_edited_record = (
            inventory_items_edited_record.to_dict()
            if hasattr(inventory_items_edited_record, "to_dict")
            else vars(inventory_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"inventory_items_edited_record": inventory_items_edited_record},
    }
    return res


async def get_game_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.GameSessions)

    game_sessions_all = query.all()
    game_sessions_all = (
        [new_data.to_dict() for new_data in game_sessions_all]
        if game_sessions_all
        else game_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_sessions_all": game_sessions_all},
    }
    return res


async def get_game_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GameSessions)
    query = query.filter(and_(models.GameSessions.id == id))

    game_sessions_one = query.first()

    game_sessions_one = (
        (
            game_sessions_one.to_dict()
            if hasattr(game_sessions_one, "to_dict")
            else vars(game_sessions_one)
        )
        if game_sessions_one
        else game_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_sessions_one": game_sessions_one},
    }
    return res


async def post_game_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostGameSessions,
):
    character_id: Union[int, float] = raw_data.character_id
    world_state_flags: str = raw_data.world_state_flags
    blood_moon_cycle_count: Union[int, float] = raw_data.blood_moon_cycle_count
    current_narrative_node_id: str = raw_data.current_narrative_node_id
    saved_at_dt: str = convert_to_datetime(raw_data.saved_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "saved_at_dt": saved_at_dt,
        "character_id": character_id,
        "created_at_dt": created_at_dt,
        "world_state_flags": world_state_flags,
        "blood_moon_cycle_count": blood_moon_cycle_count,
        "current_narrative_node_id": current_narrative_node_id,
    }
    new_game_sessions = models.GameSessions(**record_to_be_added)
    db.add(new_game_sessions)
    db.commit()
    db.refresh(new_game_sessions)
    game_sessions_inserted_record = new_game_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_sessions_inserted_record": game_sessions_inserted_record},
    }
    return res


async def put_game_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGameSessionsId,
):
    id: str = raw_data.id
    character_id: Union[int, float] = raw_data.character_id
    world_state_flags: str = raw_data.world_state_flags
    blood_moon_cycle_count: Union[int, float] = raw_data.blood_moon_cycle_count
    current_narrative_node_id: str = raw_data.current_narrative_node_id
    saved_at_dt: str = convert_to_datetime(raw_data.saved_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.GameSessions)
    query = query.filter(and_(models.GameSessions.id == id))
    game_sessions_edited_record = query.first()

    if game_sessions_edited_record:
        for key, value in {
            "id": id,
            "saved_at_dt": saved_at_dt,
            "character_id": character_id,
            "created_at_dt": created_at_dt,
            "world_state_flags": world_state_flags,
            "blood_moon_cycle_count": blood_moon_cycle_count,
            "current_narrative_node_id": current_narrative_node_id,
        }.items():
            setattr(game_sessions_edited_record, key, value)

        db.commit()

        db.refresh(game_sessions_edited_record)

        game_sessions_edited_record = (
            game_sessions_edited_record.to_dict()
            if hasattr(game_sessions_edited_record, "to_dict")
            else vars(game_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_sessions_edited_record": game_sessions_edited_record},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def delete_characters_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Characters)
    query = query.filter(and_(models.Characters.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        characters_deleted = record_to_delete.to_dict()
    else:
        characters_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"characters_deleted": characters_deleted},
    }
    return res


async def delete_game_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GameSessions)
    query = query.filter(and_(models.GameSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        game_sessions_deleted = record_to_delete.to_dict()
    else:
        game_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_sessions_deleted": game_sessions_deleted},
    }
    return res


async def delete_inventory_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.InventoryItems)
    query = query.filter(and_(models.InventoryItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        inventory_items_deleted = record_to_delete.to_dict()
    else:
        inventory_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"inventory_items_deleted": inventory_items_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJtYXlzb24udGVzdEB5b3BtYWlsLmNvbSIsICJ1c2VyX2lkIjogImE3MGNhY2MzMzMzOTRhN2E5MWVkMWYyYzFkNDdlYTJhIiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjEiLCAidXNlcl9uYW1lIjogIm1heXNvbjEyMzQiLCAic2lnbnVwX3F1ZXN0aW9uIjogMywgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODIxMDkzNDUsICJleHBpcnlfdGltZSI6IDE3ODIxMDkzNDV9YSZHZetLR2eTs23vQpYo47yNaRVbMyluM36_ABvOJqBavq9wkDa34IjH4Y4VXLWEjn6n_B1zOPjXZt-3SgnNDA",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api-release.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_130e049014914d56aa7499903d6c8300",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """2XY8bm5cQEux4oOFowlC9uWGzLJDc7qLJwKl9BQ1_NU="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """2XY8bm5cQEux4oOFowlC9uWGzLJDc7qLJwKl9BQ1_NU="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """2XY8bm5cQEux4oOFowlC9uWGzLJDc7qLJwKl9BQ1_NU=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
