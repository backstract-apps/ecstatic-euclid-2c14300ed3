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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJkZWVwYWsxOTcyc2lzb2RpeWFAZ21haWwuY29tIiwgInVzZXJfaWQiOiAiNjI5Yzg4M2U2ZjQ2NGNmNmEwODQ1YWJiNWM3MGI5ZDgiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiQmx1ZSBIb2xlR2FtaW5nIiwgInNpZ251cF9xdWVzdGlvbiI6IDAsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzgxNTE2NTA1LCAiZXhwaXJ5X3RpbWUiOiAxNzgxNTE2NTA1fSP9693YBhMTgn6FvQejcEvFjRUjXqIWU8mWwlCodf4F4R8wCx4D5ctPFpSdrpOj9j7cVU-GDUuE3qv2ovRVIAc",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_98077b7dab6341dd8ee56869142571f0",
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

    secret_key = """R8MFlG02LJuFKbyHGQSpZqTYt3Rs0u7DyGK5ySbpj0s="""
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

    secret_key = """R8MFlG02LJuFKbyHGQSpZqTYt3Rs0u7DyGK5ySbpj0s="""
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


async def get_data_backups(
    request: Request,
    db: Session,
):

    query = db.query(models.DataBackups)

    data_backups_all = query.all()
    data_backups_all = (
        [new_data.to_dict() for new_data in data_backups_all]
        if data_backups_all
        else data_backups_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"data_backups_all": data_backups_all},
    }
    return res


async def get_pocket_money(
    request: Request,
    db: Session,
):

    query = db.query(models.PocketMoney)

    pocket_money_all = query.all()
    pocket_money_all = (
        [new_data.to_dict() for new_data in pocket_money_all]
        if pocket_money_all
        else pocket_money_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pocket_money_all": pocket_money_all},
    }
    return res


async def get_pocket_money_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PocketMoney)
    query = query.filter(and_(models.PocketMoney.id == id))

    pocket_money_one = query.first()

    pocket_money_one = (
        (
            pocket_money_one.to_dict()
            if hasattr(pocket_money_one, "to_dict")
            else vars(pocket_money_one)
        )
        if pocket_money_one
        else pocket_money_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pocket_money_one": pocket_money_one},
    }
    return res


async def post_pocket_money(
    request: Request,
    db: Session,
    raw_data: schemas.PostPocketMoney,
):
    user_id: Union[int, float] = raw_data.user_id
    amount: float = raw_data.amount
    note: str = raw_data.note
    entry_date_dt: str = convert_to_datetime(raw_data.entry_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "note": note,
        "amount": amount,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "entry_date_dt": entry_date_dt,
    }
    new_pocket_money = models.PocketMoney(**record_to_be_added)
    db.add(new_pocket_money)
    db.commit()
    db.refresh(new_pocket_money)
    pocket_money_inserted_record = new_pocket_money.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pocket_money_inserted_record": pocket_money_inserted_record},
    }
    return res


async def put_pocket_money_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPocketMoneyId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    amount: float = raw_data.amount
    note: str = raw_data.note
    entry_date_dt: str = convert_to_datetime(raw_data.entry_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PocketMoney)
    query = query.filter(and_(models.PocketMoney.id == id))
    pocket_money_edited_record = query.first()

    if pocket_money_edited_record:
        for key, value in {
            "id": id,
            "note": note,
            "amount": amount,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "entry_date_dt": entry_date_dt,
        }.items():
            setattr(pocket_money_edited_record, key, value)

        db.commit()

        db.refresh(pocket_money_edited_record)

        pocket_money_edited_record = (
            pocket_money_edited_record.to_dict()
            if hasattr(pocket_money_edited_record, "to_dict")
            else vars(pocket_money_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pocket_money_edited_record": pocket_money_edited_record},
    }
    return res


async def get_notification_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.NotificationLogs)

    notification_logs_all = query.all()
    notification_logs_all = (
        [new_data.to_dict() for new_data in notification_logs_all]
        if notification_logs_all
        else notification_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_logs_all": notification_logs_all},
    }
    return res


