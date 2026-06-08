from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class DataBackups(BaseModel):
    user_id: int
    backup_url: Optional[str]=None
    backup_size_bytes: Optional[Union[int, float]]=None
    status: str
    triggered_at_dt: Any
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadDataBackups(BaseModel):
    user_id: int
    backup_url: Optional[str]=None
    backup_size_bytes: Optional[Union[int, float]]=None
    status: str
    triggered_at_dt: Any
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Expenses(BaseModel):
    user_id: int
    amount: float
    category: str
    note: Optional[str]=None
    expense_date_dt: Any
    created_at_dt: Optional[Any]=None


class ReadExpenses(BaseModel):
    user_id: int
    amount: float
    category: str
    note: Optional[str]=None
    expense_date_dt: Any
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class NotificationLogs(BaseModel):
    user_id: int
    notification_type: str
    sent_at_dt: Any
    is_read: Optional[Union[int, float]]=None
    message: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadNotificationLogs(BaseModel):
    user_id: int
    notification_type: str
    sent_at_dt: Any
    is_read: Optional[Union[int, float]]=None
    message: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PocketMoney(BaseModel):
    user_id: int
    amount: float
    note: Optional[str]=None
    entry_date_dt: Any
    created_at_dt: Optional[Any]=None


class ReadPocketMoney(BaseModel):
    user_id: int
    amount: float
    note: Optional[str]=None
    entry_date_dt: Any
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    display_name: str
    theme: Optional[str]=None
    notifications_enabled: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    display_name: str
    theme: Optional[str]=None
    notifications_enabled: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ReportExports(BaseModel):
    user_id: int
    report_type: str
    period_start_dt: Any
    period_end_dt: Any
    file_url: Optional[str]=None
    shared: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadReportExports(BaseModel):
    user_id: int
    report_type: str
    period_start_dt: Any
    period_end_dt: Any
    file_url: Optional[str]=None
    shared: Optional[Union[int, float]]=None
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




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPocketMoney(BaseModel):
    user_id: int = Field(...)
    amount: Any = Field(...)
    note: Optional[str]=None
    entry_date_dt: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPocketMoneyId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    amount: Any = Field(...)
    note: Optional[str]=None
    entry_date_dt: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotificationLogs(BaseModel):
    user_id: int = Field(...)
    notification_type: str = Field(..., max_length=50)
    sent_at_dt: str = Field(..., max_length=100)
    is_read: Optional[int]=None
    message: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    notification_type: str = Field(..., max_length=50)
    sent_at_dt: str = Field(..., max_length=100)
    is_read: Optional[int]=None
    message: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: int = Field(...)
    display_name: str = Field(..., max_length=100)
    theme: Optional[str]=None
    notifications_enabled: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    display_name: str = Field(..., max_length=100)
    theme: Optional[str]=None
    notifications_enabled: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostExpenses(BaseModel):
    user_id: int = Field(...)
    amount: Any = Field(...)
    category: str = Field(..., max_length=50)
    note: Optional[str]=None
    expense_date_dt: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutExpensesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    amount: Any = Field(...)
    category: str = Field(..., max_length=50)
    note: Optional[str]=None
    expense_date_dt: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDataBackups(BaseModel):
    user_id: Union[int, float] = Field(...)
    backup_url: Optional[str]=None
    backup_size_bytes: Optional[Union[int, float]]=None
    status: str = Field(..., max_length=20)
    triggered_at_dt: str = Field(..., max_length=100)
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDataBackupsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    backup_url: Optional[str]=None
    backup_size_bytes: Optional[Union[int, float]]=None
    status: str = Field(..., max_length=20)
    triggered_at_dt: str = Field(..., max_length=100)
    completed_at_dt: Optional[str]=None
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



class PostReportExports(BaseModel):
    user_id: Union[int, float] = Field(...)
    report_type: str = Field(..., max_length=50)
    period_start_dt: str = Field(..., max_length=100)
    period_end_dt: str = Field(..., max_length=100)
    file_url: Optional[str]=None
    shared: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReportExportsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    report_type: str = Field(..., max_length=50)
    period_start_dt: str = Field(..., max_length=100)
    period_end_dt: str = Field(..., max_length=100)
    file_url: Optional[str]=None
    shared: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetPocketMoneyIdQueryParams(BaseModel):
    """Query parameter validation for get_pocket_money_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_notification_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetExpensesIdQueryParams(BaseModel):
    """Query parameter validation for get_expenses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteExpensesIdQueryParams(BaseModel):
    """Query parameter validation for delete_expenses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDataBackupsIdQueryParams(BaseModel):
    """Query parameter validation for get_data_backups_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDataBackupsIdQueryParams(BaseModel):
    """Query parameter validation for delete_data_backups_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notification_logs_id"""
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


class DeletePocketMoneyIdQueryParams(BaseModel):
    """Query parameter validation for delete_pocket_money_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetReportExportsIdQueryParams(BaseModel):
    """Query parameter validation for get_report_exports_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReportExportsIdQueryParams(BaseModel):
    """Query parameter validation for delete_report_exports_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