async def get_notification_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NotificationLogs)
    query = query.filter(and_(models.NotificationLogs.id == id))

    notification_logs_one = query.first()

    notification_logs_one = (
        (
            notification_logs_one.to_dict()
            if hasattr(notification_logs_one, "to_dict")
            else vars(notification_logs_one)
        )
        if notification_logs_one
        else notification_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_logs_one": notification_logs_one},
    }
    return res


async def post_notification_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotificationLogs,
):
    user_id: Union[int, float] = raw_data.user_id
    notification_type: str = raw_data.notification_type
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)
    is_read: Union[int, float] = raw_data.is_read
    message: str = raw_data.message
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "is_read": is_read,
        "message": message,
        "user_id": user_id,
        "sent_at_dt": sent_at_dt,
        "created_at_dt": created_at_dt,
        "notification_type": notification_type,
    }
    new_notification_logs = models.NotificationLogs(**record_to_be_added)
    db.add(new_notification_logs)
    db.commit()
    db.refresh(new_notification_logs)
    notification_logs_inserted_record = new_notification_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "notification_logs_inserted_record": notification_logs_inserted_record
        },
    }
    return res


async def put_notification_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationLogsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    notification_type: str = raw_data.notification_type
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)
    is_read: Union[int, float] = raw_data.is_read
    message: str = raw_data.message
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.NotificationLogs)
    query = query.filter(and_(models.NotificationLogs.id == id))
    notification_logs_edited_record = query.first()

    if notification_logs_edited_record:
        for key, value in {
            "id": id,
            "is_read": is_read,
            "message": message,
            "user_id": user_id,
            "sent_at_dt": sent_at_dt,
            "created_at_dt": created_at_dt,
            "notification_type": notification_type,
        }.items():
            setattr(notification_logs_edited_record, key, value)

        db.commit()

        db.refresh(notification_logs_edited_record)

        notification_logs_edited_record = (
            notification_logs_edited_record.to_dict()
            if hasattr(notification_logs_edited_record, "to_dict")
            else vars(notification_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_logs_edited_record": notification_logs_edited_record},
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    theme: str = raw_data.theme
    notifications_enabled: Union[int, float] = raw_data.notifications_enabled
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "theme": theme,
        "user_id": user_id,
        "display_name": display_name,
        "created_at_dt": created_at_dt,
        "notifications_enabled": notifications_enabled,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    theme: str = raw_data.theme
    notifications_enabled: Union[int, float] = raw_data.notifications_enabled
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "theme": theme,
            "user_id": user_id,
            "display_name": display_name,
            "created_at_dt": created_at_dt,
            "notifications_enabled": notifications_enabled,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def get_expenses(
    request: Request,
    db: Session,
):

    query = db.query(models.Expenses)

    expenses_all = query.all()
    expenses_all = (
        [new_data.to_dict() for new_data in expenses_all]
        if expenses_all
        else expenses_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"expenses_all": expenses_all},
    }
    return res


async def get_expenses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Expenses)
    query = query.filter(and_(models.Expenses.id == id))

    expenses_one = query.first()

    expenses_one = (
        (
            expenses_one.to_dict()
            if hasattr(expenses_one, "to_dict")
            else vars(expenses_one)
        )
        if expenses_one
        else expenses_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"expenses_one": expenses_one},
    }
    return res


async def post_expenses(
    request: Request,
    db: Session,
    raw_data: schemas.PostExpenses,
):
    user_id: Union[int, float] = raw_data.user_id
    amount: float = raw_data.amount
    category: str = raw_data.category
    note: str = raw_data.note
    expense_date_dt: str = convert_to_datetime(raw_data.expense_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "note": note,
        "amount": amount,
        "user_id": user_id,
        "category": category,
        "created_at_dt": created_at_dt,
        "expense_date_dt": expense_date_dt,
    }
    new_expenses = models.Expenses(**record_to_be_added)
    db.add(new_expenses)
    db.commit()
    db.refresh(new_expenses)
    expenses_inserted_record = new_expenses.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"expenses_inserted_record": expenses_inserted_record},
    }
    return res


async def put_expenses_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutExpensesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    amount: float = raw_data.amount
    category: str = raw_data.category
    note: str = raw_data.note
    expense_date_dt: str = convert_to_datetime(raw_data.expense_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Expenses)
    query = query.filter(and_(models.Expenses.id == id))
    expenses_edited_record = query.first()

    if expenses_edited_record:
        for key, value in {
            "id": id,
            "note": note,
            "amount": amount,
            "user_id": user_id,
            "category": category,
            "created_at_dt": created_at_dt,
            "expense_date_dt": expense_date_dt,
        }.items():
            setattr(expenses_edited_record, key, value)

        db.commit()

        db.refresh(expenses_edited_record)

        expenses_edited_record = (
            expenses_edited_record.to_dict()
            if hasattr(expenses_edited_record, "to_dict")
            else vars(expenses_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"expenses_edited_record": expenses_edited_record},
    }
    return res


async def delete_expenses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Expenses)
    query = query.filter(and_(models.Expenses.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        expenses_deleted = record_to_delete.to_dict()
    else:
        expenses_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"expenses_deleted": expenses_deleted},
    }
    return res


async def get_data_backups_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DataBackups)
    query = query.filter(and_(models.DataBackups.id == id))

    data_backups_one = query.first()

    data_backups_one = (
        (
            data_backups_one.to_dict()
            if hasattr(data_backups_one, "to_dict")
            else vars(data_backups_one)
        )
        if data_backups_one
        else data_backups_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"data_backups_one": data_backups_one},
    }
    return res


async def post_data_backups(
    request: Request,
    db: Session,
    raw_data: schemas.PostDataBackups,
):
    user_id: Union[int, float] = raw_data.user_id
    backup_url: str = raw_data.backup_url
    backup_size_bytes: Union[int, float] = raw_data.backup_size_bytes
    status: str = raw_data.status
    triggered_at_dt: str = convert_to_datetime(raw_data.triggered_at_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "user_id": user_id,
        "backup_url": backup_url,
        "created_at_dt": created_at_dt,
        "completed_at_dt": completed_at_dt,
        "triggered_at_dt": triggered_at_dt,
        "backup_size_bytes": backup_size_bytes,
    }
    new_data_backups = models.DataBackups(**record_to_be_added)
    db.add(new_data_backups)
    db.commit()
    db.refresh(new_data_backups)
    data_backups_inserted_record = new_data_backups.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"data_backups_inserted_record": data_backups_inserted_record},
    }
    return res


async def put_data_backups_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDataBackupsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    backup_url: str = raw_data.backup_url
    backup_size_bytes: Union[int, float] = raw_data.backup_size_bytes
    status: str = raw_data.status
    triggered_at_dt: str = convert_to_datetime(raw_data.triggered_at_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DataBackups)
    query = query.filter(and_(models.DataBackups.id == id))
    data_backups_edited_record = query.first()

    if data_backups_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "user_id": user_id,
            "backup_url": backup_url,
            "created_at_dt": created_at_dt,
            "completed_at_dt": completed_at_dt,
            "triggered_at_dt": triggered_at_dt,
            "backup_size_bytes": backup_size_bytes,
        }.items():
            setattr(data_backups_edited_record, key, value)

        db.commit()

        db.refresh(data_backups_edited_record)

        data_backups_edited_record = (
            data_backups_edited_record.to_dict()
            if hasattr(data_backups_edited_record, "to_dict")
            else vars(data_backups_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"data_backups_edited_record": data_backups_edited_record},
    }
    return res


async def delete_data_backups_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DataBackups)
    query = query.filter(and_(models.DataBackups.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        data_backups_deleted = record_to_delete.to_dict()
    else:
        data_backups_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"data_backups_deleted": data_backups_deleted},
    }
    return res


async def delete_notification_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NotificationLogs)
    query = query.filter(and_(models.NotificationLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notification_logs_deleted = record_to_delete.to_dict()
    else:
        notification_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_logs_deleted": notification_logs_deleted},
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


async def delete_pocket_money_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PocketMoney)
    query = query.filter(and_(models.PocketMoney.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        pocket_money_deleted = record_to_delete.to_dict()
    else:
        pocket_money_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pocket_money_deleted": pocket_money_deleted},
    }
    return res


async def get_report_exports(
    request: Request,
    db: Session,
):

    query = db.query(models.ReportExports)

    report_exports_all = query.all()
    report_exports_all = (
        [new_data.to_dict() for new_data in report_exports_all]
        if report_exports_all
        else report_exports_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"report_exports_all": report_exports_all},
    }
    return res


async def get_report_exports_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ReportExports)
    query = query.filter(and_(models.ReportExports.id == id))

    report_exports_one = query.first()

    report_exports_one = (
        (
            report_exports_one.to_dict()
            if hasattr(report_exports_one, "to_dict")
            else vars(report_exports_one)
        )
        if report_exports_one
        else report_exports_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"report_exports_one": report_exports_one},
    }
    return res


async def post_report_exports(
    request: Request,
    db: Session,
    raw_data: schemas.PostReportExports,
):
    user_id: Union[int, float] = raw_data.user_id
    report_type: str = raw_data.report_type
    period_start_dt: str = convert_to_datetime(raw_data.period_start_dt)
    period_end_dt: str = convert_to_datetime(raw_data.period_end_dt)
    file_url: str = raw_data.file_url
    shared: Union[int, float] = raw_data.shared
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "shared": shared,
        "user_id": user_id,
        "file_url": file_url,
        "report_type": report_type,
        "created_at_dt": created_at_dt,
        "period_end_dt": period_end_dt,
        "period_start_dt": period_start_dt,
    }
    new_report_exports = models.ReportExports(**record_to_be_added)
    db.add(new_report_exports)
    db.commit()
    db.refresh(new_report_exports)
    report_exports_inserted_record = new_report_exports.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"report_exports_inserted_record": report_exports_inserted_record},
    }
    return res


async def put_report_exports_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReportExportsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    report_type: str = raw_data.report_type
    period_start_dt: str = convert_to_datetime(raw_data.period_start_dt)
    period_end_dt: str = convert_to_datetime(raw_data.period_end_dt)
    file_url: str = raw_data.file_url
    shared: Union[int, float] = raw_data.shared
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ReportExports)
    query = query.filter(and_(models.ReportExports.id == id))
    report_exports_edited_record = query.first()

    if report_exports_edited_record:
        for key, value in {
            "id": id,
            "shared": shared,
            "user_id": user_id,
            "file_url": file_url,
            "report_type": report_type,
            "created_at_dt": created_at_dt,
            "period_end_dt": period_end_dt,
            "period_start_dt": period_start_dt,
        }.items():
            setattr(report_exports_edited_record, key, value)

        db.commit()

        db.refresh(report_exports_edited_record)

        report_exports_edited_record = (
            report_exports_edited_record.to_dict()
            if hasattr(report_exports_edited_record, "to_dict")
            else vars(report_exports_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"report_exports_edited_record": report_exports_edited_record},
    }
    return res


async def delete_report_exports_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ReportExports)
    query = query.filter(and_(models.ReportExports.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        report_exports_deleted = record_to_delete.to_dict()
    else:
        report_exports_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"report_exports_deleted": report_exports_deleted},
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
            """R8MFlG02LJuFKbyHGQSpZqTYt3Rs0u7DyGK5ySbpj0s=""",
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
